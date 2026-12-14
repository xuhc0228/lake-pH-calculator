Model Y 0.1.0 - Model X + major-ion chemistry, with lake validation
=================================================================

Files (keep together in this folder)
  model-y.html               Validation charts + calculator. Open in a browser (works from the file system).
  model_y.js                 Calculation engine (browser global ModelY, or require() in Node).
  lake_validation_data.js    73 measured DIC-TA-pH lake samples. Generated - do not edit by hand.
                             Regenerate with: python3 ../lake-data/export_validation_data.py

What Model Y adds to Model X 0.2.0 (each switchable via input.mechanisms)
  ionPairs   CaCO3(aq), MgCO3(aq), CaHCO3+, MgHCO3+, CaSO4(aq), MgSO4(aq); free Ca/Mg/SO4 solved iteratively
  silicate   H3SiO4- alkalinity
  ammonia    NH3 alkalinity
  organic    DOC alkalinity, Oliver et al. (1983): 10.5 ueq/mg C, pKa = 0.96 + 0.90 pH - 0.039 pH^2,
             counted between sample pH and the pH 4.5 titration endpoint
  Ionic strength from major ions, from specific conductance (1.6e-5 x SC), or entered directly.
  Calcite saturation (Omega) is reported; precipitation is not simulated.
  Nothing is fitted to lake data.

New inputs (mol/L unless stated): Ca, Mg, SO4, Na, K, Cl, NO3, Si, NH4 (total ammonia), DOC (mg C/L),
  ionicStrengthMode ('manual' | 'ions' | 'conductance'), specificConductance (uS/cm at 25 C).
New API: dicFromPHTA(input) - DIC implied by measured pH + TA (the well-conditioned validation direction).

Checks done (2026-11-30)
  - With all mechanisms off, Model Y reproduces Model X 0.2.0 in 216 combinations
    (3 modes x 4 temperatures x 3 ionic strengths x 2 activity models x 3 phosphate levels): max rel. diff 5e-8.
  - Ca, carbon and alkalinity balances close; pH -> DIC -> pH round trip closes.
  - Browser results equal the independent Python check (lake-data/correction_tests.py, superior_tests.py).

Validation summary (measured DIC minus DIC predicted from pH + TA, umol/L; Model X chemistry -> Model Y)
  ECCC western Lake Erie, Aug 2022 (n=14)        -115 -> -59
  Eveleth et al. western Lake Erie, Aug 2022 (24) -133 -> -67
  ECCC western Lake Superior, 2024 (n=32)          -76 -> -65
  UMN Lake Superior, 2022-23 (n=3)                 -25 -> -16
  The remaining 5-8% offset matches lab-to-lab TA/DIC differences (see lake-data/DATA_AUDIT.md).

KNOWN LIMITATION - must fix before reporting
  The constants for the new reactions are PHREEQC phreeqc.dat values recalled from memory (EXTRA in model_y.js),
  and the Oliver (1983) pKa expression is also recalled. Verify both against the sources.
