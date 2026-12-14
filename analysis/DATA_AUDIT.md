# Lake data audit: independent DIC–TA–pH triples

**Date:** 2026-11-30 · **Script:** `screen_triples.py` → `screened_samples.csv`

An *independent triple* is DIC, TA, and pH each **measured** on the same sample (same station, date, depth). Calculated or derived values make validation circular and are excluded from validation.

## Files obtained (`raw/`)

| Folder | File | Source | Notes |
|---|---|---|---|
| `eveleth_zenodo/` | `OWRC2022_EvelethGabor_DataShared.csv` (23,614 B, MD5 67af4a3e…fc573) | Zenodo 10.5281/zenodo.11403345, CC BY 4.0 | Lake Erie western basin, Jun/Aug/Oct 2022 |
| `umn_drum_sandborn/` | `bottles.csv` (6,796 B) | UMN DRUM 10.13020/5qx4-zx91 | Lake Superior bottle samples 2021–2023, WOCE-style flags (2 = good, 3 = questionable, 9 = missing) |
| `lin_guo_2016/` | `srep39078-s1.pdf` | Sci. Rep. 6:39078 supplement | Lake means only (Table 1S), no sample-level data |
| `eveleth_paper/` | (empty) | NOAA IR blocked automated download | Download manually: Eveleth et al. 2024, doi:10.1029/2024JG008107 |

## Sample counts

| Lake / source | Measured triples | Excluded or partial |
|---|---|---|
| Erie, Eveleth Aug 2022 | **24** unique (2 duplicate rows removed); 18 surface, 6 deeper; sites A–R from the Maumee mouth to the Bass Islands | — |
| Erie, Eveleth Jun 2022 | 0 | 14: DIC blank in the CSV (paper: calculated) |
| Erie, Eveleth Oct 2022 | 0 | 16: pH "derived" after probe failure (paper). It is **not** reproduced from TA + DIC (RMSE 0.37), so it was derived some other way |
| Superior, UMN bottles | **3** same-depth (1 western arm near Duluth, 2 central lake off the Keweenaw, DIC flag blank) | 3 station-paired (different depths, spring); many TA-only, DIC-only, or pH-only |
| Superior, Lin & Guo 2016 | 0 usable | Means only: TA 843, DIC 793 µmol/kg (internally inconsistent with pH 7.98) |

## Cross-check with Model X equations (DIC + TA → pH; pH + TA → DIC)

Settings: ionic strength from specific conductance (I = 1.6×10⁻⁵ × SC; Superior raw CTD conductivity converted to 25 °C, otherwise 1.5 mM default). Model temperature = the temperature pH was measured at (sonde in situ for Erie; lab TEMP_pH for UMN).

| Group | n | pH bias (pred − meas) | pH RMSE | DIC meas − calc (mean, RMSE) |
|---|---|---|---|---|
| Erie Aug (measured) | 24 | **+0.57** | 0.63 | **−133**, 147 µmol/L |
| Erie Oct (pH derived) | 16 | −0.05 | 0.37 | +2, 48 µmol/L |
| Superior same-depth | 3 | +0.43 | 0.55 | −25, 31 µmol/L |
| — western arm, Duluth, 2023-05-31 | 1 | **+0.03** | — | −2 µmol/L |
| Superior station-paired | 3 | −0.06 | 0.22 | +6, 17 µmol/L |

## Interpretation

1. **Erie August has a systematic offset.** Measured DIC is about 130 µmol/L (about 8%) lower than pH + TA implies. Organic alkalinity (DOC 2–7 mg/L → about 10–35 µeq/L) is too small to explain it. Candidate causes, to resolve from the paper's methods:
   - DIC as total carbon − DOC on a TOC analyzer reads low (CO₂ loss, or DOC/TC calibration).
   - TA was titrated on unfiltered water with particulate CaCO₃ during the bloom/whiting (pH 8.3–9.4).
   - Sonde pH offset.
2. **Both lakes have DIC ≈ TA**, so predicting pH from DIC + TA strongly amplifies input errors:
   - Superior: 24 µmol DIC → 0.36 pH; 49 µmol → 0.89 pH.
   - The reverse direction (pH + TA → DIC) is well conditioned and gives residuals in interpretable units.
   - Report residuals in both pH space and DIC space.
3. **The best-quality point agrees closely.** The one western-arm Superior triple (lab pH at 19.5 °C, I = 1.5 mM default) agrees to 0.03 pH and 2 µmol/L DIC.

## Diagnosis of the Erie August offset (`erie_aug_diagnostics.py`)

**Revised after model comparison:** a systematic bias of about 8% in **either DIC (low) or TA (high)**, plus random TA error.
- Within this dataset, the two are statistically indistinguishable. Residual RMSE in TA space is 64 for DIC×1.081, 63 for TA−136, and 60 for TA×0.925.
- A constant pH offset fits clearly worse. The best fit is δ = 0.375, with RMSE 108, and it leaves residuals of opposite sign in bloom and non-bloom samples. That disfavors it.
- Telling DIC from TA requires external evidence: the paper's methods, and independent western-basin TA for August 2022 (GLENDA/ECCC).
- Correction to an earlier claim: the r = +0.51 correlation between the discrepancy and TA's deviation from the conductivity trend is **not** evidence of TA noise. It shares the TA term, and the DIC + pH–implied TA follows the same deviation (r = 0.72), so that deviation is partly real water-mass variation.
- The better evidence for TA noise is the same-station pairs. Measured TA differs by 57 µeq/L on average (up to 198); TA implied by DIC + pH differs by 28 on average.
- With n = 24, |r| < 0.40 is not significant (p = 0.05). The "no correlation" results below mean no **detectable** relationship.

- **The offset has the same sign in all 24 samples.** Expressed as DIC, measured DIC averages 7.4% (SD 3.3%) below the DIC implied by TA + pH.
- **It does not track DOC** (r = −0.21), **chlorophyll** (−0.19), **turbidity** (−0.09) or **POM** (−0.19). Bloom sites A–D actually show smaller TA discrepancies. This argues against organic alkalinity, particulate CaCO₃ in TA, and bottle photosynthesis as the main cause.
- **It does not look like a pH calibration offset.** The pH error needed to explain it ranges from 0.14 to 0.98, not a constant.
- **Two other datasets using the same DIC method (TDC − DOC on a Shimadzu TOC-L) show a similar deficit,** while the UMN Duluth triple agrees within 2 µmol/L. The comparisons are against DIC implied by their TA and pH or pCO₂:
  - Lin & Guo 2016, Superior: about −8%.
  - Lin & Guo 2016, Erie: about −5%, using TA 1872 and pCO₂ 725 µatm. The pCO₂ value comes from a search snippet and is unverified.
- **TA has large random scatter.** Surface/bottom pairs at the same station, with conductivity matching within 0–5 µS/cm, differ by up to 198 µeq/L in TA. This is consistent with the stated QA tolerance (standards within 5%, about ±90 µeq/L). The discrepancy correlates with TA's anomaly against conductivity (r = +0.51) but not with DIC's anomaly (+0.06).
- **A uniform DIC correction removes the bias but not the scatter.** Scaling DIC up by 5% cuts the pH bias from +0.56 to +0.21, but the RMSE stays at 0.41. This is fitted on the same data, so it is a diagnostic, not a validation.
- **Conclusion:** with DIC ≈ TA, these inputs cannot test Model X's temperature or activity corrections (0.03–0.06 pH). Use them in DIC space, or as a measurement-uncertainty case study.

### What the Eveleth et al. (2024) methods add (`raw/eveleth_paper/Eveleth2024_noaa.pdf`, §2.2–2.3.4)

- **Units confirmed.** The 16 August surface samples reproduce Table 1 (DIC 1630.9 vs 1631.0, DOC 303.9 vs 303.9, TA 1833.5 vs 1839.0 µmol/kg, pH 8.8 vs 8.78). Bottom samples are in the CSV but excluded from the paper's analysis.
- **pH:** YSI EXO2 sonde, in situ. October pH came from a pH–phycocyanin regression at buoy WE02, so it is not a measurement. The authors' own conclusions call for "more accurate pH monitoring".
- **TA:** syringe-filtered (0.45 µm) on the boat immediately, into 50 mL PP tubes with no headspace. Open-cell Gran titration in duplicate within 3 weeks, standards within 5%.
  - Rules out particulate CaCO₃ in TA.
  - Storage cannot raise TA (precipitation would lower it).
  - **The only route left for "TA high" is calibration/titrant bias.**
- **DIC:** raw water held in 2.5 L bottles, then filtered through 0.7 µm GF/F **within 6 h of return to shore** (the volume was recorded for POM, so a filtration rig). Stored ≤4 days at 4 °C. DIC = TDC − NPOC on a Shimadzu TOC-L.
  - A longer and more gas-exposed path than TA. Filtration under vacuum and vial transfer can strip CO₂.
  - Dark respiration in bloom water during holding would push DIC **up**, the opposite direction.
- **The authors' own check:** "DIC derived from the alkalinity–pH pair shows strong linear agreement with measured DIC (r² = 0.7)". r² is insensitive to a constant offset, so the ~8% bias found here is not addressed in the paper.
- **Authors' code** (Zenodo 10.5281/zenodo.11964957, `raw/eveleth_code/`, read only, not run):
  - **Not in it:** no Figure S1 code. The master input file `owrcmasterdf_rwf_flux.csv` is not included.
  - **Confirms:** DIC = mg C/L ÷ 12.011 (same conversion as ours). Figure 5 / Table 1 "DIC" merges June PyCO2SYS-derived DIC with Aug/Oct measured DIC (`Fig4Fig5.m` line 43).
  - **New:** the master table has `incorrectpH` and `pHadjusted` columns, so a pH correction step existed. It is most likely the October phycocyanin fix, but this is unconfirmed.
  - **New:** PyCO2SYS was run with salinity, borate, and other options (`opt_pH_scale`, `opt_k_carbonic`). Their values are not shown.
- **Updated lean:** DIC low from sample handling or the difference method > TA calibration bias > pH sonde error. Still not proven. Figure S1 (Supporting Information, not obtained) would show the offset directly.

## Independent check: ECCC surveillance, western basin, 19–20 Aug 2022 (`raw/eccc_surveillance/`, `ion_pair_test.py`)

- **14 measured triples** at 12 stations. Each has TA (total, Gran), DIC, lab pH, specific conductance and major ions (Ca, Mg, Na, K, Cl, SO₄), so ionic strength can be computed directly (I ≈ 3.4–4.1 mM). The pH measurement temperature is not reported; 25 °C is assumed.
- **Model X 0.2.0 shows the same offset as in Eveleth:** pH bias +0.49 (RMSE 0.50); DIC measured − calc −115 µmol/L, with little scatter.
  - An independent lab with different methods finds the same ~7% offset, so **an Eveleth-only handling artifact is no longer the leading explanation.** A cause common to the model, or to both datasets, is more likely.
- **Adding Ca/Mg carbonate ion pairs explains about 40% of it.** The pairs are CaCO₃°, MgCO₃°, CaHCO₃⁺ and MgHCO₃⁺, using PHREEQC constants as recalled, not yet verified against the file.
  - ECCC: pH bias → +0.27 (RMSE 0.28); DIC offset → −72 µmol/L.
  - Eveleth (Ca and Mg estimated from conductivity with the ECCC regression): pH bias → +0.34 (RMSE 0.44); DIC offset → −88 µmol/L.
  - The earlier estimate that ion pairs shift pH by only ~0.005 held at pH 8.0–8.3, not at the pH 8.5–9.4 of this bloom water.
- **Remaining ~5% unexplained.** Candidates:
  - silicate alkalinity at high pH (Eveleth Si up to 155 µmol/L);
  - pH electrode, scale or temperature (ECCC pH temperature unknown);
  - constant choices.
- **Validation caveat:** ion pairs were tested on these same data. For the report, develop on one dataset (ECCC) and test on the other (Eveleth).

## Stepwise principle-based corrections (`correction_tests.py`; nothing fitted to lake data)

| Step | ECCC pH bias / RMSE | ECCC DIC offset | Eveleth pH bias / RMSE | Eveleth DIC offset |
|---|---|---|---|---|
| 0 Model X 0.2.0 | +0.50 / 0.50 | −115 | +0.57 / 0.63 | −133 |
| 1 + Ca/Mg carbonate, bicarbonate and sulfate ion pairs | +0.27 / 0.28 | −73 | +0.35 / 0.44 | −88 |
| 2 + silicate and ammonia alkalinity | +0.26 / 0.27 | −70 | +0.31 / 0.42 | −78 |
| 3 + organic alkalinity (Oliver et al. 1983) | +0.23 / 0.24 | −59 | +0.28 / 0.40 | −67 |

- **ECCC lab-pH temperature** is ruled out as the explanation. Assuming 15–22 °C instead of 25 °C makes the bias worse (+0.30 to +0.40).
- **What remains would need a pH offset** of +0.23 (ECCC) or +0.28 (Eveleth): measured pH reading low.
  - Glass electrodes in low-ionic-strength water are reported to read low by about 0.14 (Liu et al. 2020, unverified).
  - ECCC measured pH in the lab, where low-pCO₂ bloom water can take up CO₂ from air and its pH falls.
  - Both point the right way but probably do not cover all of it.
- **All PHREEQC constants and the Oliver pKa expression are recalled from memory** and must be verified against `phreeqc.dat` and the source papers.
- **Lake Superior:** the ECCC site list has 25 western-arm stations (west of 89.5° W), including PSN 221 near Duluth. `Lake Superior Water Quality 2000-present.csv` (68 MiB, same ECCC Data Mart) is not yet downloaded.

## ECCC western Lake Superior 2024 (`superior_tests.py`)

- **32 complete samples** at 17 western-arm stations, all with ions: 17 in Jun 2024 and 15 in Sep 2024.
- **Typical values:** TA 891 µeq/L, DIC 823 µmol/L, pH 8.11, Ca 0.35 mM, I 1.5 mM.
- **The corrections behave as the chemistry predicts.** Ion pairs, silicate and organic alkalinity change Superior only slightly: DIC offset −76 → −65 µmol/L. In Erie the same steps roughly halved the bias. This matches low Ca and pH ≈ 8 in Superior.
- **The data are internally inconsistent.** Measured DIC is below TA in every sample. At pH ≈ 8, carbonate chemistry requires DIC ≈ TA + 15. The pH bias of +0.8 to +1.0 comes from this, not from the model.
  - A pH error cannot fix it. At pH 8 even a 0.3 pH error moves the implied DIC by only about 10 µmol/L.
  - So the ~70 µmol/L (~8%) gap must be in TA and/or DIC.
- **Cross-lab comparison** (Lake Superior is compositionally stable, so values from different years are comparable):

| Source | TA | DIC | DIC − TA |
|---|---|---|---|
| UMN bottles 2021–23 (internally consistent; Duluth triple fits within 0.03 pH) | 828–859 | 820–880 | ≈ +20 |
| Lin & Guo 2016 (DIC = TDC − DOC) | 843 | 793 | −50 |
| ECCC 2024 western arm | 871–931 (mean 891) | 799–858 (mean 823) | −68 |

  ECCC TA reads ~40–50 µeq/L above the other sources and its DIC ~40–50 µmol/L below UMN.
  - ECCC TA uses inflection-point titration, with a fixed pH 4.5 endpoint as fallback. A fixed endpoint can overshoot by ~30 µeq/L at this TA.
  - ECCC DIC is reported in 0.1 mg C/L steps (8.3 µmol/L).
- **Implication for Erie:** the ~60–70 µmol/L DIC-space offset left after the chemistry corrections has the same size as the Superior offset. In Superior, chemistry and pH are ruled out. So the Erie residual is more likely **TA/DIC measurement bias** (ECCC titration/DIC method; Eveleth TDC − DOC) than missing chemistry or electrode pH error. This revises the earlier lean towards pH error.

## Decisions pending

- ~~Confirm `bottles.csv` units~~. The README (`raw/umn_drum_sandborn/Readme_Sandborn_2025.txt`) confirms:
  - TA and DIC are in µmol/kg. Treated as µmol/L; the density difference is about 0.2% and negligible.
  - pH was measured at TEMP_pH (lab temperature), so Model X is run at TEMP_pH.
  - Flags are WOCE.
  - CTDCON is CTD conductivity, listed separately from the mooring's "specific conductivity", which supports converting it to 25 °C.
  - **Still not stated:** the pH method (spectrophotometric or electrode), the pH scale, and the meaning of blank flags (the README says "missing data codes: None"). These are deferred to the companion manuscript, Sandborn et al., still in review. The two mid-lake triples have blank DIC flags and stay lower-confidence.
- Read the Eveleth 2024 methods: TA filtered or unfiltered, pH source, DIC handling, why October pH differs.
- Request sample-level Minor et al. 2019 data (western arm, spectrophotometric pH) from E. Minor (UMD Large Lakes Observatory).
- Check ECCC surveillance for measured DIC (browser needed).
