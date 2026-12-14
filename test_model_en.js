'use strict';
const assert = require('node:assert/strict');
const M = require('./model_en.js');
const k = M.CONSTANTS;
let checks = 0;
function close(a,b,tol=1e-10){assert.ok(Math.abs(a-b)<=tol,`${a} differs from ${b}`);checks++;}
function checkState(r){
 const s=r.species;
 close(s.CO2+s.HCO3+s.CO3,r.DIC,1e-13);
 close(s.H3PO4+s.H2PO4+s.HPO4+s.PO4,r.totalP,1e-13);
 close(s.H*s.OH/k.KW,1,1e-10);
 if(s.CO2>0){close(s.H*s.HCO3/s.CO2/k.KC1,1,1e-9);close(s.H*s.CO3/s.HCO3/k.KC2,1,1e-9);}
 if(r.totalP>0){close(s.H*s.H2PO4/s.H3PO4/k.KP1,1,1e-9);close(s.H*s.HPO4/s.H2PO4/k.KP2,1,1e-9);close(s.H*s.PO4/s.HPO4/k.KP3,1,1e-9);}
 if(r.alkalinityResidual!==null)close(r.alkalinityResidual,0,1e-10);
 if(r.carbonResidual!==null)close(r.carbonResidual,0,1e-10);
}
// Independent limiting case: pure water, closed to CO2.
close(M.solve({mode:'dic-ta',DIC:0,TA:0,totalP:0}).pH,7,1e-9);
// Independent monoprotic-acid approximation; small water/second-dissociation effects remain.
const c=1e-3,h=(-k.KC1+Math.sqrt(k.KC1**2+4*k.KC1*c))/2;
close(M.solve({mode:'dic-ta',DIC:c,TA:0,totalP:0}).pH,-Math.log10(h),2e-5);
// Pure phosphoric acid: TA=-PT in the selected phosphate alkalinity convention.
const acid=M.solve({mode:'dic-ta',DIC:0,TA:-.001,totalP:.001});
close(acid.species.H,acid.species.H2PO4+2*acid.species.HPO4+3*acid.species.PO4+acid.species.OH,1e-10);
// Monobasic sodium phosphate near the amphiprotic limit.
close(M.solve({mode:'dic-ta',DIC:0,TA:0,totalP:.05}).pH,(2.168+7.207)/2,.04);
// Cross-mode round trips: all three independent parameter pairs must agree.
for(const TA of [-2e-4,0,8e-4,.002,.004])for(const totalP of [0,2e-6,1e-4])for(const pCO2 of [180,420,1200,5000]){
 const gas=M.solve({mode:'gas-ta',TA,totalP,pCO2});checkState(gas);
 const closed=M.solve({mode:'dic-ta',TA,DIC:gas.DIC,totalP});checkState(closed);close(closed.pH,gas.pH,1e-8);
 const dual=M.solve({mode:'dic-gas',DIC:gas.DIC,totalP,pCO2});checkState(dual);close(dual.pH,gas.pH,1e-8);close(dual.TA,TA,1e-10);
}
const input={mode:'gas-ta',TA:.002,totalP:2e-6,pCO2:420};
const curve=M.scan(input,280,1200);
assert.ok(curve.every((r,i)=>!r.error&&(i===0||r.pH<curve[i-1].pH)));checks++;
// Fixed DIC and gas pCO2 determine pH independent of PT, but TA must change.
const base=M.solve({mode:'dic-gas',DIC:.002,totalP:0,pCO2:420});
const enriched=M.solve({mode:'dic-gas',DIC:.002,totalP:1e-4,pCO2:420});
close(base.pH,enriched.pH,1e-10);assert.ok(enriched.TA>base.TA);checks++;
assert.ok(M.solve({...input,totalP:1e-4}).pH<M.solve({...input,totalP:0}).pH);checks++;
for(const bad of [{...input,TA:NaN},{...input,totalP:-1},{...input,pCO2:0},{mode:'dic-ta',TA:.002,DIC:-1},{mode:'dic-gas',DIC:1e-6,pCO2:420}]){assert.throws(()=>M.solve(bad));checks++;}
assert.throws(()=>M.scan(input,500,400));checks++;
const partial=M.scan({mode:'dic-gas',DIC:15e-6,totalP:2e-6},280,1200);
assert.ok(partial.some(r=>r.error)&&partial.some(r=>!r.error));checks++;
console.log(`PASS: ${checks} assertions. Algebra, mass balance, independent limits, cross-mode consistency and invalid inputs checked.`);
console.log(`Demo: TA=2000 microeq/L; PT=2 micromol/L; pCO2=420 microatm -> pH=${M.solve(input).pH.toFixed(6)}.`);
console.log('Numerical tests do not constitute laboratory or field validation.');
