"""Diagnose the Model X offset in Eveleth-Gabor Lake Erie August 2022 samples.

Run: python3 erie_aug_diagnostics.py
Same Model X 0.2.0 equations as screen_triples.py (port of model_x_en.js).
For each sample it asks: which ONE input would have to be wrong, and by how much,
for DIC, TA and pH to be mutually consistent? Then it checks which covariates
track that discrepancy.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
R = 8.31446261815324
REF = dict(KC1=10**-6.352, KC2=10**-10.329, KW=1e-14)
DH = dict(KC1=(5.738-3.561)*4184, KC2=3.561*4184, KW=56400)


def consts(TC, I):
    T = TC+273.15
    th = {k: v*math.exp(-DH[k]/R*(1/T-1/298.15)) for k, v in REF.items()}
    A = .5092+(TC-25)*.00085
    lg = -A*(math.sqrt(I)/(1+math.sqrt(I))-.3*I)
    g1, g2 = 10**lg, 10**(4*lg)
    return dict(KC1=th['KC1']/g1**2, KC2=th['KC2']/g2, KW=th['KW']/g1**2), g1


def ta_of(pH, DIC, TC, I):           # phosphate omitted: < 1 ueq/L here
    k, g1 = consts(TC, I); H = 10**-pH/g1
    d = H*H+k['KC1']*H+k['KC1']*k['KC2']
    return DIC*(k['KC1']*H+2*k['KC1']*k['KC2'])/d+k['KW']/H-H


def solve(f, lo, hi, target, increasing=True):
    for _ in range(100):
        m = (lo+hi)/2
        if (f(m) > target) == increasing: hi = m
        else: lo = m
    return (lo+hi)/2


def num(x):
    try:
        v = float(x); return None if math.isnan(v) else v
    except (TypeError, ValueError):
        return None


p = os.path.join(HERE, 'raw/eveleth_zenodo/OWRC2022_EvelethGabor_DataShared.csv')
rows = [r for r in csv.reader(open(p, encoding='utf-8-sig', errors='replace')) if any(c.strip() for c in r)]
ix = {h: i for i, h in enumerate(rows[0]) if h}
S, seen = [], set()
for r in rows[2:]:
    if r[ix['Month']] != '8': continue
    key = (r[ix['Site']], r[ix['sample_depth']], r[ix['alkalinity']])
    if key in seen: continue
    seen.add(key)
    g = lambda c: num(r[ix[c]])
    s = dict(site=r[ix['Site']], depth=g('sample_depth'), TAmg=g('alkalinity'), DICmg=g('dissolved_inorganc_carbon'),
             pH=g('pH'), T=g('water_temp'), SC=g('specific_conductivity'), DOC=g('dissolved_organic_carbon'),
             chl=g('chlorophyll_a'), turb=g('turbidity'), POM=g('particulate_organic_matter'),
             MC=g('microcystin_concentration'), O2sat=g('fractional_saturation_of_oxygen'), lat=g('Lat'), lon=g('Lon'))
    TA, DIC, I = s['TAmg']/50.0435e3, s['DICmg']/12.011e3, 1.6e-5*s['SC']
    s['TA'], s['DIC'], s['I'] = TA*1e6, DIC*1e6, I*1e3
    s['pH_pred'] = solve(lambda ph: ta_of(ph, DIC, s['T'], I), 2, 14, TA)
    s['dpH_needed'] = s['pH_pred']-s['pH']                                              # pH error that would explain it
    s['TA_calc'] = ta_of(s['pH'], DIC, s['T'], I)*1e6
    s['dTA'] = s['TA']-s['TA_calc']                                                     # TA error that would explain it
    s['DIC_calc'] = solve(lambda d: ta_of(s['pH'], d, s['T'], I), 0, .01, TA)*1e6
    s['dDIC'] = s['DIC']-s['DIC_calc']                                                  # DIC error that would explain it
    s['TA_minus_DIC'] = s['TA']-s['DIC']
    S.append(s)


def pearson(x, y):
    n = len(x); mx, my = sum(x)/n, sum(y)/n
    sxy = sum((a-mx)*(b-my) for a, b in zip(x, y)); sxx = sum((a-mx)**2 for a in x); syy = sum((b-my)**2 for b in y)
    return sxy/math.sqrt(sxx*syy)


def linfit(x, y):
    n = len(x); mx, my = sum(x)/n, sum(y)/n
    b = sum((a-mx)*(c-my) for a, c in zip(x, y))/sum((a-mx)**2 for a in x)
    return my-b*mx, b

print(f"{'site':4s} {'dep':>4s} {'pH':>5s} {'TAmg':>6s} {'TA':>6s} {'DIC':>6s} {'SC':>5s} {'DOC':>5s} {'chl':>6s} "
      f"{'turb':>5s} {'O2%':>5s} | {'dpH':>5s} {'dTA':>6s} {'dDIC':>6s} {'TAresSC':>7s}")
a, b = linfit([s['SC'] for s in S], [s['TA'] for s in S])
a2, b2 = linfit([s['SC'] for s in S], [s['DIC'] for s in S])
for s in S:
    s['TA_res_SC'] = s['TA']-(a+b*s['SC'])
    s['DIC_res_SC'] = s['DIC']-(a2+b2*s['SC'])
for s in sorted(S, key=lambda s: s['TAmg']):
    f = lambda v, w=6, d=1: (f'{v:{w}.{d}f}' if v is not None else ' '*(w-2)+'NA')
    print(f"{s['site']:4s} {s['depth']:4.1f} {s['pH']:5.2f} {f(s['TAmg'])} {f(s['TA'],6,0)} {f(s['DIC'],6,0)} {f(s['SC'],5,0)} "
          f"{f(s['DOC'],5,2)} {f(s['chl'],6,1)} {f(s['turb'],5,1)} {f(s['O2sat'],5,0)} | {s['dpH_needed']:5.2f} "
          f"{s['dTA']:6.0f} {s['dDIC']:6.0f} {s['TA_res_SC']:7.0f}")

print(f'\nTA vs SC fit: TA = {a:.0f} + {b:.2f}*SC, r = {pearson([s["SC"] for s in S],[s["TA"] for s in S]):.2f}')
print(f'DIC vs SC fit: DIC = {a2:.0f} + {b2:.2f}*SC, r = {pearson([s["SC"] for s in S],[s["DIC"] for s in S]):.2f}')
n = len(S)
print(f"\nn={n}  mean dpH needed={sum(s['dpH_needed'] for s in S)/n:+.2f}  mean dTA={sum(s['dTA'] for s in S)/n:+.0f} ueq/L"
      f"  mean dDIC={sum(s['dDIC'] for s in S)/n:+.0f} umol/L")
print('\nCorrelation of the TA discrepancy (dTA = TA_meas - TA_calc from DIC+pH) with:')
for c in ('TAmg', 'TA_res_SC', 'DIC', 'DIC_res_SC', 'pH', 'SC', 'DOC', 'chl', 'turb', 'POM', 'MC', 'O2sat', 'depth', 'T', 'lon'):
    pr = [(s[c], s['dTA']) for s in S if s.get(c) is not None]
    if len(pr) > 4: print(f'  {c:11s} r = {pearson(*zip(*pr)):+.2f}  (n={len(pr)})')

# Two-cluster check on reported alkalinity (mg/L as CaCO3)
lo_g = [s for s in S if s['TAmg'] < 89]; hi_g = [s for s in S if s['TAmg'] >= 89]
for name, G in (('TA < 89 mg/L', lo_g), ('TA >= 89 mg/L', hi_g)):
    m = lambda c: sum(s[c] for s in G)/len(G)
    print(f"{name:14s} n={len(G):2d}  mean SC={m('SC'):.0f}  DIC={m('DIC'):.0f}  TA_res_SC={m('TA_res_SC'):+.0f}  dTA={m('dTA'):+.0f}  "
          f"dpH={m('dpH_needed'):+.2f}  sites={','.join(s['site']+('' if s['depth']<1 else str(int(s['depth']))) for s in G)}")
