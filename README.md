# Lake Carbonate-Equilibrium pH Model

A carbonate–phosphate equilibrium model for lake water, validated against 73 independently measured samples from Lake Erie and Lake Superior. Built with AI coding tools for the course *Aquatic Chemistry* (Washington University in St. Louis, Fall 2026).

**Authors:** Haocheng Xu and Will Frohling (undergraduate student, Washington University in St. Louis)

**Live demo:** https://YOUR-USERNAME.github.io/lake-carbonate-ph-model/ (after enabling GitHub Pages)

## Research question

> How well can a classroom carbonate-equilibrium model reproduce independently measured lake pH, and which physically justified corrections improve it?

A fair test needs samples where DIC, total alkalinity (TA) and pH were each **measured**, not calculated from the other two. Otherwise the test is circular.

## Three model versions

| Version | Page | What it adds |
|---|---|---|
| M0 | `m0-en.html` | Ideal carbonate–phosphate equilibrium |
| Model X | `model-x-en.html` | van't Hoff temperature correction, Davies activity coefficients |
| **Model Y** | `model-y.html` | Ca/Mg carbonate, bicarbonate and sulfate ion pairs; silicate and ammonia alkalinity; organic alkalinity. Includes the lake validation charts |

All pages run in the browser with no installation.

## Key results

- **Model X overpredicted pH in Lake Erie by about +0.5** (ECCC and Eveleth et al. datasets, August 2022).
- Two independent labs showed the same ~7% offset, so the cause had to be shared, including the model itself.
- **Missing chemistry:** at bloom pH (8.5–9.4) with ~0.7 mM Ca, roughly half of the carbonate ion is bound in Ca/Mg ion pairs, which Model X ignored.
- **Stepwise, principle-based corrections with no parameter fitting** reduced the pH bias from +0.50 to +0.23 (ECCC Erie) and from +0.57 to +0.28 (Eveleth Erie).
- Lake Superior data show measured DIC below TA in all 32 samples, which carbonate chemistry does not allow at pH ≈ 8. The remaining ~8% inconsistency is therefore in the TA or DIC measurements, not the model.

Full reasoning, including hypotheses that were rejected: `docs/Model_X_to_Y_Work_Summary.md`.

## Repository layout

```
index.html                 Landing page (GitHub Pages)
m0-en.html, model-x-en.html, model-y.html    Interactive models
model_en.js, model_x_en.js, model_y.js       Calculation engines (browser or Node)
lake_validation_data.js    The 73 validation samples (generated)
test_model_en.js, test_model_x_en.js         Numerical tests: node test_model_en.js
analysis/                  Python scripts for screening samples and testing corrections
figures/                   Carbonate-system schematics
docs/                      Work summary and project rationale
```

## Data sources (raw files not included)

The raw data files are not redistributed here. The ECCC tables exceed GitHub's file-size limit. To rerun `analysis/`, download them into `analysis/raw/`:

- **Eveleth et al. (2024)**, *JGR Biogeosciences*; data on Zenodo (CC BY 4.0): Lake Erie TA, DIC, pH, August 2022.
- **Environment and Climate Change Canada**, Great Lakes Surveillance Program open data (Open Government Licence – Canada): Lake Erie and Lake Superior water quality, 2000–present.
- **Sandborn, Minor & Austin (2025)**, University of Minnesota DRUM repository (CC BY 4.0): Lake Superior bottle data.

`analysis/screened_samples.csv` and `lake_validation_data.js` contain the screened subset derived from these sources.
