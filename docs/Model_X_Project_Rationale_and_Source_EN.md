# Model X: Project Rationale, Development Plan, and Complete English Source

**Course:** EECE 5050  
**Project focus:** Western Lake Superior and the western basin of Lake Erie  
**Snapshot date:** November 30, 2026  
**Software version:** Model X 0.2.0, English edition

This document records the project's development decisions and their rationale, describes the current mathematical model, and preserves the complete English calculation engine and standalone browser application. It is a development record rather than a report of completed experimental findings.

**Current status:** M0 and Model X are working prototypes that have passed numerical and interface checks. Neither has yet been validated against independent laboratory or lake-water measurements. Lake-specific models have not yet been implemented.

## 1. Project motivation and research question

The original outline proposed moving from controlled experiments to applications in Western Lake Superior and the western basin of Lake Erie. Instructor feedback recognized the specific locations and methodological approach as strengths, while asking for clearer connections to aquatic chemistry principles and more original analysis beyond a literature summary. The feedback did not explicitly require new field sampling.

Our practical constraint is that we cannot collect water samples or conduct our own laboratory experiments. The project therefore uses theory, published experimental measurements, and publicly available monitoring or research data.

The central research question is:

> How well can a classroom-based carbonate equilibrium model reproduce independently measured pH in the two study regions, and which physically justified corrections improve its performance?

An optional extension is to compare the pH responses of different water compositions to explicitly defined CO₂ or acid–base perturbations. This extension is not required to complete the core project.

## 2. How the project scope developed

### 2.1 From whole-lake inputs to the chemistry of sampled water

We initially considered modeling the combined effects of external inputs, such as atmospheric CO₂, tributary chemistry, and industrial discharges, and then identifying which inputs were most harmful. This would require a sufficiently complete inventory of external loads, internal transformations, mixing, and water exchange. That information is unlikely to be available consistently for both lakes within this course project.

We therefore narrowed the task to the equilibrium chemistry of sampled water. Measured DIC, alkalinity, temperature, and relevant ion information summarize the chemical state at a particular location and time. The model can test whether that state is consistent with an independently measured pH without reconstructing every upstream source.

This choice also limits the interpretation: reconstructing pH does not establish which factory, river, or biological process caused the measured composition.

### 2.2 From predicting a measurable variable to testing a chemical explanation

We discussed carbonate concentrations and pCO₂ as possible outputs, but predicting a variable simply because it is measurable does not by itself define a useful research question. The project became more focused when the purpose shifted to evaluating a mechanistic explanation of pH and understanding the effects of model assumptions.

For the lake-validation stage, the preferred configuration is:

**Measured DIC + measured TA + appropriate temperature and ion information → predicted pH → comparison with independently measured pH.**

The independent pH measurement is withheld from that prediction. If DIC was calculated from the same TA and pH, using it to “predict” that pH would be circular validation.

### 2.3 From a complex model at the outset to a sequence of transparent models

We agreed to start with classroom equations and add complexity only when it has a chemical basis and can be evaluated. This produces an interpretable comparison rather than a model with many unexplained fitting factors.

The intended sequence is:

1. Establish M0 as a reproducible reference model.
2. Develop Model X with temperature and activity corrections.
3. Evaluate the implementation using published controlled experiments.
4. Apply the framework to independently measured lake-water samples.
5. Add further mechanisms only when supported by the data and chemistry.

A correction is not automatically an improvement. Improvement must be demonstrated using independent measurements and appropriate error metrics.

### 2.4 Why phosphate was included in the first program

The first executable prototype was requested to include DIC and phosphoric acid/phosphate chemistry. We implemented the complete acid–base distribution of dissolved orthophosphate alongside carbonate chemistry and water dissociation.

This expands the alkalinity calculation beyond carbonate alone. It does **not** implement phosphorus removal, adsorption, calcium-phosphate precipitation, or phosphate incorporation into calcium carbonate.

## 3. Planned model versions and completion status

| Component | Purpose | Status at this snapshot |
|---|---|---|
| M0 | Ideal reference calculation at 25°C and 1 atm | Implemented and numerically checked |
| Model X | Temperature dependence and ionic activity treatment | Initial implementation complete; not empirically validated |
| Laboratory evaluation | Compare predictions with independent experimental measurements | Supporting Information obtained; full paired data not yet assembled |
| Model Superior | Apply the framework to Western Lake Superior | Planned |
| Model Erie | Apply the framework to western Lake Erie | Planned |
| Comparative analysis | Assess model errors, seasonal differences, and uncertainty | Pending validation data |
| Perturbation analysis | Evaluate ΔpH under defined additions or boundary changes | Optional |

The intended lake-specific versions will use a common chemical framework with data-supported parameter configurations and, if necessary, additional mechanisms. They should not receive arbitrary different equations merely to make them distinct.

M0 currently uses documented reference constants. The course's own tables and conventions have not yet been supplied for an exact comparison, so we should not claim that its constants necessarily match every classroom calculation.

## 4. What Model X currently does

The program calculates equilibrium pH, carbonate and phosphate species concentrations, alkalinity contributions, and the carbon-system variable not supplied as an input. It supports a CO₂ scan, displays comparisons with M0, and exports numerical results as CSV and curves as SVG.

The standalone English application is [model-x-en.html](carbonate-phosphate-model/model-x-en.html). The English calculation engine is [model_x_en.js](carbonate-phosphate-model/model_x_en.js), and the short user guide is [README_EN.txt](carbonate-phosphate-model/README_EN.txt).

### 4.1 Three input configurations

| API mode | Carbon-system inputs | Main outputs | Boundary condition |
|---|---|---|---|
| `dic-ta` | DIC and TA | pH, species, equivalent water pCO₂ | DIC is prescribed; atmospheric equilibrium is not imposed |
| `gas-ta` | Gas pCO₂ and TA | pH, species, equilibrium DIC | Equilibrium with an infinite gas reservoir |
| `dic-gas` | DIC and gas pCO₂ | pH, species, required TA | Both carbon constraints prescribed; TA is inferred |

Temperature, orthophosphate total, and activity settings supplement the selected pair. TA, DIC, and pCO₂ are not all imposed as independently adjustable constraints in a single calculation. This parameter-pair structure follows the general carbonate-system approach described in the [NOAA CO2SYS documentation](https://www.ncei.noaa.gov/access/ocean-carbon-acidification-data-system/oceans/co2rprt.html).

In `dic-gas` mode, the prescribed DIC and CO₂ already determine pH within the current model. Changing total phosphate changes the inferred TA rather than pH. A scan in this mode represents hypothetical states with different required alkalinities; it is not CO₂ addition to one fixed-TA water sample.

Air pCO₂ is used as a boundary condition only when gas–water equilibrium is explicitly assumed. An equivalent water pCO₂ calculated in `dic-ta` mode need not equal ambient atmospheric pCO₂.

### 4.2 Units

| Quantity | Browser interface | Calculation API |
|---|---|---|
| DIC | μmol C/L | mol/L |
| Total dissolved orthophosphate, Pₜ | μmol P/L | mol/L |
| Total alkalinity, TA | μeq/L | eq/L |
| Ionic strength, I | mmol/L | mol/L |
| Temperature | °C | °C |
| pCO₂ | μatm | μatm |
| Total pressure | Fixed at 1 atm | Fixed at 1 atm |

Pₜ denotes dissolved inorganic orthophosphate, not total phosphorus including organic and particulate material. The pCO₂ input is a partial pressure; it should not be silently interpreted as a ppm mole fraction under arbitrary pressure or humidity conditions.

## 5. Governing equations and implementation choices

### 5.1 Component balances

The carbonate balance is

$$
C_T=[CO_2^*]+[HCO_3^-]+[CO_3^{2-}].
$$

Here CO₂* represents dissolved CO₂ and carbonic acid as a combined species.

The phosphate balance is

$$
P_T=[H_3PO_4]+[H_2PO_4^-]+[HPO_4^{2-}]+[PO_4^{3-}].
$$

The implemented alkalinity convention is

$$
TA=[HCO_3^-]+2[CO_3^{2-}]+[HPO_4^{2-}]
+2[PO_4^{3-}]-[H_3PO_4]+[OH^-]-[H^+].
$$

H₂PO₄⁻ is the zero-contribution reference form for phosphate alkalinity in this expression. TA is an imposed chemical constraint that implicitly requires suitable spectator ions; the program does not reconstruct the entire major-ion charge inventory.

Changing Pₜ while holding TA fixed is a composition comparison, not an experiment adding pure H₃PO₄. Under this convention, adding ΔP of pure phosphoric acid also decreases TA by ΔP before dilution is accounted for.

### 5.2 Activities and pH

Using a concentration standard state of 1 mol/L,

$$
a_i=\gamma_i[i]/c^\circ,
\qquad pH=-\log_{10}(a_{H^+}).
$$

The program separately reports

$$
pH_{free}=-\log_{10}([H^+]/c^\circ).
$$

These two outputs coincide when γH = 1. They must not be interchanged when comparing the model with measurements. An operational electrode pH measurement also requires attention to its calibration and reported scale; simply labeling a model output “pH” does not resolve that comparison.

### 5.3 Temperature correction

The current implementation uses the constant-enthalpy van't Hoff approximation:

$$
\ln\left[\frac{K(T)}{K(298.15)}\right]
=-\frac{\Delta H}{R}\left(\frac{1}{T}-\frac{1}{298.15}\right).
$$

T is in Kelvin and R is 8.31446261815324 J mol⁻¹ K⁻¹. Reaction enthalpies are derived from the corresponding reactions in the USGS database, reversing signs or subtracting cumulative reactions where necessary. The [USGS reaction-species documentation](https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-50.htm) explains the use of reaction enthalpy for temperature dependence.

This is an explicitly chosen approximation. It does not reproduce the complete temperature expressions used by PHREEQC. The interface permits 0–35°C, but that numerical input window is not an experimentally established accuracy range for Model X.

### 5.4 Activity correction

Model X offers either ideal activities or the Davies equation:

$$
\log_{10}\gamma_i=-A(T_C)z_i^2
\left(\frac{\sqrt I}{1+\sqrt I}-0.3I\right),
$$

with

$$
A(T_C)=0.5092+0.00085(T_C-25).
$$

The A(T) approximation follows the code in Appendix A of the Supporting Information supplied for [Young et al. (2022)](https://doi.org/10.1002/lom3.10501). That appendix is inside the Supporting Information document, not a separate attachment. Their study calculates freshwater pCO₂ from pH and alkalinity and evaluates measurement and ionic-strength effects. Our current Model X is a separate implementation, not a reproduction of every part of their code.

Ionic strength is currently supplied externally. Model X does not yet estimate it iteratively from a complete measured major-ion composition. Neutral species have γ = 1; salting-out is not implemented.

Thermodynamic constants are converted to concentration-based constants before species calculations. For example,

$$
K_{1,c}=\frac{K_1}{\gamma_H\gamma_{HCO_3}},
\qquad
K_{2,c}=\frac{K_2\gamma_{HCO_3}}{\gamma_H\gamma_{CO_3}}.
$$

This treatment avoids applying activity corrections twice. A warning is returned when the supplied ionic strength is below the estimated minimum compatible with modeled charged species and monovalent charge-balancing ions. The warning does not silently alter the user's input.

### 5.5 Gas equilibrium

Where imposed, gas–water equilibrium is represented by

$$
[CO_2^*]=K_H(T)\,pCO_2.
$$

The code converts μatm to atm internally. Henry's constant receives a temperature correction only. Gas fugacity is approximated by partial pressure, and solution density by 1 kg/L. Gas-exchange rates and equilibration times are outside the model.

### 5.6 Reference values and numerical solution

The frozen 25°C values are carbonate pK₁ = 6.352 and pK₂ = 10.329; phosphate pK₁ = 2.168, pK₂ = 7.207, and pK₃ = 12.346; pKw = 14; and KH = 10⁻¹·⁴⁶⁸. They were derived from the [USGS `phreeqc.dat` database](https://raw.githubusercontent.com/usgs-coupled/phreeqc3/master/database/phreeqc.dat). The exact values and enthalpy arithmetic are included in Appendix A below.

The solver evaluates species distributions at trial pH values and uses bisection over pH −2 to 16 to satisfy the selected TA or DIC constraint. This broad numerical bracket is not a claim of environmental applicability at extreme pH.

## 6. Illustrative output and what it means

For the example TA = 2,000 μeq/L, Pₜ = 2 μmol/L, gas pCO₂ = 420 μatm, selected temperature = 15°C, and selected I = 5 mmol/L, the current program returns:

| Configuration | Temperature | Activity treatment | Calculated pH |
|---|---|---|---|
| M0 baseline | 25°C | Ideal | 8.48446 |
| Temperature only | 15°C | Ideal | 8.42234 |
| Activity only | 25°C | Davies, I = 5 mmol/L | 8.44968 |
| Model X | 15°C | Davies, I = 5 mmol/L | 8.38868 |

These values illustrate how the implemented assumptions affect a calculation. They are not measurements from either lake, evidence that one version is more accurate, or a prediction of a universal temperature response. In particular, temperature sensitivity depends on which carbon-system quantities and boundary conditions are held fixed.

## 7. Verification completed and validation still required

Completed checks include:

- M0 numerical tests, including component balances, limiting cases, invalid inputs, and consistency between parameter pairs.
- Model X checks of thermodynamic mass-action relationships, carbonate and phosphate balances, pH-scale consistency, recovery of M0, temperature limits, and cross-mode agreement.
- Exact numerical parity between the English engine and the original development engine across 36 tested combinations.
- Browser checks covering the three input configurations, warnings, invalid inputs, reset behavior, CSV/SVG downloads, and responsive layout.

These checks establish implementation consistency. They do not establish predictive accuracy in real water.

The preferred laboratory-validation workflow is to assemble independently measured input–output pairs, retain measurement methods and uncertainties, and compare the prediction with the withheld observation. Young's Supporting Information contains the model code and summary material, but the complete paired experimental dataset has not yet been assembled here. The published data identifier is [10.6073/pasta/c3bd7a65cfafa464b89857c5e375d20d](https://doi.org/10.6073/pasta/c3bd7a65cfafa464b89857c5e375d20d).

For lake validation, samples should be paired by station, date, depth, and measurement conditions. Evaluate mean bias, MAE or RMSE, and residual patterns. If parameters are adjusted using some observations, retain independent dates or stations for evaluation.

## 8. Lake data candidates and remaining decisions

| Source | Intended role | Qualification to resolve before use |
|---|---|---|
| [Minor et al. (2019), Western Lake Superior](https://doi.org/10.1029/2018JG004664) | Seasonal lake chemistry and potential independent sample pairs | Alkalinity was not measured for every sample; inspect actual complete combinations and inorganic-carbon definitions |
| [Eveleth et al. (2024), western Lake Erie](https://doi.org/10.1029/2024JG008107), with [open data](https://zenodo.org/records/11403345) | Seasonal/spatial carbon chemistry; prioritize August 2022 for initial screening | June DIC was calculated from TA and pH; October pH was estimated after probe failure, so neither is equivalent to an independent DIC–TA–pH triple |
| [EPA GLENDA](https://catalog.data.gov/dataset/great-lakes-environmental-database-glenda) | Longer-term context and chemical-condition ranges | Simultaneous independent DIC coverage has not been established; public download requires a CDX account |
| [NOAA/CIGLR western Erie monitoring](https://www.ncei.noaa.gov/metadata/granule/geoportal/rest/metadata/item/GLERL-CIGLR-HAB-LakeErie-water-qual.0187718/html) | Temperature, nutrients, oxygen, and biological context | Do not assume it supplies a complete carbonate-system validation dataset |

Government monitoring and research datasets serve different purposes. A long record of pH and alkalinity can provide valuable context without necessarily providing an independent third carbonate-system variable for model validation.

The lake-specific versions should be determined by data availability and observed model behavior. Representative defaults may eventually be organized by season or region, but they should be labeled with their sources and ranges. Default values must not be substituted for actual sample measurements without marking that substitution.

## 9. Limitations and future extensions

Current omissions include pressure corrections, calcium/magnesium complexes, mineral reactions, organic alkalinity, silicate, ammonia, biological metabolism, transport, and reaction kinetics. Model X also does not yet provide per-species user overrides of activity coefficients or a complete-ion calculation of ionic strength.

The 1982 study by [Plummer and Busenberg](https://doi.org/10.1016/0016-7037(82)90056-4) is a candidate reference for a later extended Debye–Hückel and calcium-complexation implementation. Those mechanisms have not been implemented merely because some reference constants are drawn from the same broader thermodynamic literature.

Future development should proceed in this order:

1. Audit Model X against published calculations, including its temperature and pH conventions.
2. Assemble the laboratory validation dataset and quantify errors.
3. Count complete, independent sample pairs in each lake dataset.
4. Establish lake-specific configurations and evaluate them on independent samples.
5. Add mechanisms only where evidence and data justify them.
6. If feasible, evaluate perturbation data from experiments on collected lake water; otherwise label perturbation results as conditional simulations.

The completed project should deliver a reproducible program, documented inputs, validation plots, and an explanation of which assumptions matter. It need not claim a new thermodynamic theory or a complete causal model of lake pollution.

## 10. Running and reusing the software

For the browser interface, open `model-x-en.html`. It contains the full model and interface inline and does not require a server or third-party packages. The links to the M0 baseline (`m0-en.html`) and Model Y (`model-y.html`) assume the files remain in the same folder.

For programmatic use, save the code in Appendix A as `model_x_en.js` and run an example with Node.js:

```javascript
const X = require('./model_x_en.js');

const input = {
  mode: 'dic-ta',
  DIC: 0.0019,          // mol C/L
  TA: 0.002,            // eq/L
  totalP: 2e-6,         // mol P/L
  temperatureC: 15,
  ionicStrength: 0.005, // mol/L; interface uses mmol/L
  activityModel: 'davies'
};

const result = X.solve(input);
console.log(result.pH, result.pHFree, result.species, result.warnings);
console.table(X.compare(input));

const curve = X.scan({
  mode: 'gas-ta', TA: 0.002, totalP: 2e-6,
  temperatureC: 15, ionicStrength: 0.005, activityModel: 'davies'
}, 280, 1200, 101);
console.log(curve);
```

The browser application in Appendix B includes the same engine plus interface, charting, and export code. The duplication is intentional: Appendix A is convenient for analysis scripts, while Appendix B can independently reconstruct the full application. These are exact source snapshots, not shortened pseudocode.

## Appendix A. Complete English calculation engine

File: `model_x_en.js`  
SHA-256 of UTF-8 source: `99dcbf41a4ccc2d96670127cf6516e9b2c70a5227ccfb7a8412dd3c0a4ed0b7d`

```javascript
/* Model X 0.2.0: carbonate + phosphate, 0-35 C, fixed external ionic strength.
 * mol/L, eq/L, microatm. Density=1 kg/L approximation. Total pressure=1 atm.
 * Temperature: constant-enthalpy van't Hoff, NOT the full PHREEQC analytic fit.
 * Enthalpies derived by reaction subtraction from USGS phreeqc.dat (2026-11-30).
 * Davies A(T) approximation follows Young 2022 Supporting Information Appendix A.
 * Neutral species gamma=1; no salting-out, complexes, minerals or kinetics.
 * pH = -log10(aH), pHFree = -log10([H+]/1 mol/L). Never mix these for validation.
 */
(function(root){
 'use strict';
 const REFERENCE=Object.freeze({KC1:10**-6.352,KC2:10**-10.329,KP1:10**-2.168,KP2:10**-7.207,KP3:10**-12.346,KW:1e-14,KH:10**-1.468});
 // J/mol for dissociations and CO2 gas dissolution respectively.
 const DH=Object.freeze({KC1:(5.738-3.561)*4184,KC2:3.561*4184,KP1:10100-4.52*4184,KP2:(4.52-3.53)*4184,KP3:3.53*4184,KW:56400,KH:-4.776*4184});
 function range(x,name,min,max){if(typeof x!=='number'||!Number.isFinite(x)||x<min||x>max)throw new Error(`${name} must be a finite number between ${min} and ${max}.`);return x;}
 function conditions(input={}){
  const temperatureC=range(input.temperatureC??25,'Temperature (°C)',0,35),ionicStrength=range(input.ionicStrength??0,'Ionic strength (mol/L)',0,.1);
  const activityModel=input.activityModel??'davies';if(!['ideal','davies'].includes(activityModel))throw new Error('Activity model must be ideal or davies.');
  const T=temperatureC+273.15,thermo={};
  for(const [key,value] of Object.entries(REFERENCE))thermo[key]=value*Math.exp(-DH[key]/8.31446261815324*(1/T-1/298.15));
  const A=.5092+(temperatureC-25)*.00085;
  const logg=activityModel==='ideal'?0:-A*(Math.sqrt(ionicStrength)/(1+Math.sqrt(ionicStrength))-.3*ionicStrength);
  const g1=10**logg,g2=10**(4*logg),g3=10**(9*logg);
  const gamma={CO2:1,H: g1,OH:g1,HCO3:g1,CO3:g2,H3PO4:1,H2PO4:g1,HPO4:g2,PO4:g3};
  // Convert thermodynamic constants to concentration constants once, not twice.
  const apparent={KC1:thermo.KC1/(g1*g1),KC2:thermo.KC2/g2,KP1:thermo.KP1/(g1*g1),KP2:thermo.KP2/g2,KP3:thermo.KP3*g2/(g1*g3),KW:thermo.KW/(g1*g1),KH:thermo.KH};
  return {temperatureC,pressureAtm:1,ionicStrength,activityModel,thermo,apparent,gamma};
 }
 function rootPH(f){let lo=-2,hi=16,fl=f(lo),fh=f(hi);if(!Number.isFinite(fl)||!Number.isFinite(fh)||fl*fh>0)throw new Error('No finite solution was found between pH −2 and 16. Check the inputs.');if(fl===0)return lo;if(fh===0)return hi;for(let i=0;i<100;i++){const mid=(lo+hi)/2,fm=f(mid);if(fm===0||hi-lo<1e-11)return mid;if((fm>0)===(fl>0)){lo=mid;fl=fm;}else hi=mid;}return(lo+hi)/2;}
 function solve(input){
  const cfg=conditions(input),k=cfg.apparent,g=cfg.gamma;
  const {mode,TA,DIC,pCO2,totalP=0}=input;
  range(totalP,'Total orthophosphate (mol/L)',0,.1);
  if(!['dic-ta','gas-ta','dic-gas'].includes(mode))throw new Error('Unknown input configuration.');
  if(mode!=='dic-gas')range(TA,'Total alkalinity (eq/L)',-.1,.1);
  if(mode!=='gas-ta')range(DIC,'DIC (mol/L)',mode==='dic-gas'?Number.MIN_VALUE:0,.1);
  if(mode!=='dic-ta')range(pCO2,'CO₂ partial pressure (μatm)',Number.MIN_VALUE,1e6);
  if(mode==='dic-gas'&&DIC<=k.KH*pCO2*1e-6)throw new Error('DIC is at or below the dissolved CO₂ required by gas–water equilibrium; no finite pH solution exists.');
  function state(pH){
   const H=10**-pH/g.H,OH=k.KW/H;
   let CO2,HCO3,CO3;
   if(mode==='dic-ta'){const d=H*H+k.KC1*H+k.KC1*k.KC2;CO2=DIC*H*H/d;HCO3=DIC*k.KC1*H/d;CO3=DIC*k.KC1*k.KC2/d;}
   else{CO2=k.KH*pCO2*1e-6;HCO3=CO2*k.KC1/H;CO3=HCO3*k.KC2/H;}
   const terms=[H**3,k.KP1*H*H,k.KP1*k.KP2*H,k.KP1*k.KP2*k.KP3],d=terms.reduce((a,b)=>a+b,0);
   const [H3PO4,H2PO4,HPO4,PO4]=terms.map(t=>totalP*t/d);
   const carbonAlkalinity=HCO3+2*CO3,phosphateAlkalinity=HPO4+2*PO4-H3PO4,waterAlkalinity=OH-H;
   return {pH,pHFree:-Math.log10(H),DIC:CO2+HCO3+CO3,totalP,TA:carbonAlkalinity+phosphateAlkalinity+waterAlkalinity,pCO2:CO2/k.KH*1e6,carbonAlkalinity,phosphateAlkalinity,waterAlkalinity,species:{CO2,HCO3,CO3,H3PO4,H2PO4,HPO4,PO4,H,OH}};
  }
  const pH=rootPH(p=>{const r=state(p);return mode==='dic-gas'?r.DIC-DIC:r.TA-TA;});
  const out=state(pH),s=out.species;
  // Minimum compatible I from modeled ions and monovalent charge-balancing ions.
  const negative=s.HCO3+2*s.CO3+s.H2PO4+2*s.HPO4+3*s.PO4+s.OH;
  const ionicStrengthLowerBound=.5*(s.H+s.OH+s.HCO3+4*s.CO3+s.H2PO4+4*s.HPO4+9*s.PO4+Math.abs(s.H-negative));
  const warnings=[];
  if(cfg.activityModel==='davies'&&cfg.ionicStrength+1e-9<ionicStrengthLowerBound)warnings.push('The specified ionic strength is below the minimum required by the modeled ions and charge balance. Treat this as an artificial sensitivity case, not a self-consistent water sample.');
  if(cfg.ionicStrength>.02)warnings.push('Ionic strength exceeds 0.02 mol/L. The dilute-solution approximation and omission of salting-out require further evaluation.');
  if(pH<4||pH>10)warnings.push('The result is outside the typical lake-water pH range. Other potentially important species are not included.');
  return {...out,...cfg,mode,version:'Model-X-0.2.0',ionicStrengthLowerBound,warnings,alkalinityResidual:mode==='dic-gas'?null:out.TA-TA,carbonResidual:mode==='gas-ta'?null:out.DIC-DIC};
 }
 function scan(input,min,max,count=101){
  if(!['gas-ta','dic-gas'].includes(input.mode))throw new Error('This input configuration does not support a gas-phase scan.');
  range(min,'Minimum pCO₂',Number.MIN_VALUE,1e6);range(max,'Maximum pCO₂',Number.MIN_VALUE,1e6);range(count,'Number of points',2,501);
  if(max<=min||!Number.isInteger(count))throw new Error('The upper limit must exceed the lower limit, and the number of points must be an integer.');
  conditions(input);
  return Array.from({length:count},(_,i)=>{const pCO2=min+(max-min)*i/(count-1);try{return solve({...input,pCO2});}catch(e){return {pCO2,error:e.message};}});
 }
 function compare(input){return [
  ['M0 baseline', {...input,temperatureC:25,ionicStrength:0,activityModel:'ideal'}],
  ['Temperature only', {...input,ionicStrength:0,activityModel:'ideal'}],
  ['Activity only', {...input,temperatureC:25}],
  ['Model X (current)', input],
 ].map(([label,setting])=>{try{return {label,...solve(setting)};}catch(e){return {label,...conditions(setting),error:e.message};}});}
 const api=Object.freeze({REFERENCE,DH,conditions,solve,scan,compare});
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.ModelX=api;
})(typeof globalThis!=='undefined'?globalThis:this);
```

## Appendix B. Complete standalone English application

File: `model-x-en.html`  
SHA-256 of UTF-8 source: `824e8eb9a637e592fd72c38cb2947e7ee11e4c0ff582ba6289d1755487376107`

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Model X | Temperature and Activity Corrections</title>
<style>
:root{--ink:#18362f;--muted:#62756e;--paper:#f3f5f0;--line:#dce4dc;--accent:#146c53;--orange:#a86b25}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC",sans-serif}main{max-width:1240px;margin:auto;padding:36px 28px 56px}.eyebrow{font-size:12px;letter-spacing:2px;color:var(--accent);font-weight:700}h1{font-size:30px;line-height:1.3;margin:10px 0}h2{font-size:18px;margin:0 0 16px}p{margin:8px 0}.muted,small{color:var(--muted)}.tags{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 24px}.tag{font-size:12px;background:#e4ece3;border-radius:20px;padding:4px 12px}.layout{display:grid;grid-template-columns:370px 1fr;gap:22px;align-items:start}.panel{background:white;border:1px solid var(--line);border-radius:18px;padding:24px}.stack{display:grid;gap:18px}label{display:block;font-size:13px;font-weight:650;margin:16px 0 6px}input,select,button{font:inherit}input,select{width:100%;border:1px solid #bccbc1;border-radius:8px;padding:9px 10px;background:white;color:var(--ink)}input:focus,select:focus{outline:2px solid #8fc6b1;outline-offset:1px}input:disabled{background:#f2f4f1;color:#829187}button{border:0;border-radius:9px;background:var(--accent);color:white;padding:10px 17px;cursor:pointer;font-weight:650}button.secondary{background:#e9efe8;color:var(--ink)}button:disabled{opacity:.45;cursor:default}.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}.note{background:#f2f6ef;border-left:3px solid #8aab8e;padding:12px 14px;font-size:13px;margin:16px 0}.hint{font-size:12px;display:block;margin-top:5px}.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}.stats{display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:12px}.stat{background:#f5f8f2;border-radius:12px;padding:16px}.stat .value{font-size:27px;font-weight:650;line-height:1.4;font-variant-numeric:tabular-nums}.stat:first-child .value{font-size:40px;color:var(--accent)}.stat .label{font-size:12px;color:var(--muted)}#error{background:#fff0e8;color:#8a3419;padding:12px 16px;border-radius:10px;margin-bottom:18px}svg{width:100%;height:auto;display:block}#chartText{font-size:13px;color:var(--muted);margin-top:8px}.legend{display:flex;gap:20px;font-size:12px;margin-top:10px}.dot{display:inline-block;width:18px;height:3px;vertical-align:middle;margin-right:6px;background:var(--accent)}.dot.orange{background:var(--orange)}table{width:100%;border-collapse:collapse;font-size:13px}td,th{text-align:left;border-bottom:1px solid #edf0eb;padding:9px 4px}td:last-child,th:last-child{text-align:right;font-variant-numeric:tabular-nums}details{margin-top:22px}summary{cursor:pointer;font-weight:650}code{font-size:13px}.formula{padding:10px;background:#f5f7f3;overflow-x:auto;font:13px/1.8 monospace}a{color:var(--accent)}[hidden]{display:none!important}footer{font-size:12px;color:var(--muted);margin-top:24px}#status{font-size:12px;margin-top:12px;color:var(--muted)}@media(max-width:850px){.layout{grid-template-columns:1fr}main{padding:22px 16px}.panel{padding:18px}h1{font-size:27px}}@media(max-width:500px){.stats{grid-template-columns:1fr}.stat{padding:12px}.stat:first-child .value{font-size:34px}}
.stack,.panel{min-width:0}select{font-size:14px}.legend{flex-wrap:wrap}.stat .value{font-size:25px}.table-scroll{max-width:100%;overflow-x:auto}.comparison-table{min-width:500px}.comparison-table td:not(:first-child){white-space:nowrap}@media(max-width:550px){.panel>.row{grid-template-columns:1fr}.legend{gap:8px}}
</style></head>
<body><main>
<div class="eyebrow">AQUATIC CHEMISTRY · MODEL X / 0.2</div>
<h1>Model X · Temperature and Activity Corrections</h1>
<p class="muted">Compare the baseline and corrected models to explore the effects of temperature and activity. <a href="m0-en.html">M0 baseline</a> · <a href="model-y.html">Model Y</a></p>
<div class="tags"><span class="tag">Temperature range: 0–35°C</span><span class="tag">Total pressure: 1 atm</span><span class="tag">Davies or ideal solution</span><span class="tag">Prototype · Not yet empirically validated</span></div>
<div class="layout">
<section class="panel"><h2>Model inputs</h2>
<form id="form" novalidate>
<div class="row"><div><label for="temperature">Temperature (°C)</label><input id="temperature" type="number" min="0" max="35" step="any" value="15"></div><div><label for="ionic">Ionic strength I (mmol/L)</label><input id="ionic" type="number" min="0" max="100" step="any" value="5"></div></div>
<label for="activity">Activity model</label><select id="activity"><option value="davies">Davies correction</option><option value="ideal">Ideal solution: γ = 1</option></select>
<small class="hint">I is an externally supplied estimate for the whole water sample, not a value derived from DIC alone. The defaults of 15°C and 5 mmol/L are illustrative, not lake-specific recommendations.</small>
<label for="mode">Input configuration</label><select id="mode">
<option value="gas-ta">Air CO₂ scan · Fixed TA</option>
<option value="dic-ta">DIC + TA · Predict pH</option>
<option value="dic-gas">DIC + Air CO₂ · Infer TA</option>
</select><div class="note" id="modeHelp"></div>
<div id="taGroup"><label for="ta">Total alkalinity TA (μeq/L)</label><input id="ta" type="number" step="any" value="2000"><small class="hint">Includes carbonate, phosphate, and water contributions to alkalinity.</small></div>
<div id="dicGroup"><label for="dic">DIC (μmol C/L)</label><input id="dic" type="number" min="0" step="any" value="1900"></div>
<label for="phosphate">Total dissolved orthophosphate P<sub>T</sub> (μmol P/L)</label><input id="phosphate" type="number" min="0" step="any" value="2">
<small class="hint">Sum of H₃PO₄, H₂PO₄⁻, HPO₄²⁻, and PO₄³⁻. This is not total phosphorus, which also includes particulate and organic forms.</small>
<div id="gasGroup">
<div class="row"><div><label for="gasMin">Minimum air pCO₂ (μatm)</label><input id="gasMin" type="number" min="0" step="any" value="280"></div><div><label for="gasMax">Maximum air pCO₂ (μatm)</label><input id="gasMax" type="number" min="0" step="any" value="1200"></div></div>
<label for="gasPoint">Selected air pCO₂ (μatm)</label><input id="gasPoint" type="number" min="0" step="any" value="420"><small class="hint">Enter partial pressure directly. The default of 420 μatm is illustrative, not a current atmospheric measurement.</small>
</div>
<div class="actions"><button type="submit">Calculate pH</button><button class="secondary" type="button" id="resetDemo">Reset example</button></div>
</form><p id="status" aria-live="polite"></p>
<p class="hint">Example inputs are illustrative and are not measurements from Lake Erie or Lake Superior.</p>
</section>
<div class="stack">
<div id="error" role="alert" hidden></div>
<section class="panel" id="results"><h2>Equilibrium results</h2>
<div class="stats"><div class="stat"><div class="label">Predicted pH</div><div class="value" id="phResult">—</div></div><div class="stat"><div class="label" id="secondaryLabel">Equilibrium DIC · μmol/L</div><div class="value" id="secondaryResult">—</div></div><div class="stat"><div class="label" id="thirdLabel">Gas-phase pCO₂ · μatm</div><div class="value" id="thirdResult">—</div></div></div>
<div class="note" id="interpretation"></div>
<div class="note" id="warnings" hidden></div>
<h2 style="margin-top:20px">Compare model configurations</h2>
<div class="table-scroll"><table class="comparison-table"><thead><tr><th>Configuration</th><th>Temperature</th><th>pH</th><th>ΔpH vs. M0</th></tr></thead><tbody id="comparison"></tbody></table></div>
<p class="hint" id="gammaInfo"></p>
<div id="plotArea"><svg id="chart" viewBox="0 0 720 330" role="img" aria-label="Predicted pH versus atmospheric carbon dioxide partial pressure"></svg><div class="legend"><span><i class="dot"></i>Model X (current)</span><span><i class="dot orange"></i>M0: 25°C, γ = 1</span></div><p id="chartText"></p></div>
<div class="actions"><button type="button" class="secondary" id="csv">Export results (CSV)</button><button type="button" class="secondary" id="svg">Download plot (SVG)</button></div>
</section>
<section class="panel"><h2>Speciation and alkalinity contributions</h2><div class="row"><div><table><thead><tr><th>Dissolved species</th><th>μmol/L</th></tr></thead><tbody id="species"></tbody></table></div><div><table><thead><tr><th>Alkalinity component</th><th>μeq/L</th></tr></thead><tbody id="alkalinity"></tbody></table><p class="hint" id="residual"></p></div></div></section>
</div></div>
<details class="panel"><summary>Equations, constants, and limitations</summary>
<p>This version calculates acid–base equilibrium in a homogeneous water sample; it does not simulate lake dynamics over time. The fixed-DIC mode does not impose atmospheric equilibrium. The air-CO₂ modes assume equilibrium with an infinite gas reservoir and do not calculate gas-exchange rates or equilibration times.</p>
<div class="formula">C<sub>T</sub> = [CO₂*] + [HCO₃⁻] + [CO₃²⁻]<br>P<sub>T</sub> = [H₃PO₄] + [H₂PO₄⁻] + [HPO₄²⁻] + [PO₄³⁻]<br>TA = [HCO₃⁻] + 2[CO₃²⁻] + [HPO₄²⁻] + 2[PO₄³⁻] − [H₃PO₄] + [OH⁻] − [H⁺]<br>[CO₂*] = K<sub>H</sub> · pCO₂ (for gas–water equilibrium or calculation of equivalent pCO₂)<br>pH = −log₁₀(γ<sub>H</sub>[H⁺]/c°); pH<sub>free</sub> = −log₁₀([H⁺]/c°), c° = 1 mol/L</div>
<p>Reference values at 25°C: carbonate pK₁ = 6.352 and pK₂ = 10.329; phosphate pK₁ = 2.168, pK₂ = 7.207, and pK₃ = 12.346; pK<sub>w</sub> = 14; K<sub>H</sub> = 10<sup>−1.468</sup> ≈ 0.03404 mol L⁻¹ atm⁻¹.</p>
<p>Reference constants were derived from the <a href="https://raw.githubusercontent.com/usgs-coupled/phreeqc3/master/database/phreeqc.dat" target="_blank" rel="noreferrer">USGS PHREEQC database</a> log K values at 25°C and frozen for this version. Dilute-solution density is approximated as 1 kg/L, and gas fugacity as partial pressure. Temperature dependence uses a constant-enthalpy van’t Hoff approximation: ln[K(T)/K(298.15)] = −ΔH/R·(1/T−1/298.15). This does not reproduce the full PHREEQC temperature expressions. The allowed input range of 0–35°C has not been experimentally validated for this implementation. For carbonate-system parameter definitions, see the <a href="https://www.ncei.noaa.gov/access/ocean-carbon-acidification-data-system/oceans/co2rprt.html" target="_blank" rel="noreferrer">NOAA CO2SYS documentation</a>.</p>
<p>Activity coefficients use the Davies equation with A(T)=0.5092+0.00085(T−25), where T is in °C, following the approximation in Young et al. (2022), Supporting Information, Appendix A. Neutral species have γ=1. Salting-out and pressure corrections are omitted, as are calcium/magnesium complexes, mineral precipitation, organic acids, silicate, and ammonia. TA is a chemical constraint that implicitly requires appropriate spectator ions; the program does not reconstruct the complete ion inventory. Ionic strength is supplied externally rather than iteratively determined from all species. A warning appears if it is below the estimated minimum consistent with the modeled ions and charge balance. Outputs at high concentrations or extreme pH remain numerical solutions under these assumptions.</p>
<p><strong>Total phosphate is not an acid dose: </strong>Changing P<sub>T</sub> at fixed TA does not represent adding pure H₃PO₄ to the same sample. Under the alkalinity convention used here, adding ΔP of pure phosphoric acid also reduces TA by ΔP (mol P corresponding to eq); dilution must be considered separately. The plot compares Model X and M0 using the same selected TA/DIC/gas constraints and total phosphate. It is not a comparison of empirical accuracy.</p>
<p>In DIC + pCO₂ mode, the two carbon constraints already determine pH; phosphate changes the inferred TA. This does not imply that phosphate has no acid–base effects in real waters. Incompatible input combinations produce an explicit error.</p>
</details><footer>EECE 5050 · Model X carbonate–phosphate prototype. Runs locally without an internet connection. Displayed decimal places reflect numerical precision, not empirical accuracy.</footer>
</main>
<script>
/* Model X 0.2.0: carbonate + phosphate, 0-35 C, fixed external ionic strength.
 * mol/L, eq/L, microatm. Density=1 kg/L approximation. Total pressure=1 atm.
 * Temperature: constant-enthalpy van't Hoff, NOT the full PHREEQC analytic fit.
 * Enthalpies derived by reaction subtraction from USGS phreeqc.dat (2026-11-30).
 * Davies A(T) approximation follows Young 2022 Supporting Information Appendix A.
 * Neutral species gamma=1; no salting-out, complexes, minerals or kinetics.
 * pH = -log10(aH), pHFree = -log10([H+]/1 mol/L). Never mix these for validation.
 */
(function(root){
 'use strict';
 const REFERENCE=Object.freeze({KC1:10**-6.352,KC2:10**-10.329,KP1:10**-2.168,KP2:10**-7.207,KP3:10**-12.346,KW:1e-14,KH:10**-1.468});
 // J/mol for dissociations and CO2 gas dissolution respectively.
 const DH=Object.freeze({KC1:(5.738-3.561)*4184,KC2:3.561*4184,KP1:10100-4.52*4184,KP2:(4.52-3.53)*4184,KP3:3.53*4184,KW:56400,KH:-4.776*4184});
 function range(x,name,min,max){if(typeof x!=='number'||!Number.isFinite(x)||x<min||x>max)throw new Error(`${name} must be a finite number between ${min} and ${max}.`);return x;}
 function conditions(input={}){
  const temperatureC=range(input.temperatureC??25,'Temperature (°C)',0,35),ionicStrength=range(input.ionicStrength??0,'Ionic strength (mol/L)',0,.1);
  const activityModel=input.activityModel??'davies';if(!['ideal','davies'].includes(activityModel))throw new Error('Activity model must be ideal or davies.');
  const T=temperatureC+273.15,thermo={};
  for(const [key,value] of Object.entries(REFERENCE))thermo[key]=value*Math.exp(-DH[key]/8.31446261815324*(1/T-1/298.15));
  const A=.5092+(temperatureC-25)*.00085;
  const logg=activityModel==='ideal'?0:-A*(Math.sqrt(ionicStrength)/(1+Math.sqrt(ionicStrength))-.3*ionicStrength);
  const g1=10**logg,g2=10**(4*logg),g3=10**(9*logg);
  const gamma={CO2:1,H: g1,OH:g1,HCO3:g1,CO3:g2,H3PO4:1,H2PO4:g1,HPO4:g2,PO4:g3};
  // Convert thermodynamic constants to concentration constants once, not twice.
  const apparent={KC1:thermo.KC1/(g1*g1),KC2:thermo.KC2/g2,KP1:thermo.KP1/(g1*g1),KP2:thermo.KP2/g2,KP3:thermo.KP3*g2/(g1*g3),KW:thermo.KW/(g1*g1),KH:thermo.KH};
  return {temperatureC,pressureAtm:1,ionicStrength,activityModel,thermo,apparent,gamma};
 }
 function rootPH(f){let lo=-2,hi=16,fl=f(lo),fh=f(hi);if(!Number.isFinite(fl)||!Number.isFinite(fh)||fl*fh>0)throw new Error('No finite solution was found between pH −2 and 16. Check the inputs.');if(fl===0)return lo;if(fh===0)return hi;for(let i=0;i<100;i++){const mid=(lo+hi)/2,fm=f(mid);if(fm===0||hi-lo<1e-11)return mid;if((fm>0)===(fl>0)){lo=mid;fl=fm;}else hi=mid;}return(lo+hi)/2;}
 function solve(input){
  const cfg=conditions(input),k=cfg.apparent,g=cfg.gamma;
  const {mode,TA,DIC,pCO2,totalP=0}=input;
  range(totalP,'Total orthophosphate (mol/L)',0,.1);
  if(!['dic-ta','gas-ta','dic-gas'].includes(mode))throw new Error('Unknown input configuration.');
  if(mode!=='dic-gas')range(TA,'Total alkalinity (eq/L)',-.1,.1);
  if(mode!=='gas-ta')range(DIC,'DIC (mol/L)',mode==='dic-gas'?Number.MIN_VALUE:0,.1);
  if(mode!=='dic-ta')range(pCO2,'CO₂ partial pressure (μatm)',Number.MIN_VALUE,1e6);
  if(mode==='dic-gas'&&DIC<=k.KH*pCO2*1e-6)throw new Error('DIC is at or below the dissolved CO₂ required by gas–water equilibrium; no finite pH solution exists.');
  function state(pH){
   const H=10**-pH/g.H,OH=k.KW/H;
   let CO2,HCO3,CO3;
   if(mode==='dic-ta'){const d=H*H+k.KC1*H+k.KC1*k.KC2;CO2=DIC*H*H/d;HCO3=DIC*k.KC1*H/d;CO3=DIC*k.KC1*k.KC2/d;}
   else{CO2=k.KH*pCO2*1e-6;HCO3=CO2*k.KC1/H;CO3=HCO3*k.KC2/H;}
   const terms=[H**3,k.KP1*H*H,k.KP1*k.KP2*H,k.KP1*k.KP2*k.KP3],d=terms.reduce((a,b)=>a+b,0);
   const [H3PO4,H2PO4,HPO4,PO4]=terms.map(t=>totalP*t/d);
   const carbonAlkalinity=HCO3+2*CO3,phosphateAlkalinity=HPO4+2*PO4-H3PO4,waterAlkalinity=OH-H;
   return {pH,pHFree:-Math.log10(H),DIC:CO2+HCO3+CO3,totalP,TA:carbonAlkalinity+phosphateAlkalinity+waterAlkalinity,pCO2:CO2/k.KH*1e6,carbonAlkalinity,phosphateAlkalinity,waterAlkalinity,species:{CO2,HCO3,CO3,H3PO4,H2PO4,HPO4,PO4,H,OH}};
  }
  const pH=rootPH(p=>{const r=state(p);return mode==='dic-gas'?r.DIC-DIC:r.TA-TA;});
  const out=state(pH),s=out.species;
  // Minimum compatible I from modeled ions and monovalent charge-balancing ions.
  const negative=s.HCO3+2*s.CO3+s.H2PO4+2*s.HPO4+3*s.PO4+s.OH;
  const ionicStrengthLowerBound=.5*(s.H+s.OH+s.HCO3+4*s.CO3+s.H2PO4+4*s.HPO4+9*s.PO4+Math.abs(s.H-negative));
  const warnings=[];
  if(cfg.activityModel==='davies'&&cfg.ionicStrength+1e-9<ionicStrengthLowerBound)warnings.push('The specified ionic strength is below the minimum required by the modeled ions and charge balance. Treat this as an artificial sensitivity case, not a self-consistent water sample.');
  if(cfg.ionicStrength>.02)warnings.push('Ionic strength exceeds 0.02 mol/L. The dilute-solution approximation and omission of salting-out require further evaluation.');
  if(pH<4||pH>10)warnings.push('The result is outside the typical lake-water pH range. Other potentially important species are not included.');
  return {...out,...cfg,mode,version:'Model-X-0.2.0',ionicStrengthLowerBound,warnings,alkalinityResidual:mode==='dic-gas'?null:out.TA-TA,carbonResidual:mode==='gas-ta'?null:out.DIC-DIC};
 }
 function scan(input,min,max,count=101){
  if(!['gas-ta','dic-gas'].includes(input.mode))throw new Error('This input configuration does not support a gas-phase scan.');
  range(min,'Minimum pCO₂',Number.MIN_VALUE,1e6);range(max,'Maximum pCO₂',Number.MIN_VALUE,1e6);range(count,'Number of points',2,501);
  if(max<=min||!Number.isInteger(count))throw new Error('The upper limit must exceed the lower limit, and the number of points must be an integer.');
  conditions(input);
  return Array.from({length:count},(_,i)=>{const pCO2=min+(max-min)*i/(count-1);try{return solve({...input,pCO2});}catch(e){return {pCO2,error:e.message};}});
 }
 function compare(input){return [
  ['M0 baseline', {...input,temperatureC:25,ionicStrength:0,activityModel:'ideal'}],
  ['Temperature only', {...input,ionicStrength:0,activityModel:'ideal'}],
  ['Activity only', {...input,temperatureC:25}],
  ['Model X (current)', input],
 ].map(([label,setting])=>{try{return {label,...solve(setting)};}catch(e){return {label,...conditions(setting),error:e.message};}});}
 const api=Object.freeze({REFERENCE,DH,conditions,solve,scan,compare});
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.ModelX=api;
})(typeof globalThis!=='undefined'?globalThis:this);

</script>
<script>
'use strict';
const $ = id => document.getElementById(id);
let last = null;
const descriptions = {
 'gas-ta': 'Enter TA and total orthophosphate to scan air CO₂. Gas–water equilibrium is assumed; DIC is an output that varies with CO₂.',
 'dic-ta': 'Enter DIC, TA, and total orthophosphate to predict pH. Atmospheric equilibrium is not imposed; equivalent water pCO₂ is an output.',
 'dic-gas': 'Specify fixed DIC and air CO₂ equilibrium to calculate pH and the required TA. This is not CO₂ addition to a sample at fixed alkalinity.',
};
function setMode(){const m=$('mode').value;$('modeHelp').textContent=descriptions[m];$('taGroup').hidden=m==='dic-gas';$('ta').disabled=m==='dic-gas';$('dicGroup').hidden=m==='gas-ta';$('dic').disabled=m==='gas-ta';$('gasGroup').hidden=m==='dic-ta';['gasMin','gasMax','gasPoint'].forEach(id=>$(id).disabled=m==='dic-ta');}
function numeric(id){if($(id).value.trim()==='')throw new Error('Complete all enabled input fields.');const x=Number($(id).value);if(!Number.isFinite(x))throw new Error('Enter a finite numerical value.');return x;}
function read(){const mode=$('mode').value;const input={mode,totalP:numeric('phosphate')*1e-6,temperatureC:numeric('temperature'),ionicStrength:$('activity').value==='ideal'?0:numeric('ionic')*1e-3,activityModel:$('activity').value};if(mode!=='dic-gas')input.TA=numeric('ta')*1e-6;if(mode!=='gas-ta')input.DIC=numeric('dic')*1e-6;if(mode!=='dic-ta')input.pCO2=numeric('gasPoint');return input;}
function fmt(x){return Math.abs(x)<0.001&&x!==0?x.toExponential(3):x.toFixed(3);}
function draw(rows,control,point,min,max){
 const valid=[...rows,...control].filter(r=>!r.error);if(!valid.length)throw new Error('No valid solutions are available to plot within this range.');
 const minY=Math.min(...valid.map(r=>r.pH)),maxY=Math.max(...valid.map(r=>r.pH));const pad=Math.max(.08,(maxY-minY)*.18);const low=minY-pad,high=maxY+pad;
 const x=p=>68+(p-min)/(max-min)*620,y=p=>270-(p-low)/(high-low)*240;
 let s='<rect width="720" height="330" fill="white"/>';
 for(let i=0;i<=4;i++){const yy=low+(high-low)*i/4;const xx=min+(max-min)*i/4;s+=`<line x1="68" y1="${y(yy)}" x2="688" y2="${y(yy)}" stroke="#e6ece5"/><text x="56" y="${y(yy)+4}" text-anchor="end" font-size="12" fill="#62756e">${yy.toFixed(2)}</text><text x="${x(xx)}" y="292" text-anchor="middle" font-size="12" fill="#62756e">${xx.toFixed(0)}</text>`;}
 function path(data,color,dashed){let d='',pen=false;for(const r of data){if(r.error){pen=false;continue;}d+=`${pen?'L':'M'}${x(r.pCO2).toFixed(3)},${y(r.pH).toFixed(3)} `;pen=true;}return `<path d="${d}" fill="none" stroke="${color}" stroke-width="2.5" ${dashed?'stroke-dasharray="7 5"':''}/>`;}
 s+=path(rows,'#146c53',false)+path(control,'#a86b25',true);
 s+=`<line x1="${x(point.pCO2)}" y1="30" x2="${x(point.pCO2)}" y2="270" stroke="#aebdb2" stroke-dasharray="3 4"/><circle cx="${x(point.pCO2)}" cy="${y(point.pH)}" r="5" fill="#146c53"/><text x="68" y="17" font-size="13" fill="#18362f">Predicted pH</text><text x="378" y="321" font-size="13" text-anchor="middle" fill="#18362f">Atmospheric pCO₂ (μatm)</text>`;
 $('chart').innerHTML=s;
 const missing=rows.filter(r=>r.error).length;
 $('chartText').textContent=`${rows.length} conditions evaluated. ${missing?`${missing} unsolved points are left blank. `:'All points converged. '}Selected pCO₂: ${point.pCO2.toFixed(1)} μatm.`;
}
function calculate(event){if(event)event.preventDefault();last=null;$('error').hidden=true;$('csv').disabled=true;$('svg').disabled=true;
 try{
  const input=read(),result=ModelX.solve(input);let rows=[result],control=[];
  if(input.mode!=='dic-ta'){
   const min=numeric('gasMin'),max=numeric('gasMax');if(input.pCO2<min||input.pCO2>max)throw new Error('The selected CO₂ partial pressure must lie within the scan range.');
   rows=ModelX.scan(input,min,max);control=ModelX.scan({...input,temperatureC:25,ionicStrength:0,activityModel:'ideal'},min,max);draw(rows,control,result,min,max);
  }
  $('results').hidden=false;$('plotArea').hidden=input.mode==='dic-ta';$('phResult').textContent=result.pH.toFixed(4);
  $('secondaryLabel').textContent=input.mode==='dic-gas'?'Required TA · μeq/L':'DIC · μmol/L';$('secondaryResult').textContent=fmt((input.mode==='dic-gas'?result.TA:result.DIC)*1e6);
  $('thirdLabel').textContent=input.mode==='dic-ta'?'Equivalent water pCO₂ · μatm':'Gas-phase pCO₂ · μatm';$('thirdResult').textContent=fmt(result.pCO2);
  const without=ModelX.solve({...input,totalP:0});
  const comparisons=ModelX.compare(input),base=comparisons[0];
  $('comparison').innerHTML=comparisons.map(r=>`<tr><td>${r.label}</td><td>${r.temperatureC}°C</td><td>${r.error?'No solution':r.pH.toFixed(4)}</td><td>${r.error||base.error?'—':(r.pH-base.pH).toFixed(4)}</td></tr>`).join('');
  $('gammaInfo').textContent=`γ(H⁺)=${result.gamma.H.toFixed(5)}, γ(CO₃²⁻)=${result.gamma.CO3.toFixed(5)}, γ(PO₄³⁻)=${result.gamma.PO4.toFixed(5)}. Concentration-scale pHfree=${result.pHFree.toFixed(4)}. Match pH scales before comparison with measurements.`;
  $('warnings').textContent=result.warnings.join(' ');$('warnings').hidden=result.warnings.length===0;
  $('interpretation').textContent=input.mode==='dic-gas'?'DIC and CO₂ already determine pH. Changing total phosphate changes the required alkalinity. The two curves compare Model X with M0.':`Under the same input constraints, pH at Pₜ = 0 is ${without.pH.toFixed(4)}; the current difference is ${(result.pH-without.pH).toFixed(4)}. This is a composition comparison at fixed TA, not an experiment adding pure phosphoric acid.`;
  const names={CO2:'CO₂*',HCO3:'HCO₃⁻',CO3:'CO₃²⁻',H3PO4:'H₃PO₄',H2PO4:'H₂PO₄⁻',HPO4:'HPO₄²⁻',PO4:'PO₄³⁻',H:'H⁺',OH:'OH⁻'};
  $('species').innerHTML=Object.entries(result.species).map(([k,v])=>`<tr><td>${names[k]}</td><td>${fmt(v*1e6)}</td></tr>`).join('');
  $('alkalinity').innerHTML=[['Carbonate',result.carbonAlkalinity],['Phosphate',result.phosphateAlkalinity],['Water: OH⁻ − H⁺',result.waterAlkalinity],['Total alkalinity',result.TA]].map(([k,v])=>`<tr><td>${k}</td><td>${fmt(v*1e6)}</td></tr>`).join('');
  $('residual').textContent=result.alkalinityResidual===null?'This mode infers TA; there is no prescribed-TA residual to check.':`Alkalinity residual: ${(result.alkalinityResidual*1e6).toExponential(2)} μeq/L (a numerical check only).`;
  last={input,result,rows,control,comparisons};$('csv').disabled=false;$('svg').disabled=input.mode==='dic-ta';$('status').textContent='Updated. This example has not been validated against lake measurements.';
 }catch(e){$('error').textContent=e.message;$('error').hidden=false;$('results').hidden=true;$('species').innerHTML='';$('alkalinity').innerHTML='';$('residual').textContent='';$('status').textContent='No valid result. Check the inputs.';}
}
function download(text,type,name){const u=URL.createObjectURL(new Blob([text],{type}));const a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);}
function exportCSV(){if(!last)return;
 const headers=['record','mode','model','temperature_C','activity_model','ionic_strength_mol_L','pH_activity','pH_free','pCO2_uatm','DIC_umol_L','TA_ueq_L','phosphate_umol_L','input_TA_ueq_L','input_DIC_umol_L','input_pCO2_uatm','gamma_H','gamma_CO3','gamma_PO4','warnings','error'];
 const row=(r,label)=>[label,last.input.mode,r.version??'Model-X-0.2.0',r.temperatureC??'',r.activityModel??'',r.ionicStrength??'',r.pH??'',r.pHFree??'',r.pCO2??'',r.DIC===undefined?'':r.DIC*1e6,r.TA===undefined?'':r.TA*1e6,last.input.totalP*1e6,last.input.TA===undefined?'':last.input.TA*1e6,last.input.DIC===undefined?'':last.input.DIC*1e6,last.input.pCO2??'',r.gamma?.H??'',r.gamma?.CO3??'',r.gamma?.PO4??'',(r.warnings??[]).join(' '),r.error??''];
 const all=[headers,...last.comparisons.map(r=>row(r,r.label)),...last.rows.map(r=>row(r,'Model X scan')),...last.control.map(r=>row(r,'M0 scan'))];
 const quote=v=>'"'+String(v).replaceAll('"','""')+'"';download('\ufeff'+all.map(r=>r.map(quote).join(',')).join('\r\n'),'text/csv;charset=utf-8','Model_X_results.csv');}
$('form').addEventListener('submit',calculate);$('mode').addEventListener('change',()=>{setMode();calculate();});$('activity').addEventListener('change',()=>{$('ionic').disabled=$('activity').value==='ideal';calculate();});
$('form').addEventListener('input',e=>{if(!['INPUT','SELECT'].includes(e.target.tagName))return;last=null;$('csv').disabled=true;$('svg').disabled=true;$('results').hidden=true;$('species').innerHTML='';$('alkalinity').innerHTML='';$('residual').textContent='';$('status').textContent='Inputs changed. Select “Calculate pH” to update the results.';});
$('resetDemo').addEventListener('click',()=>{$('form').reset();$('ionic').disabled=false;setMode();calculate();});$('csv').addEventListener('click',exportCSV);
$('svg').addEventListener('click',()=>{if(last&&last.input.mode!=='dic-ta'){const el=$('chart').cloneNode(true);el.setAttribute('xmlns','http://www.w3.org/2000/svg');const desc=document.createElementNS('http://www.w3.org/2000/svg','desc');desc.textContent=`Model X, pressure 1 atm. Green: Model X; dashed brown: M0 at 25 C, gamma=1. Inputs: ${JSON.stringify(last.input)}. Gas-water equilibrium assumed. Not field validated.`;el.prepend(desc);download(new XMLSerializer().serializeToString(el),'image/svg+xml','Model_X_pH_CO2.svg');}});
setMode();calculate();
</script></body></html>
```

