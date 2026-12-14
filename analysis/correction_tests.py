"""Stepwise, principle-based corrections to Model X 0.2.0 -- NO parameters fitted to lake data.

Run: python3 correction_tests.py
Steps (each adds chemistry on top of the previous):
  0  Model X 0.2.0 (carbonate + water, Davies, van't Hoff)
  1  + Ca/Mg carbonate & bicarbonate ion pairs, + CaSO4/MgSO4 pairs (free Ca/Mg/SO4 solved iteratively)
  2  + silicate alkalinity (H3SiO4-) and ammonia alkalinity (NH3), measured Si and NH4
  3  + organic alkalinity from DOC, Oliver et al. (1983) model: 10.5 ueq/mg C sites,
       pKa = 0.96 + 0.90 pH - 0.039 pH^2; titratable part = charge(sample pH) - charge(pH 4.5).
       Literature parameters, not fitted here; the pKa expression is as recalled and must be checked.
Then a sensitivity test on the temperature assumed for ECCC laboratory pH.

Constants: PHREEQC phreeqc.dat values AS RECALLED (log K at 25 C, delta_H kcal/mol, formation direction).
They must be verified against the database file before results are reported.
Eveleth samples lack Ca, Mg, SO4: estimated from specific conductance with the ECCC Aug-2022 regression (flagged).
"""
import csv, collections, statistics as st, math, importlib.util, io, contextlib

spec = importlib.util.spec_from_file_location('d', 'erie_aug_diagnostics.py')
with contextlib.redirect_stdout(io.StringIO()):
    d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
R = 8.31446261815324
# name: (log K formation, delta_H kcal/mol)   [UNVERIFIED -- from memory of phreeqc.dat]
PAIR = dict(CaCO3=(3.224, 3.545), CaHCO3=(1.106, 2.69), MgCO3=(2.98, 2.713), MgHCO3=(1.07, 0.79),
            CaSO4=(2.25, 1.325), MgSO4=(2.37, 4.55))
ACID = dict(Si=(-9.83, 6.12), NH4=(-9.252, 12.48))          # H4SiO4 = H3SiO4- + H+ ; NH4+ = NH3 + H+


def kT(lk, dh_kcal, T):
    return 10**lk*math.exp(-dh_kcal*4184/R*(1/T-1/298.15))


def setup(TC, I):
    T = TC+273.15
    K = lambda pk, dh: 10**-pk*math.exp(-dh/R*(1/T-1/298.15))
    c = dict(K1=K(6.352, (5.738-3.561)*4184), K2=K(10.329, 3.561*4184), Kw=K(14, 56400))
    c.update({n: kT(lk, dh, T) for n, (lk, dh) in PAIR.items()})
    c.update({'K'+n: kT(lk, dh, T) for n, (lk, dh) in ACID.items()})
    A = .5092+(TC-25)*.00085
    lg = -A*(math.sqrt(I)/(1+math.sqrt(I))-.3*I)
    c['g1'], c['g2'] = 10**lg, 10**(4*lg)
    return c


def species(pH, c3, w, c, step):
    g1, g2 = c['g1'], c['g2']
    aH = 10**-pH; aCO3 = g2*c3; aHCO3 = aH*aCO3/c['K2']
    HCO3 = aHCO3/g1; CO2 = aH*aHCO3/c['K1']
    DIC = CO2+HCO3+c3; TA = HCO3+2*c3+c['Kw']/g1/aH-aH/g1
    if step >= 1:
        Caf, Mgf, SO4f = w['Ca'], w['Mg'], w['SO4']
        for _ in range(30):                                   # fixed point for free ions
            aCa, aMg, aSO4 = g2*Caf, g2*Mgf, g2*SO4f
            Caf = w['Ca']/(1+g2*(c['CaCO3']*aCO3+c['CaHCO3']*aHCO3/g1+c['CaSO4']*aSO4))
            Mgf = w['Mg']/(1+g2*(c['MgCO3']*aCO3+c['MgHCO3']*aHCO3/g1+c['MgSO4']*aSO4))
            SO4f = w['SO4']/(1+g2*(c['CaSO4']*aCa+c['MgSO4']*aMg))
        aCa, aMg = g2*Caf, g2*Mgf
        CaCO3, MgCO3 = c['CaCO3']*aCa*aCO3, c['MgCO3']*aMg*aCO3
        CaHCO3, MgHCO3 = c['CaHCO3']*aCa*aHCO3/g1, c['MgHCO3']*aMg*aHCO3/g1
        DIC += CaCO3+MgCO3+CaHCO3+MgHCO3
        TA += 2*(CaCO3+MgCO3)+CaHCO3+MgHCO3
    if step >= 2:
        TA += w['Si']*c['KSi']/(c['KSi']+aH*g1)               # [H3SiO4-]; gamma(H3SiO4-)=g1, H4SiO4 neutral
        TA += w['NH4']*c['KNH4']/(c['KNH4']+aH/g1)            # [NH3]; NH4+ and H+ both monovalent
    if step >= 3:
        TA += w['DOC']*10.5e-6*(oliver(pH)-oliver(4.5))
    return DIC, TA


def oliver(pH):
    pKa = 0.96+0.90*pH-0.039*pH*pH
    return 1/(1+10**(pKa-pH))


def ta_at(pH, DIC, w, c, step):
    lo, hi = 0.0, DIC
    for _ in range(70):
        m = (lo+hi)/2
        if species(pH, m, w, c, step)[0] > DIC: hi = m
        else: lo = m
    return species(pH, (lo+hi)/2, w, c, step)[1]


def evaluate(s, step, T):
    c = setup(T, s['I'])
    pred = d.solve(lambda p: ta_at(p, s['DIC'], s, c, step), 4, 12, s['TA'])
    dimp = d.solve(lambda x: ta_at(s['pH'], x, s, c, step), 1e-5, .01, s['TA'])
    return pred-s['pH'], (s['DIC']-dimp)*1e6

# ---------------- ECCC Aug 2022 western basin ----------------
codes = {'ALKCACO3': 'TA', 'D.I.C': 'DIC', 'PH': 'pH', 'CON 25': 'SC', 'CA-F': 'Ca', 'MG-F': 'Mg', 'NA-F': 'Na', 'K-F': 'K',
         'CL-F': 'Cl', 'SO4-F': 'SO4', 'SIO2-F': 'Si', 'NH3': 'NH4', 'D ORG C': 'DOC'}
raw = collections.defaultdict(dict)
for r in csv.DictReader(open('raw/eccc_surveillance/Lake Erie Water Quality 2000-present.csv', encoding='utf-8-sig')):
    if not r['STN_DATE'].startswith('2022-08'): continue
    try: lon, lat, v, dep = float(r['LONGITUDE_DD']), float(r['LATITUDE_DD']), float(r['VALUE']), float(r['DEPTH_FROM'])
    except ValueError: continue
    a = r['ABBREV'].strip()
    if not (lon < -82.45 and lat < 42.1) or dep >= 998 or r['SEQ_NO'] != '0' or a not in codes: continue
    if a == 'ALKCACO3' and 'Total' not in r['FULL_NAME']: continue
    raw[(r['PSN'], r['STN_DATE'][:10], dep)][codes[a]] = v
ECCC = []
for k, s in sorted(raw.items()):
    if not all(x in s for x in ('TA', 'DIC', 'pH', 'Ca', 'Mg', 'SO4')): continue
    w = dict(TA=s['TA']/50.0435e3, DIC=s['DIC']/12.011e3, pH=s['pH'], Ca=s['Ca']/40.078e3, Mg=s['Mg']/24.305e3,
             SO4=s['SO4']/96.06e3, Si=s.get('Si', 0)/60.08e3, NH4=s.get('NH4', 0)/14.007e3, SC=s.get('SC'),
             DOC=s.get('DOC', 0))
    w['I'] = .5*(4*w['Ca']+4*w['Mg']+s.get('Na', 0)/22.99e3+s.get('K', 0)/39.098e3+s.get('Cl', 0)/35.45e3+4*w['SO4']+w['TA'])
    ECCC.append(w)

# ---------------- Eveleth Aug 2022 (Ca, Mg, SO4 estimated from SC via ECCC regression) ----------------
fit = {x: d.linfit([e['SC'] for e in ECCC], [e[x] for e in ECCC]) for x in ('Ca', 'Mg', 'SO4')}
rows = [r for r in csv.reader(open('raw/eveleth_zenodo/OWRC2022_EvelethGabor_DataShared.csv', encoding='utf-8-sig', errors='replace'))]
ix = {h: i for i, h in enumerate(rows[0]) if h}
extra = {}
for r in rows[2:]:
    if r and r[ix['Month']] == '8':
        extra[(r[ix['Site']], float(r[ix['sample_depth']]))] = (d.num(r[ix['silicate']]) or 0, d.num(r[ix['ammonium']]) or 0)
EVE = []
for s in d.S:
    si, nh4 = extra[(s['site'], s['depth'])]
    w = dict(TA=s['TA']*1e-6, DIC=s['DIC']*1e-6, pH=s['pH'], I=s['I']*1e-3, T=s['T'], Si=si*1e-6, NH4=nh4*1e-6,
             DOC=s['DOC'])
    w.update({x: fit[x][0]+fit[x][1]*s['SC'] for x in ('Ca', 'Mg', 'SO4')})
    EVE.append(w)


def summary(name, data, step, Tfun):
    r = [evaluate(s, step, Tfun(s)) for s in data]
    p, q = [x[0] for x in r], [x[1] for x in r]
    rm = lambda xs: (sum(x*x for x in xs)/len(xs))**.5
    print(f'  {name:8s} n={len(data):2d}  pH bias {st.mean(p):+.3f}  RMSE {rm(p):.3f} | DIC meas-calc {st.mean(q):+5.0f} umol/L (RMSE {rm(q):3.0f})')

labels = {0: 'Model X 0.2.0', 1: '+ ion pairs (carbonate, bicarbonate, sulfate)', 2: '+ silicate & ammonia alkalinity',
          3: '+ organic alkalinity (Oliver 1983)'}
for step in (0, 1, 2, 3):
    print(f'Step {step}: {labels[step]}')
    summary('ECCC', ECCC, step, lambda s: 25.0)
    summary('Eveleth', EVE, step, lambda s: s['T'])
print('\nSilicate alkalinity added at sample pH (ueq/L):')
for name, data, Tf in (('ECCC', ECCC, lambda s: 25.0), ('Eveleth', EVE, lambda s: s['T'])):
    v = []
    for s in data:
        c = setup(Tf(s), s['I']); aH = 10**-s['pH']
        v.append(s['Si']*c['KSi']/(c['KSi']+aH*c['g1'])*1e6)
    print(f'  {name:8s} mean {st.mean(v):5.1f}  max {max(v):5.1f}   (Si mean {st.mean([s["Si"]*1e6 for s in data]):.0f} umol/L)')
print('\nECCC lab-pH temperature sensitivity (step 2 chemistry):')
for T in (15, 20, 22, 25):
    summary(f'T={T}C', ECCC, 2, lambda s, T=T: float(T))

print('\nConstant pH offset that would remove the remaining bias (step 3 chemistry): measured pH + delta')
for name, data, Tf in (('ECCC', ECCC, lambda s: 25.0), ('Eveleth', EVE, lambda s: s['T'])):
    def bias(dl):
        return st.mean([evaluate(dict(s, pH=s['pH']+dl), 3, Tf(s))[0] for s in data])
    lo, hi = 0.0, 0.6
    for _ in range(25):
        m = (lo+hi)/2
        if bias(m) > 0: lo = m
        else: hi = m
    print(f'  {name:8s} delta = +{(lo+hi)/2:.2f} pH units')
