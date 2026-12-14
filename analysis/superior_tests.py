"""Apply the same stepwise, principle-based corrections (correction_tests.py) to ECCC western Lake Superior, 2024.

Run: python3 superior_tests.py
Western arm = longitude west of 89.5 W. Samples need measured total alkalinity, DIC, lab pH, Ca, Mg, SO4.
ECCC lab pH temperature is not reported; 25 C assumed (same as Erie).
"""
import csv, collections, statistics as st

# Reuse the chemistry functions (everything above the ECCC-Erie data section) without running the Erie analysis.
src = open('correction_tests.py').read().split('# ---------------- ECCC Aug 2022')[0]
ns = {'__name__': 'ct'}
exec(compile(src, 'correction_tests.py', 'exec'), ns)
evaluate = ns['evaluate']

codes = {'ALKCACO3': 'TA', 'D.I.C': 'DIC', 'PH': 'pH', 'CON 25': 'SC', 'CA-F': 'Ca', 'MG-F': 'Mg', 'NA-F': 'Na', 'K-F': 'K',
         'CL-F': 'Cl', 'SO4-F': 'SO4', 'SIO2-F': 'Si', 'NH3': 'NH4', 'D ORG C': 'DOC'}
raw = collections.defaultdict(dict)
for r in csv.DictReader(open('raw/eccc_surveillance/Lake Superior Water Quality 2000-present.csv', encoding='utf-8-sig')):
    if not r['STN_DATE'].startswith('2024'): continue
    try: lon, v, dep = float(r['LONGITUDE_DD']), float(r['VALUE']), float(r['DEPTH_FROM'])
    except ValueError: continue
    a = r['ABBREV'].strip()
    if lon >= -89.5 or dep >= 998 or r['SEQ_NO'] != '0' or a not in codes: continue
    if a == 'ALKCACO3' and 'Total' not in r['FULL_NAME']: continue
    raw[(r['PSN'], r['STN_DATE'][:10], dep)][codes[a]] = v
    raw[(r['PSN'], r['STN_DATE'][:10], dep)]['lon'] = lon

SUP = []
for k, s in sorted(raw.items()):
    if not all(x in s for x in ('TA', 'DIC', 'pH', 'Ca', 'Mg', 'SO4')): continue
    w = dict(key=k, TA=s['TA']/50.0435e3, DIC=s['DIC']/12.011e3, pH=s['pH'], Ca=s['Ca']/40.078e3, Mg=s['Mg']/24.305e3,
             SO4=s['SO4']/96.06e3, Si=s.get('Si', 0)/60.08e3, NH4=s.get('NH4', 0)/14.007e3, SC=s.get('SC'),
             DOC=s.get('DOC', 0), lon=s['lon'])
    w['I'] = .5*(4*w['Ca']+4*w['Mg']+s.get('Na', 0)/22.99e3+s.get('K', 0)/39.098e3+s.get('Cl', 0)/35.45e3+4*w['SO4']+w['TA'])
    SUP.append(w)

m = lambda xs: st.mean(xs)
print(f"ECCC western Lake Superior 2024: n={len(SUP)}  "
      f"TA {m([s['TA'] for s in SUP])*1e6:.0f} ueq/L, DIC {m([s['DIC'] for s in SUP])*1e6:.0f} umol/L, "
      f"pH {m([s['pH'] for s in SUP]):.2f} ({min(s['pH'] for s in SUP):.2f}-{max(s['pH'] for s in SUP):.2f}), "
      f"Ca {m([s['Ca'] for s in SUP])*1e3:.2f} mM, I {m([s['I'] for s in SUP])*1e3:.2f} mM, "
      f"DOC {m([s['DOC'] for s in SUP]):.1f} mg/L, Si {m([s['Si'] for s in SUP])*1e6:.0f} umol/L")
labels = {0: 'Model X 0.2.0', 1: '+ ion pairs', 2: '+ silicate & ammonia', 3: '+ organic alkalinity'}
rm = lambda xs: (sum(x*x for x in xs)/len(xs))**.5
for month in ('2024-06', '2024-09', 'all'):
    data = [s for s in SUP if month == 'all' or s['key'][1].startswith(month)]
    print(f'\n{month} (n={len(data)})')
    for step in (0, 1, 2, 3):
        r = [evaluate(s, step, 25.0) for s in data]
        p, q = [x[0] for x in r], [x[1] for x in r]
        print(f'  step {step} {labels[step]:22s} pH bias {m(p):+.3f} RMSE {rm(p):.3f} | DIC meas-calc {m(q):+5.0f} umol/L (RMSE {rm(q):3.0f})')
print('\nPer-sample (step 0 vs step 3):')
for s in SUP:
    a, b = evaluate(s, 0, 25.0), evaluate(s, 3, 25.0)
    print(f"  PSN {s['key'][0]:>4} {s['key'][1]} d={s['key'][2]:5.1f} lon {s['lon']:.2f}  TA {s['TA']*1e6:4.0f} DIC {s['DIC']*1e6:4.0f} "
          f"pH {s['pH']:.2f} | res0 {a[0]:+.2f} res3 {b[0]:+.2f}  dDIC0 {a[1]:+4.0f} dDIC3 {b[1]:+4.0f}")
