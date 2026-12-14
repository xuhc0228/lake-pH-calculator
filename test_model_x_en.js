const assert=require('node:assert/strict'),X=require('./model_x_en.js'),M=require('./model_en.js');
let n=0;function close(a,b,t=1e-9){assert.ok(Math.abs(a-b)<t,`${a} != ${b}`);n++;}
// Recovery of the frozen M0, not a re-fit.
for(const TA of [0,.0008,.002])for(const P of [0,2e-6,1e-4])for(const pCO2 of [280,420,1200]){
 const i={mode:'gas-ta',TA,totalP:P,pCO2,temperatureC:25,ionicStrength:0};
 close(X.solve(i).pH,M.solve(i).pH,1e-9);
}
for(const temperatureC of [0,15,25,35])for(const ionicStrength of [0,.002,.01])for(const mode of ['dic-ta','gas-ta','dic-gas']){
 const i={mode,temperatureC,ionicStrength,TA:.002,DIC:.0019,totalP:2e-6,pCO2:420};
 const r=X.solve(i),s=r.species,g=r.gamma,k=r.thermo;
 close(s.CO2+s.HCO3+s.CO3,r.DIC,1e-12);
 close(s.H3PO4+s.H2PO4+s.HPO4+s.PO4,r.totalP,1e-12);
 close(g.H*s.H*g.HCO3*s.HCO3/s.CO2/k.KC1,1);
 close(g.H*s.H*g.CO3*s.CO3/(g.HCO3*s.HCO3)/k.KC2,1);
 close(g.H*s.H*g.H2PO4*s.H2PO4/s.H3PO4/k.KP1,1);
 close(g.H*s.H*g.HPO4*s.HPO4/(g.H2PO4*s.H2PO4)/k.KP2,1);
 close(g.H*s.H*g.PO4*s.PO4/(g.HPO4*s.HPO4)/k.KP3,1);
 close(g.H*s.H*g.OH*s.OH/k.KW,1);
 close(r.pH,r.pHFree-Math.log10(g.H));
 if(r.alkalinityResidual!==null)close(r.alkalinityResidual,0,1e-10);
 if(r.carbonResidual!==null)close(r.carbonResidual,0,1e-10);
 const round=X.solve({...i,mode:'dic-ta',TA:r.TA,DIC:r.DIC});close(round.pH,r.pH,1e-8);
}
// Temperature changes pure-water neutral pH; activity and concentration remain consistent.
for(const temperatureC of [0,15,25,35]){const r=X.solve({mode:'dic-ta',TA:0,DIC:0,totalP:0,temperatureC,ionicStrength:.005});close(r.pH,-Math.log10(r.thermo.KW)/2,1e-8);}
// Independent van't Hoff endpoint evaluation from delta H(KH)=-19.983 kJ/mol.
const cold=X.conditions({temperatureC:15});
close(cold.thermo.KH/X.REFERENCE.KH,Math.exp(4.776*4184/8.31446261815324*(1/288.15-1/298.15)),1e-12);
assert.ok(cold.thermo.KH>X.REFERENCE.KH);n++;
assert.ok(X.conditions({temperatureC:35}).thermo.KW>X.REFERENCE.KW);n++;
const low=X.solve({mode:'gas-ta',TA:.002,totalP:2e-6,pCO2:420,ionicStrength:1e-5});assert.ok(low.warnings.length);n++;
for(const bad of [{temperatureC:-1},{temperatureC:36},{ionicStrength:-.1},{ionicStrength:NaN},{activityModel:'unknown'}]){assert.throws(()=>X.conditions(bad));n++;}
const i={mode:'gas-ta',TA:.002,totalP:2e-6,pCO2:420,temperatureC:15,ionicStrength:.005};
const c=X.compare(i);assert.equal(c.length,4);close(c[0].pH,M.solve(i).pH);
console.log(`PASS: ${n} Model X assertions; thermodynamic mass action, pH scales, M0 recovery, temperature limits, cross-mode consistency.`);
console.log(c.map(r=>`${r.label}: ${r.pH.toFixed(5)}`).join('\n'));
