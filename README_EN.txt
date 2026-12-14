Model X: Temperature and Activity Corrections
English edition | Version 0.2.0 | November 30, 2026

QUICK START
Open model-x-en.html in a web browser. It is self-contained and runs offline.
Enter the chemical inputs and select Calculate pH.
Use Export results (CSV) for numerical results or Download plot (SVG) for a vector figure.
The M0 baseline is available as m0-en.html (engine: model_en.js); Model Y extends Model X (model-y.html).
model_x_en.js provides the calculation engine separately, with English messages.

PURPOSE
Compare an ideal carbonate–phosphate equilibrium model (M0) with a prototype that includes temperature dependence and ionic activity corrections (Model X).
The current implementation has passed numerical consistency and interface checks. It has not been validated against laboratory or lake-water measurements.

INPUT CONFIGURATIONS
1. Air CO2 scan / fixed TA: specify total alkalinity, total orthophosphate, and air pCO2. The model predicts pH and equilibrium DIC, assuming equilibrium with an infinite gas reservoir.
2. DIC + TA: specify dissolved inorganic carbon, total alkalinity, and total orthophosphate. The model predicts pH and equivalent water pCO2 without imposing atmospheric equilibrium.
3. DIC + Air CO2: specify DIC, total orthophosphate, and air pCO2. The model predicts pH and the required TA. These are hypothetical states with varying TA, not CO2 addition to a fixed-TA sample.

UNITS
Temperature: degrees Celsius, allowed range 0–35.
Ionic strength: mmol/L in the interface; mol/L in the JavaScript API.
TA: microequivalents per liter in the interface; equivalents per liter in the API.
DIC: micromoles of carbon per liter in the interface; mol/L in the API.
Total orthophosphate: micromoles of phosphorus per liter in the interface; mol/L in the API.
pCO2: microatmospheres in both the interface and the API.
Total orthophosphate is the sum of H3PO4, H2PO4-, HPO4^2-, and PO4^3-. It is not total phosphorus including organic and particulate forms.

MODEL COMPARISON
M0 baseline: 25 degrees Celsius, ideal activity coefficients.
Temperature only: selected temperature, ideal activity coefficients.
Activity only: 25 degrees Celsius, selected activity treatment and ionic strength.
Model X (current): selected temperature, activity treatment, and ionic strength.
All comparisons use the same selected carbon-system constraints and total orthophosphate.
Differences between model configurations do not establish which model is empirically more accurate.

METHODS
Total pressure remains 1 atm. Density is approximated as 1 kg/L.
Temperature dependence uses a constant-enthalpy van't Hoff approximation:
ln[K(T)/K(298.15)] = -deltaH/R * (1/T - 1/298.15), with T in Kelvin.
This does not reproduce the complete temperature expressions used by PHREEQC.
Activity coefficients use the Davies equation with A(T_C)=0.5092+0.00085*(T_C-25), following Young et al. (2022), Supporting Information, Appendix A.
Neutral species have activity coefficients of 1. Ionic strength is supplied externally, not reconstructed from a complete ion inventory.
The output pH is activity-based: -log10(aH). The separate pHFree field is concentration-based: -log10([H+]/1 mol/L). Match the pH scale and measurement temperature before validating against observations.

ALKALINITY CONVENTION
TA = [HCO3-] + 2[CO3^2-] + [HPO4^2-] + 2[PO4^3-] - [H3PO4] + [OH-] - [H+].
Changing phosphate at fixed TA is not equivalent to adding pure phosphoric acid. Under this convention, adding deltaP of H3PO4 also decreases TA by deltaP before accounting for dilution.

LIMITATIONS
No salting-out or pressure corrections, calcium/magnesium complexes, mineral precipitation, organic acids, silicate, ammonia, biological processes, or reaction kinetics.
The allowed input ranges are numerical limits, not validated applicability ranges.
Example values are illustrative and are not lake-specific measurements or recommendations.
Warnings identify potentially inconsistent ionic strength or conditions needing further evaluation.
The displayed decimal places represent numerical precision, not empirical accuracy.

SOURCES
USGS PHREEQC database: reference log K and reaction enthalpy values
https://raw.githubusercontent.com/usgs-coupled/phreeqc3/master/database/phreeqc.dat
USGS documentation: reaction constants and temperature dependence
https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-50.htm
Young et al. (2022): activity correction approach, Supporting Information Appendix A
https://doi.org/10.1002/lom3.10501
NOAA CO2SYS documentation: carbonate-system parameter combinations
https://www.ncei.noaa.gov/access/ocean-carbon-acidification-data-system/oceans/co2rprt.html

API EXAMPLE
const X = require('./model_x_en.js');
const result = X.solve({
  mode: 'dic-ta', DIC: 0.0019, TA: 0.002, totalP: 2e-6,
  temperatureC: 15, ionicStrength: 0.005, activityModel: 'davies'
});
console.log(result.pH, result.pHFree, result.gamma, result.warnings);
