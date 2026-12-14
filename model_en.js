/* M0 carbonate + orthophosphate equilibrium, version 0.1.0.
 * Internal concentrations: mol/L; alkalinity: eq/L; pCO2: micro-atm.
 * 25 C, 1 atm total pressure, gamma=1, dilute density approximation 1 kg/L.
 * No complexes, minerals, kinetics, biological processes or fitted parameters.
 * English edition: identical equations, constants and numerical method to the original M0 engine; only messages differ.
 * Numerical constants frozen from USGS phreeqc.dat, accessed 2026-11-28:
 * https://raw.githubusercontent.com/usgs-coupled/phreeqc3/master/database/phreeqc.dat
 * log protonation constants: carbonate 10.329,16.681; phosphate
 * 12.346,19.553,21.721. This is NOT a full PHREEQC implementation.
 */
(function (root) {
  'use strict';
  const CONSTANTS = Object.freeze({
    temperatureC: 25, pressureAtm: 1,
    KC1: 10 ** -6.352, KC2: 10 ** -10.329,
    KP1: 10 ** -2.168, KP2: 10 ** -7.207, KP3: 10 ** -12.346,
    KW: 1e-14, KH: 10 ** -1.468,
  });
  const { KC1, KC2, KP1, KP2, KP3, KW, KH } = CONSTANTS;
  function number(x, name, min = -Infinity, max = Infinity) {
    if (typeof x !== 'number' || !Number.isFinite(x) || x < min || x > max)
      throw new Error(`${name} must be a finite number between ${min} and ${max}.`);
    return x;
  }
  function phosphate(pH, totalP) {
    const h = 10 ** -pH;
    const terms = [h ** 3, KP1 * h ** 2, KP1 * KP2 * h, KP1 * KP2 * KP3];
    const d = terms.reduce((a, b) => a + b, 0);
    const [H3PO4, H2PO4, HPO4, PO4] = terms.map(t => totalP * t / d);
    return { H3PO4, H2PO4, HPO4, PO4, alkalinity: HPO4 + 2 * PO4 - H3PO4 };
  }
  function carbonFromDIC(pH, dic) {
    const h = 10 ** -pH, d = h * h + KC1 * h + KC1 * KC2;
    return { CO2: dic * h * h / d, HCO3: dic * KC1 * h / d, CO3: dic * KC1 * KC2 / d };
  }
  function carbonFromGas(pH, pCO2) {
    const h = 10 ** -pH, CO2 = KH * pCO2 * 1e-6;
    const HCO3 = KC1 * CO2 / h, CO3 = KC2 * HCO3 / h;
    return { CO2, HCO3, CO3 };
  }
  function state(pH, totalP, carbon) {
    const p = phosphate(pH, totalP), H = 10 ** -pH, OH = KW / H;
    const carbonAlkalinity = carbon.HCO3 + 2 * carbon.CO3;
    return {
      pH, DIC: carbon.CO2 + carbon.HCO3 + carbon.CO3,
      totalP, TA: carbonAlkalinity + p.alkalinity + OH - H,
      pCO2: carbon.CO2 / KH * 1e6,
      carbonAlkalinity, phosphateAlkalinity: p.alkalinity, waterAlkalinity: OH - H,
      species: { ...carbon, H3PO4: p.H3PO4, H2PO4: p.H2PO4, HPO4: p.HPO4, PO4: p.PO4, H, OH },
    };
  }
  // Bisection on pH avoids fragile Newton steps near very weak buffering.
  function rootPH(f) {
    let lo = -2, hi = 16, flo = f(lo), fhi = f(hi);
    if (!Number.isFinite(flo) || !Number.isFinite(fhi) || flo * fhi > 0)
      throw new Error('No finite solution was found between pH −2 and 16. Check the inputs and their units.');
    if (flo === 0) return lo;
    if (fhi === 0) return hi;
    for (let i = 0; i < 100; i++) {
      const mid = (lo + hi) / 2, fm = f(mid);
      if (fm === 0 || hi - lo < 1e-11) return mid;
      if ((fm > 0) === (flo > 0)) { lo = mid; flo = fm; } else { hi = mid; }
    }
    return (lo + hi) / 2;
  }
  function solve(input) {
    const { mode, TA, DIC, totalP = 0, pCO2 } = input;
    number(totalP, 'Total dissolved orthophosphate (mol/L)', 0, 0.1);
    let pH, c, targetTA;
    if (mode === 'dic-ta') {
      number(DIC, 'DIC (mol/L)', 0, 0.1);
      number(TA, 'Total alkalinity (eq/L)', -0.1, 0.1); targetTA = TA;
      pH = rootPH(p => state(p, totalP, carbonFromDIC(p, DIC)).TA - TA);
      c = carbonFromDIC(pH, DIC);
    } else if (mode === 'gas-ta') {
      number(TA, 'Total alkalinity (eq/L)', -0.1, 0.1); targetTA = TA;
      number(pCO2, 'pCO₂ (μatm)', Number.MIN_VALUE, 1e6);
      pH = rootPH(p => state(p, totalP, carbonFromGas(p, pCO2)).TA - TA);
      c = carbonFromGas(pH, pCO2);
    } else if (mode === 'dic-gas') {
      number(DIC, 'DIC (mol/L)', Number.MIN_VALUE, 0.1);
      number(pCO2, 'pCO₂ (μatm)', Number.MIN_VALUE, 1e6);
      if (DIC <= KH * pCO2 * 1e-6)
        throw new Error('No finite pH solution exists: DIC must exceed the dissolved CO₂ required by gas–water equilibrium.');
      pH = rootPH(p => { const c = carbonFromGas(p, pCO2); return c.CO2 + c.HCO3 + c.CO3 - DIC; });
      c = carbonFromGas(pH, pCO2);
    } else throw new Error('Unknown input configuration.');
    const out = state(pH, totalP, c);
    return { ...out, mode, version: 'M0-CP-0.1.0',
      temperatureC: 25, pressureAtm: 1,
      alkalinityResidual: targetTA === undefined ? null : out.TA - targetTA,
      carbonResidual: mode === 'gas-ta' ? null : out.DIC - DIC,
    };
  }
  function scan(input, min, max, count = 101) {
    if (!['gas-ta', 'dic-gas'].includes(input.mode)) throw new Error('This input configuration does not support a gas-phase CO₂ scan.');
    number(min, 'Minimum pCO₂', Number.MIN_VALUE, 1e6);
    number(max, 'Maximum pCO₂', Number.MIN_VALUE, 1e6);
    number(count, 'Number of points', 2, 501);
    if (max <= min || !Number.isInteger(count)) throw new Error('The upper limit must exceed the lower limit, and the number of points must be an integer.');
    return Array.from({ length: count }, (_, i) => {
      const pCO2 = min + (max - min) * i / (count - 1);
      try { return solve({ ...input, pCO2 }); }
      catch (e) { return { pCO2, error: e.message }; }
    });
  }
  const api = Object.freeze({ CONSTANTS, solve, scan });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.CarbonateModel = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
