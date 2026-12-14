"""Export the real lake samples used to validate Model Y into ../carbonate-phosphate-model/lake_validation_data.js

Run: python3 export_validation_data.py
Only MEASURED DIC, TA and pH triples are exported. Inputs that had to be estimated are listed in each sample's
`estimated` field so the page can flag them. Units in the file: mol/L, eq/L, mg C/L (DOC), uS/cm, deg C.
"""
import csv, json, collections, statistics as st, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'carbonate-phosphate-model', 'lake_validation_data.js')
num = lambda x: (lambda v: None if v is None or math.isnan(v) else v)(_f(x))


def _f(x):
    try: return float(x)
    except (TypeError, ValueError): return None


MW = dict(TA=50.0435e3, DIC=12.011e3, Ca=40.078e3, Mg=24.305e3, Na=22.99e3, K=39.098e3, Cl=35.45e3, SO4=96.06e3,
          Si=60.08e3, NH4=14.007e3, P=30.974e3)
CODES = {'ALKCACO3': 'TA', 'D.I.C': 'DIC', 'PH': 'pH', 'CON 25': 'SC', 'CA-F': 'Ca', 'MG-F': 'Mg', 'NA-F': 'Na', 'K-F': 'K',
         'CL-F': 'Cl', 'SO4-F': 'SO4', 'SIO2-F': 'Si', 'NH3': 'NH4', 'D ORG C': 'DOC', 'SRP-P-F': 'P'}


def eccc(path, date_prefix, region):
    raw = collections.defaultdict(dict)
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        if not r['STN_DATE'].startswith(date_prefix): continue
        lon, lat, v, dep = num(r['LONGITUDE_DD']), num(r['LATITUDE_DD']), num(r['VALUE']), num(r['DEPTH_FROM'])
        a = r['ABBREV'].strip()
        if None in (lon, lat, v, dep) or not region(lat, lon) or dep >= 998 or r['SEQ_NO'] != '0' or a not in CODES: continue
        if a == 'ALKCACO3' and 'Total' not in r['FULL_NAME']: continue
        k = (r['PSN'], r['STN_DATE'][:10], dep)
        raw[k][CODES[a]] = v; raw[k]['lat'] = lat; raw[k]['lon'] = lon
    out = []
    for (psn, date, dep), s in sorted(raw.items()):
        if not all(x in s for x in ('TA', 'DIC', 'pH', 'Ca', 'Mg', 'SO4')): continue
        smp = dict(id=f'PSN {psn} {date} {dep:g} m', date=date, station=psn, depth=dep, lat=s['lat'], lon=s['lon'],
                   pH=s['pH'], temperatureC=25.0, ionicStrengthMode='ions', SC=s.get('SC'), DOC=s.get('DOC', 0),
                   estimated=['pH measurement temperature (25 °C assumed; ECCC lab pH, not reported)'])
        for k in ('TA', 'DIC', 'Ca', 'Mg', 'Na', 'K', 'Cl', 'SO4', 'Si', 'NH4', 'P'):
            smp[k if k != 'P' else 'totalP'] = s.get(k, 0)/MW[k]
        out.append(smp)
    return out


ec_erie = eccc(os.path.join(HERE, 'raw/eccc_surveillance/Lake Erie Water Quality 2000-present.csv'), '2022-08',
               lambda lat, lon: lon < -82.45 and lat < 42.1)
ec_sup = eccc(os.path.join(HERE, 'raw/eccc_surveillance/Lake Superior Water Quality 2000-present.csv'), '2024',
              lambda lat, lon: lon < -89.5)


def linfit(x, y):
    mx, my = st.mean(x), st.mean(y)
    b = sum((a-mx)*(c-my) for a, c in zip(x, y))/sum((a-mx)**2 for a in x)
    return my-b*mx, b

# Eveleth & Gabor Aug 2022: Ca, Mg, SO4 not measured -> estimated from specific conductance using ECCC Aug-2022 regression
fits = {k: linfit([s['SC'] for s in ec_erie], [s[k] for s in ec_erie]) for k in ('Ca', 'Mg', 'SO4')}
rows = list(csv.reader(open(os.path.join(HERE, 'raw/eveleth_zenodo/OWRC2022_EvelethGabor_DataShared.csv'),
                            encoding='utf-8-sig', errors='replace')))
ix = {h: i for i, h in enumerate(rows[0]) if h}
eve, seen = [], set()
for r in rows[2:]:
    if not r or r[ix['Month']] != '8': continue
    g = lambda c: num(r[ix[c]])
    key = (r[ix['Site']], r[ix['sample_depth']], r[ix['alkalinity']])
    if key in seen or g('dissolved_inorganc_carbon') is None: continue
    seen.add(key)
    sc, dep = g('specific_conductivity'), g('sample_depth')
    est = ['Ca, Mg, SO4 (estimated from conductance with ECCC Aug-2022 regression)']
    if dep > 1: est.append('bottom sample (excluded from the paper\'s own analysis)')
    eve.append(dict(id=f"Site {r[ix['Site']]} {dep:g} m", date='2022-08-02', station=r[ix['Site']], depth=dep, lat=g('Lat'),
                    lon=g('Lon'), TA=g('alkalinity')/MW['TA'], DIC=g('dissolved_inorganc_carbon')/MW['DIC'], pH=g('pH'),
                    temperatureC=g('water_temp'), ionicStrengthMode='conductance', specificConductance=sc, SC=sc,
                    Ca=fits['Ca'][0]+fits['Ca'][1]*sc, Mg=fits['Mg'][0]+fits['Mg'][1]*sc,
                    SO4=fits['SO4'][0]+fits['SO4'][1]*sc, Si=(g('silicate') or 0)*1e-6, NH4=(g('ammonium') or 0)*1e-6,
                    totalP=(g('dissolved_reactive_phosphorus') or 0)*1e-6, DOC=g('dissolved_organic_carbon') or 0,
                    estimated=est))

# UMN (Sandborn, Minor & Austin) Lake Superior bottles: same-depth measured triples only
sup_mean = {k: st.mean([s[k] for s in ec_sup]) for k in ('Ca', 'Mg', 'SO4', 'Si', 'DOC')}
grp = collections.defaultdict(lambda: dict(TA=[], DIC=[], pH=[], rows=[]))
for r in csv.DictReader(open(os.path.join(HERE, 'raw/umn_drum_sandborn/bottles.csv'))):
    k = (r['Sample_Date_UTC'], r['Latitude'][:7], r['Longitude'][:8], r['Depth'])
    G = grp[k]; G['rows'].append(r)
    if num(r['TA']) and r['TA_flag'] == '2': G['TA'].append(num(r['TA']))
    if num(r['DIC']) and r['DIC_flag'] in ('2', ''): G['DIC'].append((num(r['DIC']), r['DIC_flag']))
    if num(r['pH_measured']) and r['pH_flag'] in ('2', ''): G['pH'].append((num(r['pH_measured']), num(r['TEMP_pH'])))
umn = []
for (date, lat, lon, depth), G in sorted(grp.items()):
    if not (G['TA'] and G['DIC'] and G['pH']): continue
    r0 = G['rows'][0]; ctdT, con = num(r0['CTDTEMP']), num(r0['CTDCON'])
    est = ['Ca, Mg, SO4, Si, DOC (ECCC western Lake Superior 2024 means)']
    if any(f == '' for _, f in G['DIC']): est.append('DIC quality flag blank (not assessed)')
    smp = dict(id=f'{date} {lat},{lon} {depth} m', date=date, station=f'{lat},{lon}', depth=num(depth), lat=num(lat), lon=num(lon),
               TA=st.mean(G['TA'])*1e-6, DIC=st.mean(x for x, _ in G['DIC'])*1e-6, pH=st.mean(x for x, _ in G['pH']),
               temperatureC=G['pH'][0][1], estimated=est, **{k: sup_mean[k] for k in ('Ca', 'Mg', 'SO4', 'Si', 'DOC')})
    if con and ctdT is not None:
        sc = con/(1+0.0191*(ctdT-25)); smp.update(ionicStrengthMode='conductance', specificConductance=sc, SC=sc)
    else:
        smp.update(ionicStrengthMode='manual', ionicStrength=1.5e-3); est.append('ionic strength (1.5 mM default)')
    umn.append(smp)

data = dict(
    generated='2026-11-30',
    note='Measured DIC-TA-pH triples only. Model Y predicts pH from DIC + TA and DIC from pH + TA; nothing is fitted.',
    datasets=[
        dict(id='eccc-erie', name='ECCC · western Lake Erie', lake='Erie', period='19–20 Aug 2022',
             source='Environment and Climate Change Canada, Great Lakes Surveillance (open data, OGL-Canada)',
             methods='Lab pH (glass electrode); TA inflection-point titration; DIC acidification + IR; major ions measured',
             samples=ec_erie),
        dict(id='eveleth-erie', name='Eveleth et al. · western Lake Erie', lake='Erie', period='2 Aug 2022',
             source='Eveleth & Gabor (2024), Zenodo 10.5281/zenodo.11403345 (CC BY 4.0)',
             methods='In-situ pH (YSI EXO2 sonde); TA Gran titration (filtered on board); DIC = TDC − DOC (Shimadzu TOC-L)',
             samples=eve),
        dict(id='eccc-superior', name='ECCC · western Lake Superior', lake='Superior', period='Jun & Sep 2024',
             source='Environment and Climate Change Canada, Great Lakes Surveillance (open data, OGL-Canada)',
             methods='Lab pH (glass electrode); TA inflection-point titration; DIC acidification + IR; major ions measured',
             samples=ec_sup),
        dict(id='umn-superior', name='UMN · Lake Superior', lake='Superior', period='2022–2023',
             source='Sandborn, Minor & Austin (2025), DRUM 10.13020/5qx4-zx91 (CC BY 4.0)',
             methods='Lab pH at stated temperature (method not documented in README); TA and DIC in µmol/kg',
             samples=umn),
    ])
with open(OUT, 'w') as f:
    f.write('/* Generated by lake-data/export_validation_data.py - do not edit by hand. */\n')
    f.write('window.LAKE_DATA = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
print('wrote', OUT)
for ds in data['datasets']: print(f"  {ds['id']:14s} n={len(ds['samples'])}")
