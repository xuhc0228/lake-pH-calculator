"""Screen lake samples for independent DIC-TA-pH triples and cross-check them with Model X.

Run:  python3 screen_triples.py
Reads raw/ files, writes screened_samples.csv next to this script.

The equations are a line-for-line Python port of model_x_en.js (Model X 0.2.0):
same reference constants, same enthalpies, Davies with A(T), concentration-scale
constants, pH = -log10(aH). The JS engine remains the reference implementation.

Unit assumptions (check against the source papers before final use):
  Eveleth/Gabor CSV: alkalinity mg/L as CaCO3; DIC mg C/L (= total carbon - DOC);
                     pH from YSI sonde at water_temp; specific_conductivity uS/cm at 25 C.
  UMN bottles.csv:   TA, DIC umol/kg (~umol/L); pH_measured at TEMP_pH (lab);
                     CTDCON treated as raw conductivity at CTDTEMP (converted to 25 C).
Ionic strength tier 2: I = 1.6e-5 * SC(uS/cm); tier 3 default 1.5 mM (Superior).
"""
import csv, math, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
R = 8.31446261815324
REF = dict(KC1=10**-6.352, KC2=10**-10.329, KP1=10**-2.168, KP2=10**-7.207,
           KP3=10**-12.346, KW=1e-14, KH=10**-1.468)
DH = dict(KC1=(5.738-3.561)*4184, KC2=3.561*4184, KP1=10100-4.52*4184,
          KP2=(4.52-3.53)*4184, KP3=3.53*4184, KW=56400, KH=-4.776*4184)


def consts(TC, I):
    T = TC + 273.15
    th = {k: v*math.exp(-DH[k]/R*(1/T-1/298.15)) for k, v in REF.items()}
    A = .5092 + (TC-25)*.00085
    lg = -A*(math.sqrt(I)/(1+math.sqrt(I)) - .3*I)
    g1, g2, g3 = 10**lg, 10**(4*lg), 10**(9*lg)
    k = dict(KC1=th['KC1']/g1**2, KC2=th['KC2']/g2, KP1=th['KP1']/g1**2, KP2=th['KP2']/g2,
             KP3=th['KP3']*g2/(g1*g3), KW=th['KW']/g1**2)
    return k, g1


def ta_of(pH, DIC, P, k, g1):
    H = 10**-pH/g1
    d = H*H + k['KC1']*H + k['KC1']*k['KC2']
    carb = DIC*(k['KC1']*H + 2*k['KC1']*k['KC2'])/d
    t = [H**3, k['KP1']*H*H, k['KP1']*k['KP2']*H, k['KP1']*k['KP2']*k['KP3']]
    s = sum(t)
    phos = P*(t[2] + 2*t[3] - t[0])/s
    return carb + phos + k['KW']/H - H


def ph_from_dic_ta(DIC, TA, P, TC, I):
    k, g1 = consts(TC, I)
    lo, hi = -2.0, 16.0
    for _ in range(100):
        m = (lo+hi)/2
        if ta_of(m, DIC, P, k, g1) > TA: hi = m
        else: lo = m
    return (lo+hi)/2


def dic_from_ph_ta(pH, TA, P, TC, I):
    k, g1 = consts(TC, I)
    lo, hi = 0.0, 0.1
    for _ in range(100):
        m = (lo+hi)/2
        if ta_of(pH, m, P, k, g1) > TA: hi = m
        else: lo = m
    return (lo+hi)/2


def num(x):
    try:
        v = float(x)
        return None if math.isnan(v) else v
    except (TypeError, ValueError):
        return None


out = []

# ---------- Lake Erie: Eveleth & Gabor (Zenodo 11403345) ----------
p = os.path.join(HERE, 'raw/eveleth_zenodo/OWRC2022_EvelethGabor_DataShared.csv')
rows = [r for r in csv.reader(open(p, encoding='utf-8-sig', errors='replace')) if any(c.strip() for c in r)]
H = rows[0]; ix = {h: i for i, h in enumerate(H) if h}
seen = set()
for r in rows[2:]:
    key = (r[ix['Month']], r[ix['Site']], r[ix['sample_depth']], r[ix['alkalinity']], r[ix['pH']])
    if key in seen: continue          # duplicated sample rows exist in the file
    seen.add(key)
    g = lambda c: num(r[ix[c]])
    mon = int(g('Month'))
    alk, dic, ph, T, sc, drp = (g('alkalinity'), g('dissolved_inorganc_carbon'), g('pH'),
                               g('water_temp'), g('specific_conductivity'), g('dissolved_reactive_phosphorus'))
    TA = alk/50.0435*1e-3 if alk is not None else None        # eq/L
    DIC = dic/12.011*1e-3 if dic is not None else None         # mol/L
    I = 1.6e-5*sc if sc is not None else 4e-3                  # mol/L
    P = (drp or 0)*1e-6
    status = {6: 'June: DIC not measured (paper: calculated)', 8: 'August: measured triple',
              10: 'October: pH derived (paper) - circular'}[mon]
    rec = dict(lake='Erie', source='Eveleth-Gabor 2022', date=f'2022-{mon:02d}-{r[ix["Day"]]}',
               site=r[ix['Site']], depth_m=g('sample_depth'), T_model_C=T, TA_ueq=TA and TA*1e6,
               DIC_umol=DIC and DIC*1e6, pH_meas=ph, SC_uScm=sc, I_mM=I*1e3, I_tier='SC',
               DOC_mgL=g('dissolved_organic_carbon'), status=status)
    if TA and DIC and ph is not None:
        rec['pH_pred'] = ph_from_dic_ta(DIC, TA, P, T, I)
        rec['pH_resid'] = rec['pH_pred'] - ph
    if TA and ph is not None:
        rec['DIC_from_pH_TA'] = dic_from_ph_ta(ph, TA, P, T, I)*1e6
        if DIC: rec['DIC_meas_minus_calc'] = DIC*1e6 - rec['DIC_from_pH_TA']
    out.append(rec)

# ---------- Lake Superior: Sandborn, Minor & Austin (DRUM 10.13020/5qx4-zx91) ----------
p = os.path.join(HERE, 'raw/umn_drum_sandborn/bottles.csv')
grp = defaultdict(lambda: dict(TA=[], DIC=[], pH=[], rows=[]))
for r in csv.DictReader(open(p)):
    k = (r['Sample_Date_UTC'], r['Latitude'][:7], r['Longitude'][:8], r['Depth'])
    G = grp[k]; G['rows'].append(r)
    if num(r['TA']) and r['TA_flag'] == '2': G['TA'].append(num(r['TA']))
    if num(r['DIC']) and r['DIC_flag'] in ('2', ''): G['DIC'].append(num(r['DIC']))
    if num(r['pH_measured']) and r['pH_flag'] in ('2', ''): G['pH'].append((num(r['pH_measured']), num(r['TEMP_pH'])))
for (date, lat, lon, depth), G in grp.items():
    if not (G['TA'] or G['pH']): continue
    r0 = G['rows'][0]
    ctdT, con = num(r0['CTDTEMP']), num(r0['CTDCON'])
    if con and ctdT is not None:
        sc = con/(1+0.0191*(ctdT-25)); I = 1.6e-5*sc; tier = 'SC (from raw CTD cond.)'
    else:
        sc = None; I = 1.5e-3; tier = 'default'
    TA = sum(G['TA'])/len(G['TA'])*1e-6 if G['TA'] else None
    DIC = sum(G['DIC'])/len(G['DIC'])*1e-6 if G['DIC'] else None
    ph, Tph = (sum(x[0] for x in G['pH'])/len(G['pH']), G['pH'][0][1]) if G['pH'] else (None, None)
    have = [n for n, v in (('TA', TA), ('DIC', DIC), ('pH', ph)) if v is not None]
    status = 'measured triple (same depth)' if len(have) == 3 else 'incomplete: ' + '+'.join(have)
    rec = dict(lake='Superior', source='Sandborn-Minor-Austin bottles', date=date, site=f'{lat},{lon}',
               depth_m=num(depth), T_model_C=Tph, TA_ueq=TA and TA*1e6, DIC_umol=DIC and DIC*1e6,
               pH_meas=ph, SC_uScm=sc, I_mM=I*1e3, I_tier=tier, DOC_mgL=None, status=status,
               n_reps=f"TA{len(G['TA'])}/DIC{len(G['DIC'])}/pH{len(G['pH'])}")
    if TA and DIC and ph is not None:
        rec['pH_pred'] = ph_from_dic_ta(DIC, TA, 0, Tph, I)
        rec['pH_resid'] = rec['pH_pred'] - ph
        rec['DIC_from_pH_TA'] = dic_from_ph_ta(ph, TA, 0, Tph, I)*1e6
        rec['DIC_meas_minus_calc'] = DIC*1e6 - rec['DIC_from_pH_TA']
    out.append(rec)

# Station-level pairing (same date + position, different depths). Only defensible when the
# column is mixed (e.g., spring isothermal Superior); kept as a separate, lower-tier category.
st = defaultdict(list)
for r in out:
    if r['lake'] == 'Superior': st[(r['date'], r['site'])].append(r)
for (date, site), rs in st.items():
    if any(r['status'].startswith('measured') for r in rs): continue
    TAs = [r['TA_ueq'] for r in rs if r['TA_ueq']]; DICs = [r['DIC_umol'] for r in rs if r['DIC_umol']]
    pHs = [(r['pH_meas'], r['T_model_C']) for r in rs if r['pH_meas'] is not None]
    if TAs and DICs and pHs:
        TA, DIC = sum(TAs)/len(TAs)*1e-6, sum(DICs)/len(DICs)*1e-6
        ph, Tph = pHs[0]; I = rs[0]['I_mM']*1e-3
        rec = dict(lake='Superior', source='Sandborn-Minor-Austin bottles', date=date, site=site,
                   depth_m=None, status='station-paired (different depths)', T_model_C=Tph,
                   TA_ueq=TA*1e6, DIC_umol=DIC*1e6, pH_meas=ph, I_mM=I*1e3, I_tier=rs[0]['I_tier'],
                   pH_pred=ph_from_dic_ta(DIC, TA, 0, Tph, I))
        rec['pH_resid'] = rec['pH_pred'] - ph
        rec['DIC_from_pH_TA'] = dic_from_ph_ta(ph, TA, 0, Tph, I)*1e6
        rec['DIC_meas_minus_calc'] = DIC*1e6 - rec['DIC_from_pH_TA']
        out.append(rec)

cols = ['lake', 'source', 'date', 'site', 'depth_m', 'status', 'T_model_C', 'TA_ueq', 'DIC_umol', 'pH_meas',
        'pH_pred', 'pH_resid', 'DIC_from_pH_TA', 'DIC_meas_minus_calc', 'SC_uScm', 'I_mM', 'I_tier', 'DOC_mgL', 'n_reps']
with open(os.path.join(HERE, 'screened_samples.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader()
    for rec in out:
        w.writerow({c: (round(v, 4) if isinstance(v, float) else v) for c, v in rec.items()})


def stats(xs):
    n = len(xs); m = sum(xs)/n
    return n, m, (sum(x*x for x in xs)/n)**.5, (sum((x-m)**2 for x in xs)/max(n-1, 1))**.5

for lake, label in (('Erie', 'August'), ('Erie', 'October'), ('Superior', 'measured triple'),
                    ('Superior', 'station-paired')):
    sel = [r for r in out if r['lake'] == lake and r['status'].startswith(label) and 'pH_resid' in r]
    if not sel: continue
    n, bias, rmse, sd = stats([r['pH_resid'] for r in sel])
    _, dbias, drmse, _ = stats([r['DIC_meas_minus_calc'] for r in sel])
    print(f'{lake:8s} {label:16s} n={n:2d}  pH bias(pred-meas)={bias:+.3f} RMSE={rmse:.3f} SD={sd:.3f} | '
          f'DIC meas-calc mean={dbias:+.0f} umol/L RMSE={drmse:.0f}')
print('wrote', os.path.join(HERE, 'screened_samples.csv'))
