/* Model Y 0.1.0: Model X + major-ion chemistry. Carbonate + phosphate + Ca/Mg ion pairs + silicate
 * + ammonia + organic alkalinity, 0-35 C, total pressure 1 atm, density 1 kg/L approximation.
 * Units: mol/L, eq/L, microatm; DOC in mg C/L.
 *
 * Added relative to Model X 0.2.0 (each can be switched off with input.mechanisms):
 *   ionPairs : CaCO3(aq), MgCO3(aq), CaHCO3+, MgHCO3+, CaSO4(aq), MgSO4(aq); free Ca, Mg, SO4 solved iteratively.
 *   silicate : H4SiO4 = H3SiO4- + H+ (H3SiO4- counts toward TA).
 *   ammonia  : NH4+ = NH3 + H+ (NH3 counts toward TA).
 *   organic  : Oliver et al. (1983) DOC model, 10.5 ueq per mg C of sites, pKa = 0.96 + 0.90 pH - 0.039 pH^2;
 *              titratable part = charge at sample pH - charge at pH 4.5.
 * Ionic strength: 'manual', 'ions' (0.5 * sum c z^2 of supplied totals, HCO3- approximated by TA),
 *                 or 'conductance' (I = 1.6e-5 * specific conductance in uS/cm at 25 C).
 * Calcite saturation (Omega) is reported but precipitation is NOT simulated.
 *
 * NO parameter is fitted to lake data. Constants for the new reactions are PHREEQC phreeqc.dat values as
 * recalled (log K at 25 C, delta_H in kcal/mol) and MUST be verified against the database before reporting.
 * With all mechanisms off and no extra solutes, Model Y reproduces Model X 0.2.0.
 * pH = -log10(aH), pHFree = -log10([H+]/1 mol/L). Never mix these for validation.
 */
(function(root){
 'use strict';
 const R=8.31446261815324;
 // Model X 0.2.0 constants, unchanged.
 const REFERENCE=Object.freeze({KC1:10**-6.352,KC2:10**-10.329,KP1:10**-2.168,KP2:10**-7.207,KP3:10**-12.346,KW:1e-14,KH:10**-1.468});
 const DH=Object.freeze({KC1:(5.738-3.561)*4184,KC2:3.561*4184,KP1:10100-4.52*4184,KP2:(4.52-3.53)*4184,KP3:3.53*4184,KW:56400,KH:-4.776*4184});
 // New reactions: [log K (formation / as written) at 25 C, delta_H kcal/mol]. UNVERIFIED - check phreeqc.dat.
 const EXTRA=Object.freeze({
  CaCO3:[3.224,3.545], CaHCO3:[1.106,2.69], MgCO3:[2.98,2.713], MgHCO3:[1.07,0.79],
  CaSO4:[2.25,1.325], MgSO4:[2.37,4.55],
  Si:[-9.83,6.12], NH4:[-9.252,12.48], Calcite:[-8.48,-2.297]
 });
 const ORGANIC=Object.freeze({sitesEqPerMgC:10.5e-6,endpointPH:4.5});
 const MECH_DEFAULT=Object.freeze({ionPairs:true,silicate:true,ammonia:true,organic:true});
 const SC_TO_I=1.6e-5;

 function range(x,name,min,max){if(typeof x!=='number'||!Number.isFinite(x)||x<min||x>max)throw new Error(`${name} must be a finite number between ${min} and ${max}.`);return x;}
 const vh=(K25,dHJ,T)=>K25*Math.exp(-dHJ/R*(1/T-1/298.15));

 function ionicStrengthOf(input){
  const mode=input.ionicStrengthMode??'manual';
  if(mode==='manual')return {I:range(input.ionicStrength??0,'Ionic strength (mol/L)',0,.1),source:'manual'};
  if(mode==='conductance'){const sc=range(input.specificConductance,'Specific conductance (uS/cm)',0,5000);return {I:SC_TO_I*sc,source:'conductance (1.6e-5 x SC)'};}
  if(mode==='ions'){
   const g=k=>range(input[k]??0,k+' (mol/L)',0,.1);
   const carb=input.TA??input.DIC??0;
   const I=.5*(4*g('Ca')+4*g('Mg')+g('Na')+g('K')+g('Cl')+4*g('SO4')+g('NO3')+Math.max(carb,0));
   return {I:range(I,'Ionic strength from ions (mol/L)',0,.1),source:'major ions'};
  }
  throw new Error('Ionic strength mode must be manual, ions or conductance.');
 }

 function conditions(input={}){
  const temperatureC=range(input.temperatureC??25,'Temperature (°C)',0,35);
  const activityModel=input.activityModel??'davies';if(!['ideal','davies'].includes(activityModel))throw new Error('Activity model must be ideal or davies.');
  const {I:ionicStrength,source:ionicStrengthSource}=activityModel==='ideal'?{I:0,source:'ideal (gamma = 1)'}:ionicStrengthOf(input);
  const mechanisms={...MECH_DEFAULT,...(input.mechanisms||{})};
  const T=temperatureC+273.15,thermo={},extra={};
  for(const [k,v] of Object.entries(REFERENCE))thermo[k]=vh(v,DH[k],T);
  for(const [k,[lk,dh]] of Object.entries(EXTRA))extra[k]=vh(10**lk,dh*4184,T);
  const A=.5092+(temperatureC-25)*.00085;
  const logg=activityModel==='ideal'?0:-A*(Math.sqrt(ionicStrength)/(1+Math.sqrt(ionicStrength))-.3*ionicStrength);
  const g1=10**logg,g2=10**(4*logg),g3=10**(9*logg);
  const gamma={neutral:1,z1:g1,z2:g2,z3:g3};
  const apparent={KP1:thermo.KP1/(g1*g1),KP2:thermo.KP2/g2,KP3:thermo.KP3*g2/(g1*g3)};
  return {temperatureC,pressureAtm:1,ionicStrength,ionicStrengthSource,activityModel,mechanisms,thermo,extra,apparent,gamma};
 }

 function rootSolve(f,lo,hi,label){let fl=f(lo),fh=f(hi);if(!Number.isFinite(fl)||!Number.isFinite(fh)||fl*fh>0)throw new Error(`No finite solution was found for ${label}. Check the inputs.`);if(fl===0)return lo;if(fh===0)return hi;for(let i=0;i<100;i++){const mid=(lo+hi)/2,fm=f(mid);if(fm===0||hi-lo<1e-13*Math.max(1,Math.abs(mid)))return mid;if((fm>0)===(fl>0)){lo=mid;fl=fm;}else hi=mid;}return(lo+hi)/2;}

 // Full speciation at a given pH and dissolved CO2* concentration.
 function speciate(pH,CO2,w,cfg){
  const {thermo:t,extra:x,apparent:k,gamma:{z1:g1,z2:g2},mechanisms:m}=cfg;
  const aH=10**-pH,H=aH/g1,OH=t.KW/(g1*aH);
  const aHCO3=t.KC1*CO2/aH,aCO3=t.KC2*aHCO3/aH;
  const HCO3=aHCO3/g1,CO3=aCO3/g2;
  let CaCO3=0,MgCO3=0,CaHCO3=0,MgHCO3=0,CaSO4=0,MgSO4=0,Caf=w.Ca,Mgf=w.Mg,SO4f=w.SO4;
  if(m.ionPairs&&(w.Ca>0||w.Mg>0)){
   for(let i=0;i<60;i++){
    const aCa=g2*Caf,aMg=g2*Mgf,aSO4=g2*SO4f;
    const nCa=w.Ca/(1+g2*(x.CaCO3*aCO3+x.CaHCO3*aHCO3/g1+x.CaSO4*aSO4));
    const nMg=w.Mg/(1+g2*(x.MgCO3*aCO3+x.MgHCO3*aHCO3/g1+x.MgSO4*aSO4));
    const nSO4=w.SO4/(1+g2*(x.CaSO4*aCa+x.MgSO4*aMg));
    const done=Math.abs(nCa-Caf)<=1e-15+1e-12*w.Ca&&Math.abs(nMg-Mgf)<=1e-15+1e-12*w.Mg&&Math.abs(nSO4-SO4f)<=1e-15+1e-12*w.SO4;
    Caf=nCa;Mgf=nMg;SO4f=nSO4;if(done)break;
   }
   const aCa=g2*Caf,aMg=g2*Mgf,aSO4=g2*SO4f;
   CaCO3=x.CaCO3*aCa*aCO3;MgCO3=x.MgCO3*aMg*aCO3;CaHCO3=x.CaHCO3*aCa*aHCO3/g1;MgHCO3=x.MgHCO3*aMg*aHCO3/g1;
   CaSO4=x.CaSO4*aCa*aSO4;MgSO4=x.MgSO4*aMg*aSO4;
  }
  const terms=[H**3,k.KP1*H*H,k.KP1*k.KP2*H,k.KP1*k.KP2*k.KP3],d=terms.reduce((a,b)=>a+b,0);
  const [H3PO4,H2PO4,HPO4,PO4]=terms.map(v=>w.P*v/d);
  const H3SiO4=m.silicate?w.Si*x.Si/(x.Si+aH*g1):0, H4SiO4=w.Si-H3SiO4;
  const NH3=m.ammonia?w.NH4*x.NH4/(x.NH4+aH/g1):0, NH4=w.NH4-NH3;
  const oliver=p=>1/(1+10**((.96+.90*p-.039*p*p)-p));
  const organicAlkalinity=m.organic?w.DOC*ORGANIC.sitesEqPerMgC*(oliver(pH)-oliver(ORGANIC.endpointPH)):0;
  const carbonateAlkalinity=HCO3+2*CO3,ionPairAlkalinity=2*(CaCO3+MgCO3)+CaHCO3+MgHCO3;
  const phosphateAlkalinity=HPO4+2*PO4-H3PO4,silicateAlkalinity=H3SiO4,ammoniaAlkalinity=NH3,waterAlkalinity=OH-H;
  const DIC=CO2+HCO3+CO3+CaCO3+MgCO3+CaHCO3+MgHCO3;
  const TA=carbonateAlkalinity+ionPairAlkalinity+phosphateAlkalinity+silicateAlkalinity+ammoniaAlkalinity+organicAlkalinity+waterAlkalinity;
  const omegaCalcite=w.Ca>0?(g2*Caf)*aCO3/x.Calcite:null;
  return {pH,pHFree:-Math.log10(H),DIC,TA,pCO2:CO2/t.KH*1e6,omegaCalcite,
   alkalinity:{carbonate:carbonateAlkalinity,ionPairs:ionPairAlkalinity,phosphate:phosphateAlkalinity,silicate:silicateAlkalinity,ammonia:ammoniaAlkalinity,organic:organicAlkalinity,water:waterAlkalinity},
   species:{CO2,HCO3,CO3,CaCO3,MgCO3,CaHCO3,MgHCO3,CaSO4,MgSO4,Ca:Caf,Mg:Mgf,SO4:SO4f,H3PO4,H2PO4,HPO4,PO4,H4SiO4,H3SiO4,NH4,NH3,H,OH}};
 }

 function solutes(input){
  const g=(k,max=.1)=>range(input[k]??0,k,0,max);
  return {P:g('totalP'),Ca:g('Ca'),Mg:g('Mg'),SO4:g('SO4'),Si:g('Si'),NH4:g('NH4'),DOC:g('DOC',100)};
 }

 // CO2* that reproduces a target DIC at a given pH (DIC increases monotonically with CO2*).
 function co2ForDIC(pH,DIC,w,cfg){
  if(DIC===0)return 0;
  return rootSolve(c=>speciate(pH,c,w,cfg).DIC-DIC,0,DIC,'dissolved CO2');
 }

 function solve(input){
  const cfg=conditions(input),w=solutes(input),t=cfg.thermo;
  const {mode,TA,DIC,pCO2}=input;
  if(!['dic-ta','gas-ta','dic-gas'].includes(mode))throw new Error('Unknown input configuration.');
  if(mode!=='dic-gas')range(TA,'Total alkalinity (eq/L)',-.1,.1);
  if(mode!=='gas-ta')range(DIC,'DIC (mol/L)',mode==='dic-gas'?Number.MIN_VALUE:0,.1);
  if(mode!=='dic-ta')range(pCO2,'CO₂ partial pressure (μatm)',Number.MIN_VALUE,1e6);
  let state;
  if(mode==='dic-ta'){
   const pH=rootSolve(p=>speciate(p,co2ForDIC(p,DIC,w,cfg),w,cfg).TA-TA,-2,16,'pH');
   state=speciate(pH,co2ForDIC(pH,DIC,w,cfg),w,cfg);
  }else{
   const CO2=t.KH*pCO2*1e-6;
   if(mode==='dic-gas'&&DIC<=CO2)throw new Error('DIC is at or below the dissolved CO₂ required by gas–water equilibrium; no finite pH solution exists.');
   const pH=rootSolve(p=>{const s=speciate(p,CO2,w,cfg);return mode==='dic-gas'?s.DIC-DIC:s.TA-TA;},-2,16,'pH');
   state=speciate(pH,CO2,w,cfg);
  }
  const warnings=[];
  if(cfg.ionicStrength>.02)warnings.push('Ionic strength exceeds 0.02 mol/L. The Davies dilute-solution approximation requires further evaluation.');
  if(state.pH<4||state.pH>10)warnings.push('The result is outside the typical lake-water pH range.');
  if(state.omegaCalcite!==null&&state.omegaCalcite>1)warnings.push(`Calcite is supersaturated (Ω = ${state.omegaCalcite.toFixed(1)}). Precipitation is not simulated.`);
  if(cfg.mechanisms.ionPairs&&w.Ca===0&&w.Mg===0)warnings.push('Ion pairs are enabled but Ca and Mg are zero, so no pairing is calculated.');
  return {...state,...cfg,mode,version:'Model-Y-0.1.0',warnings,
   alkalinityResidual:mode==='dic-gas'?null:state.TA-TA,carbonResidual:mode==='gas-ta'?null:state.DIC-DIC};
 }

 // DIC implied by measured pH + TA (the well-conditioned direction for validation).
 function dicFromPHTA(input){
  const cfg=conditions(input),w=solutes(input);
  const pH=range(input.pH,'pH',0,14),TA=range(input.TA,'Total alkalinity (eq/L)',-.1,.1);
  return rootSolve(D=>speciate(pH,co2ForDIC(pH,D,w,cfg),w,cfg).TA-TA,1e-9,.1,'DIC from pH and TA');
 }

 function scan(input,min,max,count=101){
  if(!['gas-ta','dic-gas'].includes(input.mode))throw new Error('This input configuration does not support a gas-phase scan.');
  range(min,'Minimum pCO₂',Number.MIN_VALUE,1e6);range(max,'Maximum pCO₂',Number.MIN_VALUE,1e6);range(count,'Number of points',2,501);
  if(max<=min||!Number.isInteger(count))throw new Error('The upper limit must exceed the lower limit, and the number of points must be an integer.');
  return Array.from({length:count},(_,i)=>{const pCO2=min+(max-min)*i/(count-1);try{return solve({...input,pCO2});}catch(e){return {pCO2,error:e.message};}});
 }

 const STEPS=Object.freeze([
  ['Model X equivalent',{ionPairs:false,silicate:false,ammonia:false,organic:false}],
  ['+ Ca/Mg ion pairs',{ionPairs:true,silicate:false,ammonia:false,organic:false}],
  ['+ silicate & ammonia',{ionPairs:true,silicate:true,ammonia:true,organic:false}],
  ['Model Y (+ organic alkalinity)',{ionPairs:true,silicate:true,ammonia:true,organic:true}],
 ]);
 function compare(input){return STEPS.map(([label,mechanisms])=>{const setting={...input,mechanisms};try{return {label,...solve(setting)};}catch(e){return {label,mechanisms,error:e.message};}});}

 const api=Object.freeze({REFERENCE,DH,EXTRA,ORGANIC,STEPS,SC_TO_I,conditions,speciate,solve,dicFromPHTA,scan,compare});
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.ModelY=api;
})(typeof globalThis!=='undefined'?globalThis:this);
