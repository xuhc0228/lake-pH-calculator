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
