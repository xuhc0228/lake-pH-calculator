"""Test: do Ca/Mg carbonate ion pairs (omitted in Model X 0.2.0) explain the DIC-TA-pH offset?
Run: python3 ion_pair_test.py   (reads raw/eccc_surveillance and the Eveleth CSV via erie_aug_diagnostics.py)
Ion-pair constants: PHREEQC phreeqc.dat values at 25 C as recalled (log K, delta_H kcal/mol) --
verify against the database file before using in the report.
"""
import csv, collections, statistics as st, math, importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location('d', 'erie_aug_diagnostics.py')
with contextlib.redirect_stdout(io.StringIO()):
    d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
R = 8.31446261815324
PAIRS = dict(CaCO3=(3.224, 3.545), CaHCO3=(1.106, 2.69), MgCO3=(2.98, 2.713), MgHCO3=(1.07, 0.79))


def setup(TC, I):
    T = TC+273.15
    K = lambda pk, dh: 10**-pk*math.exp(-dh/R*(1/T-1/298.15))
    K1, K2, Kw = K(6.352, (5.738-3.561)*4184), K(10.329, 3.561*4184), K(14, 56400)
    P = {n: 10**lk*math.exp(-dh*4184/R*(1/T-1/298.15)) for n, (lk, dh) in PAIRS.items()}
    A = .5092+(TC-25)*.00085
    lg = -A*(math.sqrt(I)/(1+math.sqrt(I))-.3*I)
    return K1, K2, Kw, P, 10**lg, 10**(4*lg)


def species(pH, c3, CaT, MgT, c):
    K1, K2, Kw, P, g1, g2 = c
    aH = 10**-pH; aCO3 = g2*c3; aHCO3 = aH*aCO3/K2
    HCO3 = aHCO3/g1; CO2 = aH*aHCO3/K1
    Caf = CaT/(1+g2*(P['CaCO3']*aCO3+P['CaHCO3']*aHCO3/g1))
    Mgf = MgT/(1+g2*(P['MgCO3']*aCO3+P['MgHCO3']*aHCO3/g1))
    aCa, aMg = g2*Caf, g2*Mgf
    CaCO3, MgCO3 = P['CaCO3']*aCa*aCO3, P['MgCO3']*aMg*aCO3
    CaHCO3, MgHCO3 = P['CaHCO3']*aCa*aHCO3/g1, P['MgHCO3']*aMg*aHCO3/g1
    DIC = CO2+HCO3+c3+CaCO3+MgCO3+CaHCO3+MgHCO3
    TA = HCO3+2*c3+2*(CaCO3+MgCO3)+CaHCO3+MgHCO3+Kw/g1**2/(aH/g1)-aH/g1
    return DIC, TA


def ta_at(pH, DIC, CaT, MgT, c):
    lo, hi = 0, DIC                                    # solve free CO3 so that total DIC matches
    for _ in range(80):
        m = (lo+hi)/2
        if species(pH, m, CaT, MgT, c)[0] > DIC: hi = m
        else: lo = m
    return species(pH, (lo+hi)/2, CaT, MgT, c)[1]


def run(TA, DIC, pH, TC, I, CaT, MgT):
    c = setup(TC, I)
    pred = d.solve(lambda p: ta_at(p, DIC, CaT, MgT, c), 4, 12, TA)
    dimp = d.solve(lambda x: ta_at(pH, x, CaT, MgT, c), 1e-5, .01, TA)
    return pred, dimp

# ---- ECCC August 2022 western basin (measured Ca, Mg, major ions) ----
codes = {'ALKCACO3': 'TA', 'D.I.C': 'DIC', 'PH': 'pH', 'CON 25': 'SC', 'CA-F': 'Ca', 'MG-F': 'Mg', 'NA-F': 'Na',
         'K-F': 'K', 'CL-F': 'Cl', 'SO4-F': 'SO4'}
S = collections.defaultdict(dict)
for r in csv.DictReader(open('raw/eccc_surveillance/Lake Erie Water Quality 2000-present.csv', encoding='utf-8-sig')):
    if not r['STN_DATE'].startswith('2022-08'): continue
    try: lon, lat, v, dep = float(r['LONGITUDE_DD']), float(r['LATITUDE_DD']), float(r['VALUE']), float(r['DEPTH_FROM'])
    except ValueError: continue
    a = r['ABBREV'].strip()
    if not (lon < -82.45 and lat < 42.1) or dep >= 998 or r['SEQ_NO'] != '0' or a not in codes: continue
    if a == 'ALKCACO3' and 'Total' not in r['FULL_NAME']: continue
    S[(r['PSN'], r['STN_DATE'][:10], dep)][codes[a]] = v
rows = []
for k, s in sorted(S.items()):
    if not all(x in s for x in ('TA', 'DIC', 'pH', 'Ca', 'Mg')): continue
    TA, DIC = s['TA']/50.0435e3, s['DIC']/12.011e3
    CaT, MgT = s['Ca']/40.078e3, s['Mg']/24.305e3
    I = .5*(4*CaT+4*MgT+s.get('Na', 0)/22.99e3+s.get('K', 0)/39.098e3+s.get('Cl', 0)/35.45e3+4*s.get('SO4', 0)/96.06e3+TA)
    T = 25.0                                            # ECCC lab pH; measurement temperature not reported
    p0 = d.solve(lambda p: d.ta_of(p, DIC, T, I), 2, 14, TA)
    d0 = d.solve(lambda x: d.ta_of(s['pH'], x, T, I), 0, .01, TA)
    p1, d1 = run(TA, DIC, s['pH'], T, I, CaT, MgT)
    rows.append(('ECCC', p0-s['pH'], p1-s['pH'], (DIC-d0)*1e6, (DIC-d1)*1e6))
# ---- Eveleth August (no Ca/Mg measured: borrow ECCC Ca, Mg vs SC regression) ----
ec = [(s['SC'], s['Ca'], s['Mg']) for s in S.values() if all(x in s for x in ('SC', 'Ca', 'Mg'))]
aC, bC = d.linfit([e[0] for e in ec], [e[1] for e in ec]); aM, bM = d.linfit([e[0] for e in ec], [e[2] for e in ec])
for s in d.S:
    CaT, MgT = (aC+bC*s['SC'])/40.078e3, (aM+bM*s['SC'])/24.305e3
    TA, DIC, I = s['TA']*1e-6, s['DIC']*1e-6, s['I']*1e-3
    p1, d1 = run(TA, DIC, s['pH'], s['T'], I, CaT, MgT)
    rows.append(('Eveleth', s['pH_pred']-s['pH'], p1-s['pH'], s['dDIC'], DIC*1e6-d1*1e6))

for src in ('ECCC', 'Eveleth'):
    R_ = [r for r in rows if r[0] == src]; f = lambda i: [r[i] for r in R_]
    rm = lambda xs: (sum(x*x for x in xs)/len(xs))**.5
    print(f"{src:8s} n={len(R_):2d} | Model X 0.2.0: pH bias {st.mean(f(1)):+.2f} RMSE {rm(f(1)):.2f}, DIC meas-calc {st.mean(f(3)):+5.0f} "
          f"| + ion pairs: pH bias {st.mean(f(2)):+.2f} RMSE {rm(f(2)):.2f}, DIC meas-calc {st.mean(f(4)):+5.0f} umol/L")
