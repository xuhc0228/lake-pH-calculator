# Model X → Model Y: Lake data validation work summary

**Course:** EECE 5050 · **Date:** November 30, 2026
**Study regions:** western Lake Superior and the western basin of Lake Erie

This document records one working session on the project. It covers the review of the outline, the search for real lake data, the diagnosis of why Model X misfits Lake Erie, and the construction of **Model Y**. Every number below was computed from downloaded open data. Section 9 lists everything that is still provisional.

---

## 1. Where we started

Model X 0.2.0 was the project's working prototype. It is a carbonate–phosphate equilibrium model with a van't Hoff temperature correction and Davies activity coefficients. Ionic strength was typed in by the user. It had passed numerical checks but had **never been compared with real lake measurements**. The research question:

> How well can a classroom carbonate-equilibrium model reproduce independently measured pH in the two study regions, and which physically justified corrections improve it?

The key requirement for validation is a sample in which **DIC, total alkalinity (TA) and pH were each measured**, not calculated from the other two. Otherwise the test is circular.

---

## 2. Review of the outline: what we agreed

| Topic | Decision |
|---|---|
| Check data availability before more model work | Agreed; done first (sections 3–4). |
| Measurement uncertainty (DIC ≈ TA makes pH predictions very sensitive) | Not a blocker. It will be **discussed together with the pH-disturbance analysis**, not as a separate gate. |
| Organic alkalinity and Ca/Mg complexes | Consider them **when analysing real lake samples**. Both are now in Model Y. |
| Which other chemicals affect pH | Investigated; see section 6 and Model Y. |
| Ionic strength | Standardize it with a tiered method (section 6.3). |
| Corrections | **Must come from scientific principles, never from fitting to the lake data.** Model Y fits no parameters. |
| Formatting (code appendices, default app mode, success criteria) | Deferred. |
| Contacting authors or agencies | **No.** This is a course project; we use openly available data only. |

---

## 3. Data sources found

### 3.1 Sources checked

| Source | Lake | What it has | Usable for validation? |
|---|---|---|---|
| **Eveleth et al. (2024), JGR-Biogeosciences**; data on Zenodo (CC BY 4.0) | Erie, western basin | TA, DIC, pH, DOC, nutrients, silicate, conductivity; Jun/Aug/Oct 2022 | **August only (24 samples).** June DIC was calculated; October pH was derived from a phycocyanin regression after the probe failed. |
| **Environment and Climate Change Canada (ECCC) Great Lakes Surveillance**, open data (OGL-Canada) | Erie | TA, DIC, lab pH, **all major ions**, silica, DOC, nutrients | **Yes: 14 samples, 19–20 Aug 2022** (12 western-basin stations, 17 days after Eveleth). |
| ECCC Great Lakes Surveillance | Superior | Same variables | **Yes: 32 western-arm samples, Jun and Sep 2024.** Earlier years lack the full set. |
| **Sandborn, Minor & Austin (2025)**, UMN repository DRUM (CC BY 4.0) | Superior | Bottle TA, DIC, lab pH with QC flags, 2021–2023 | **3 same-depth samples** (1 western arm near Duluth, 2 mid-lake). |
| Lin & Guo (2016), Sci. Rep. supplement | Both | Lake means only | Not usable (no individual samples), but used as a cross-check. |
| Minor et al. (2019), western Lake Superior | Superior | Measured TA, DIC, spectrophotometric pH | Paywalled; sample-level data not accessible. |
| EPA GLENDA | Both | TA, pH, ions; DIC apparently not measured | Needs an EPA CDX account; not used. |
| NOAA GLERL/CIGLR weekly bloom monitoring, buoys, Lake Superior NERR, USGS | Both | pH or conductivity, but no TA + DIC together | Context only. |

### 3.2 Final validation set: 73 measured samples

| Dataset | Lake | n | Ionic strength | Notes |
|---|---|---|---|---|
| ECCC, Aug 2022 | Erie | 14 | From measured major ions | Lab pH; measurement temperature not reported (25 °C assumed) |
| Eveleth et al., Aug 2022 | Erie | 24 (16 surface + 8 bottom) | From specific conductance | In-situ sonde pH; Ca/Mg/SO₄ estimated from conductance; bottom samples were excluded in the paper's own analysis |
| ECCC, Jun and Sep 2024 | Superior | 32 | From measured major ions | Lab pH, 25 °C assumed |
| UMN, 2022–2023 | Superior | 3 | From CTD conductivity | Ions estimated from ECCC Superior means; 2 samples have blank DIC flags |

---

## 4. First test: Model X against the real data

Model X systematically **overpredicted pH** in Lake Erie. The best single Lake Superior sample (UMN, near Duluth, May 2023) fit almost perfectly: pH within 0.03, DIC within 2 µmol/L.

| Dataset | pH bias (pred − meas) | DIC gap (meas − predicted from pH + TA) |
|---|---|---|
| Eveleth, Erie, Aug 2022 | **+0.56** (RMSE 0.62) | −133 µmol/L (≈ −8%) |
| ECCC, Erie, Aug 2022 | **+0.49** (RMSE 0.50) | −115 µmol/L (≈ −7%) |

**Why pH looks so bad.** In both lakes DIC is close to TA, so predicting pH from DIC + TA strongly amplifies small input errors. In the two mid-lake Superior samples, DIC errors of 24 and 49 µmol/L became pH errors of 0.36 and 0.89. The reverse direction, predicting DIC from pH + TA, is well conditioned. We therefore report residuals both ways, and the DIC view is the fairer test of the chemistry.

---

## 5. Diagnosing the Lake Erie offset: how the explanation changed

Below is how the explanation evolved, and the evidence that changed it.

### 5.1 First hypotheses (Eveleth data only)
- **Rejected or weakened:**
  - **Organic alkalinity:** far too small (DOC 2–7 mg/L gives about 10–35 µeq/L), and the high-DOC bloom sites had *smaller* offsets.
  - **CaCO₃ particles in the TA sample:** no correlation with turbidity.
  - **Photosynthesis in the sample bottles:** no correlation with chlorophyll.
  - **A constant pH-sonde offset:** a fitted constant offset left residuals of opposite sign at bloom and non-bloom sites, and needed an implausible 0.375 pH units.
- **Statistically tied:** "DIC reads low" and "TA reads high" fit the data equally well. Each needs about an 8% correction and leaves residual RMSE of about 60–65 µeq/L.
- **Random scatter:** at same-station surface/bottom pairs (identical conductivity), measured TA differed by up to 198 µeq/L. TA implied by DIC + pH differed by only about 28 on average. TA therefore carries random error consistent with the authors' stated ±5% QA tolerance.
- **Withdrawn claims:**
  - An early correlation argument (r = +0.51) was partly a shared-term artifact.
  - With n = 24, correlations below |r| ≈ 0.40 mean "no *detectable* relationship", not "no relationship".

### 5.2 The paper's methods (Eveleth et al. 2024, §2.2–2.3.4)
- **TA:** syringe-filtered (0.45 µm) on the boat immediately, then Gran titration in duplicate. This **rules out particles in the TA sample.**
- **DIC:** raw water held for up to 6 h, then filtered through a glass fibre filter. DIC = total dissolved carbon − DOC on a TOC analyzer. That is a longer, more gas-exposed path.
- **pH:** YSI EXO2 sonde, measured in the lake. October pH was derived, not measured.
- **The authors' own check:** they report r² = 0.7 between derived and measured DIC. r² cannot reveal a constant offset, so the ~8% bias is not addressed in the paper.
- **The authors' code** (Zenodo) has no Figure S1 code but shows a pH-adjustment step (`incorrectpH`, `pHadjusted` columns), probably the October fix.

### 5.3 The turning point: an independent lab shows the same offset
ECCC measured the same basin 17 days later with a **different ship, lab and methods**, and found **the same ~7% offset, very consistently** (DIC gap −115 µmol/L). A handling problem specific to Eveleth's lab could no longer be the main explanation. The likely cause had to be something both datasets share, **including the model itself**.

### 5.4 The missing chemistry: Ca/Mg carbonate ion pairs
Model X ignores CaCO₃°, MgCO₃°, CaHCO₃⁺ and MgHCO₃⁺. At pH 8.5–9.4 with about 0.7 mM Ca (western Erie in summer), roughly half of the carbonate ion is bound in pairs. The titrations count the pairs, but Model X did not. An earlier estimate that pairs matter by only ~0.005 pH was valid at pH 8.0–8.3, **not at bloom pH**.

### 5.5 Stepwise, principle-based corrections (no fitting)

| Step | ECCC Erie pH bias | ECCC Erie DIC gap | Eveleth pH bias | Eveleth DIC gap |
|---|---|---|---|---|
| 0: Model X chemistry | +0.50 | −115 | +0.57 | −133 |
| 1: + Ca/Mg carbonate, bicarbonate and sulfate ion pairs | +0.27 | −73 | +0.35 | −88 |
| 2: + silicate and ammonia alkalinity | +0.26 | −70 | +0.31 | −78 |
| 3: + organic alkalinity (Oliver et al. 1983) | **+0.23** | **−59** | **+0.28** | **−67** |

- **Silicate:** matters at Eveleth's bloom sites (up to 44 µeq/L) but is small in the ECCC data.
- **ECCC lab-pH temperature:** ruled out. Assuming 15–22 °C instead of 25 °C makes the bias worse.
- **Conductivity / ionic strength:** a minor effect, as we expected.

### 5.6 Lake Superior settles what remains
In the ECCC 2024 western-arm data, **measured DIC is below TA in every one of 32 samples**. At pH ≈ 8, carbonate chemistry requires DIC ≈ TA + 15. No realistic pH error can fix this: a 0.3 pH error moves implied DIC by only about 10 µmol/L. So about 8% of the inconsistency is in the **TA or DIC measurements**. Cross-lab comparison (Lake Superior's composition is very stable):

| Source | TA (µeq/L) | DIC (µmol/L) | DIC − TA |
|---|---|---|---|
| UMN 2021–23 (fits the model) | 828–859 | 820–880 | ≈ +20 ✓ |
| Lin & Guo 2016 | 843 | 793 | −50 |
| ECCC 2024 | 891 (mean) | 823 (mean) | −68 |

ECCC's TA reads about 40–50 µeq/L higher than the other sources, and its DIC about 40–50 µmol/L lower than UMN's. The leftover Erie gap after all corrections (−59 to −67 µmol/L) is about the same size. **Current conclusion: the remaining 5–8% offset is most likely a lab TA/DIC measurement bias, not missing chemistry or pH-electrode error.**

---

## 6. Other chemistry findings

### 6.1 Which constituents matter for pH and alkalinity
| Factor | Effect | Status |
|---|---|---|
| Ca/Mg carbonate ion pairs | Large in Erie at high pH; small in Superior | In Model Y |
| Organic alkalinity (DOC) | ~10–35 µeq/L | In Model Y |
| Silicate | Up to ~44 µeq/L at pH > 9 | In Model Y |
| Ammonia, phosphate, borate | Negligible (< 1 µeq/L) | Ammonia and phosphate in Model Y |
| Calcite saturation / whitings | Erie is supersaturated (Ω up to ~10) | Ω reported; precipitation not simulated |
| Biology (blooms) | Large swings in DIC; pH up to 9.4 | Handled by matching measurement times |
| pH electrode in dilute water | Can read low by ~0.1 | Discussed as measurement uncertainty |

### 6.2 Phosphate
At realistic orthophosphate levels, phosphate contributes **less than 1 µeq/L** to TA, against 800–2,000 µeq/L. Its effect on pH is negligible, and that is itself a result worth reporting.

### 6.3 Standardizing ionic strength (implemented in Model Y)
1. **Tier 1, major ions measured:** I = ½ Σ cᵢzᵢ².
2. **Tier 2, conductivity only:** I = 1.6 × 10⁻⁵ × specific conductance (µS/cm at 25 °C). Check that the value really is *specific* conductance; raw conductivity at 4 °C would underestimate I by about 40%.
3. **Tier 3, neither:** a flagged default (Superior 1.5 mM, Erie 4 mM).

The calculated I is about 1.5 mM in Superior and 3.4–4.1 mM in Erie. Errors of ±12–30% in I change pH by only ~0.005–0.015.

### 6.4 Correction made during the session
Young et al. (2022) compares **spectrophotometric and electrode pH** for calculating freshwater pCO₂. It is not a study of organic alkalinity, as was first assumed.

---

## 7. Model Y 0.1.0

### 7.1 What it is
Model X plus major-ion chemistry, with each new mechanism switchable:
- **Ion pairs:** CaCO₃°, MgCO₃°, CaHCO₃⁺, MgHCO₃⁺, CaSO₄°, MgSO₄°, with free Ca/Mg/SO₄ solved iteratively.
- **Silicate** (H₃SiO₄⁻) and **ammonia** (NH₃) alkalinity.
- **Organic alkalinity** (Oliver et al. 1983): 10.5 µeq of sites per mg C, pKa = 0.96 + 0.90 pH − 0.039 pH², counted between the sample pH and the pH 4.5 endpoint.
- **Ionic strength** from ions, conductance or manual input.
- **Calcite saturation (Ω)** reported.
- **No parameter is fitted to lake data.**
- New API function `dicFromPHTA()` for the well-conditioned validation direction.

### 7.2 Verification
- **Model X reproduced:** with all new mechanisms off, Model Y matches Model X 0.2.0 in **216 test combinations** (3 modes × 4 temperatures × 3 ionic strengths × 2 activity models × 3 phosphate levels), maximum relative difference 5 × 10⁻⁸.
- **Balances:** calcium, carbon and alkalinity balances close, and a pH → DIC → pH round trip closes.
- **Independent check:** the browser (JavaScript) results equal the independent Python calculations exactly.

### 7.3 Validation results (DIC gap, measured − predicted from pH + TA, µmol/L)

| Dataset | Model X chemistry | **Model Y** |
|---|---|---|
| ECCC · western Erie, Aug 2022 (14) | −115 | **−59** |
| Eveleth · western Erie, Aug 2022 (24) | −133 | **−67** |
| ECCC · western Superior, 2024 (32) | −76 | **−65** |
| UMN · Superior (3) | −25 | **−16** |

In pH terms, the Erie bias falls from about +0.5 to +0.23–0.28. As the chemistry predicts, the correction matters a lot in Erie (high Ca, high pH) and very little in Superior (low Ca, pH ≈ 8).

### 7.4 The app (`model-y.html`)
- **Validation views:** a switch between "DIC from pH + TA" (recommended) and "pH from DIC + TA".
- **Charts:** a predicted-vs-measured scatter per dataset (Model X vs Model Y, 1:1 line, tolerance band, tooltips listing estimated inputs), plus a step-by-step bias bar chart.
- **Table view** of the statistics.
- **Calculator** with western Erie and western Superior presets, per-mechanism comparison, alkalinity breakdown and species table.

---

## 8. What this means for the project

1. **We now have a concrete result for the research question:** a classroom model, a measured systematic offset, a chemically justified correction that explains roughly half of it without fitting, and independent datasets that test it.
2. **The two lakes show a principle-based contrast.** Ion pairing matters in calcium-rich, high-pH Erie and barely at all in dilute Superior.
3. **The remaining 5–8% offset is best presented as measurement uncertainty and lab bias.** It is the same size across labs and lakes, and in Superior it can't be explained by chemistry or pH. This fits the plan to discuss measurement uncertainty alongside the pH disturbance.
4. **Best reference data:** UMN's Superior samples are internally consistent. ECCC provides the most samples, but its TA and DIC should be treated as carrying about ±5% bias.

---

## 9. Limitations and open items

- **Must do before reporting:** the constants for the new reactions (ion pairs, silicate, ammonia, calcite) are PHREEQC `phreeqc.dat` values **recalled from memory**. The Oliver (1983) pKa expression is also recalled. Both need checking against the sources. The existing Model X Kw enthalpy (56.4 kJ/mol) should be checked too. (Deferred for now.)
- **ECCC lab pH temperature** is not reported; 25 °C was assumed. Lower temperatures make the fit worse, not better.
- **Eveleth samples** use Ca/Mg/SO₄ estimated from conductance. The UMN samples use ion values borrowed from ECCC.
- **Lake Superior's well-characterised data** are thin: 3 UMN samples, 1 of them western-arm and fully flagged good.
- **Not modelled:** calcite precipitation, kinetics, gas exchange, biology, pressure.
- **The Eveleth Supporting Information (Figure S1)** couldn't be downloaded automatically; Wiley blocks automated access.

---

## 10. File index (all under `outputs/`)

**Model**
- `carbonate-phosphate-model/model-y.html`: validation charts and calculator. Open in a browser and keep it with the next two files.
- `carbonate-phosphate-model/model_y.js`: the Model Y engine.
- `carbonate-phosphate-model/lake_validation_data.js`: the 73 validation samples (generated).
- `carbonate-phosphate-model/README_MODEL_Y.txt`: files, API, checks and limitations.

**Analysis (`lake-data/`)**
- `DATA_AUDIT.md`: full running audit, with every source, decision and result.
- `screen_triples.py`: finds measured triples and makes the first cross-check.
- `erie_aug_diagnostics.py`: diagnoses the Eveleth August offset.
- `ion_pair_test.py`: first ion-pair test.
- `correction_tests.py`: stepwise corrections on both Erie datasets.
- `superior_tests.py`: the same steps on ECCC western Superior.
- `export_validation_data.py`: regenerates `lake_validation_data.js`.

**Raw data (`lake-data/raw/`, as downloaded)**
- `eveleth_zenodo/`: Eveleth & Gabor 2022 CSV.
- `eveleth_paper/`: the Eveleth et al. 2024 paper (open copy from the NOAA repository).
- `eveleth_code/`: the authors' analysis code (read only, not run).
- `umn_drum_sandborn/`: UMN `bottles.csv` and its README.
- `lin_guo_2016/`: Lin & Guo supplement.
- `eccc_surveillance/`: ECCC Lake Erie and Lake Superior water-quality CSVs, plus site, method and table descriptions.

---

## 11. Key references

- Eveleth, R., Gabor, R. S., et al. (2024). Seasonal carbon budget succession in Lake Erie's western basin. *JGR-Biogeosciences* 129, e2024JG008107. https://doi.org/10.1029/2024JG008107. Data: https://doi.org/10.5281/zenodo.11403345
- Environment and Climate Change Canada. Great Lakes Water Quality Monitoring and Surveillance Data. https://open.canada.ca/data/en/dataset/cfdafa0c-a644-47cc-ad54-460304facf2e
- Sandborn, D. E., Minor, E. C., & Austin, J. A. (2025). Lake Superior inorganic carbon cycling reconstruction 2019–2023. DRUM. https://doi.org/10.13020/5qx4-zx91
- Minor, E. C., Tennant, C. J., & Brown, E. T. (2019). A seasonal to interannual view of inorganic and organic carbon and pH in western Lake Superior. *JGR-Biogeosciences* 124, 405–419. https://doi.org/10.1029/2018JG004664
- Lin, P., & Guo, L. (2016). Do invasive quagga mussels alter CO₂ dynamics in the Laurentian Great Lakes? *Scientific Reports* 6, 39078. https://doi.org/10.1038/srep39078
- Young, F. L., et al. (2022). Comparison of spectrophotometric and electrochemical pH measurements for calculating freshwater pCO₂. *L&O Methods* 20, 514–529. https://doi.org/10.1002/lom3.10501
- Chapra, S. C., Dove, A., & Warren, G. J. (2012). Long-term trends of Great Lakes major ion chemistry. *J. Great Lakes Res.* 38, 550–560. https://doi.org/10.1016/j.jglr.2012.06.010
- Abril, G., et al. (2015). Large overestimation of pCO₂ calculated from pH and alkalinity in acidic, organic-rich freshwaters. *Biogeosciences* 12, 67–78.
- Oliver, B. G., Thurman, E. M., & Malcolm, R. L. (1983). The contribution of humic substances to the acidity of colored natural waters. *Geochim. Cosmochim. Acta* 47, 2031–2035.
- USGS PHREEQC database `phreeqc.dat`: https://github.com/usgs-coupled/phreeqc3
