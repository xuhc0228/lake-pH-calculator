M0: Carbonate–Phosphate pH Model (classroom baseline)
English edition | Version 0.1.0 | Constants frozen 2026-11-28

QUICK START
Open m0-en.html in a web browser. No installation or server is needed; the calculation engine is embedded,
so the single HTML file also runs on its own.
model_en.js contains the same engine as a separate source file for further development or use in Node.js.
Run the tests (requires Node.js): node test_model_en.js
Related versions in this folder: Model X (model-x-en.html, README_EN.txt) and Model Y (model-y.html, README_MODEL_Y.txt).

SCOPE
Fixed at 25 °C, total pressure 1 atm, activity coefficients equal to 1.
Only carbonate, orthophosphate and water acid–base equilibria are included.
No temperature, pressure or activity corrections; no Ca/Mg complexes, precipitation, organic acids or biological
processes. This is not a full PHREEQC calculation.
The example inputs are not measurements from either lake. The model has passed numerical and chemical-identity
checks only; it has not been validated against laboratory or lake measurements.

THREE INPUT CONFIGURATIONS
1. gas-ta: TA, total orthophosphate, air pCO2 -> pH, equilibrium DIC.
   Gas–water equilibrium is assumed and the gas partial pressure is scanned at fixed TA. DIC changes with the gas phase.
2. dic-ta: DIC, TA, total orthophosphate -> pH, equivalent water pCO2.
   Atmospheric equilibrium is not imposed. The equivalent partial pressure describes dissolved CO2; it is not a
   measurement of the actual atmosphere.
3. dic-gas: DIC, total orthophosphate, air pCO2 -> pH, required TA.
   With DIC and the gas-phase constraint fixed, pH no longer depends on total phosphate; the required TA changes instead.
   A scan in this mode is a series of hypothetical states with different TA, not CO2 addition to one fixed-TA sample.
   If DIC <= KH*pCO2 there is no finite pH solution; the program reports an error or leaves the scan point blank.

UNITS
Web page: DIC in umol C/L; PT in umol P/L; TA in ueq/L; pCO2 in uatm.
Engine API: DIC and totalP in mol/L; TA in eq/L; pCO2 still in uatm.
PT is the sum of the acid–base forms of dissolved inorganic orthophosphate. It is not total phosphorus, which also
includes organic and particulate phosphorus.
TA reported as mg/L as CaCO3 can be converted to ueq/L by multiplying by approximately 20.
The gas input is a partial pressure, not a ppm value; the two are only numerically similar for an ideal gas at 1 atm
total pressure on a consistent humidity basis.

ALKALINITY CONVENTION
TA = HCO3 + 2*CO3 + HPO4 + 2*PO4 - H3PO4 + OH - H   (all terms in mol/L)
H2PO4 is the zero-contribution reference form for phosphate alkalinity.
Changing PT at fixed TA is not the same as adding pure phosphoric acid to one sample. For an addition of pure H3PO4
without dilution, PT increases by deltaP and TA decreases by deltaP; dosing must be modelled explicitly.
TA is an acid–base constraint that implicitly requires electroneutral spectator ions. This version does not account
for the full major-ion inventory.

CONSTANT SOURCES AND FROZEN VALUES
Source: official USGS repository phreeqc.dat, accessed 2026-11-28.
https://raw.githubusercontent.com/usgs-coupled/phreeqc3/master/database/phreeqc.dat
Carbonic acid pKa: 6.352 (= 16.681 - 10.329) and 10.329.
Phosphoric acid pKa: 2.168 (= 21.721 - 19.553), 7.207 (= 19.553 - 12.346) and 12.346.
pKw = 14; KH = 10^(-1.468). Derived from the database 25 °C log K values and frozen; no temperature expressions used.
Dilute-solution density is approximated as 1 kg/L, gas fugacity as partial pressure, and CO2* combines dissolved
CO2 and H2CO3.
Parameter-pair conventions:
https://www.ncei.noaa.gov/access/ocean-carbon-acidification-data-system/oceans/co2rprt.html

ALGORITHM AND API
Species fractions are calculated from H+, then the TA or DIC balance is solved by bisection on pH between -2 and 16.
const M = require('./model_en.js');
const r = M.solve({ mode: 'dic-ta', DIC: 0.0019, TA: 0.002, totalP: 0.000002 });
console.log(r.pH, r.species);
const rows = M.scan({ mode: 'gas-ta', TA: 0.002, totalP: 0.000002 }, 280, 1200, 101);

OUTPUT
The page shows pH, species concentrations, alkalinity contributions and the solver residual, with CSV and SVG export.
The CSV contains the inputs, mode, version, the selected point, the scan points, the zero-phosphate control and
no-solution flags. The SVG contains the curves and an input description: green is the selected PT, the dashed
brown line is the zero-phosphate control.
Displayed decimal places and very small balance residuals reflect numerical precision only, not predictive accuracy.

CHECKS (2026-11-30)
Original M0 tests: 1,695 assertions passed (algebra, mass balance, independent limiting cases, cross-mode
consistency, invalid inputs). test_model_en.js runs the same tests on the English engine.
These are numerical checks, not laboratory or field validation.

NEXT STEPS (as planned for M0)
If the course uses different constants, replace them in one place and rerun the tests.
Model X adds temperature and activity corrections on this core; Model Y adds major-ion chemistry and lake validation.
