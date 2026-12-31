// Run with node tests/limits.test.js [index.html]
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const html = fs.readFileSync(process.argv[2] || path.join(__dirname, '../index.html'), 'utf8');
function cut(start, end) {
  const a = html.indexOf(start), b = html.indexOf(end, a);
  assert(a >= 0 && b > a, start);
  return html.slice(a, b);
}
const { HZ, ibodat, kdState } = new Function(
  cut('const HZ = (function(){', "if(typeof module!=='undefined') module.exports=HZ;") +
  "const DAY=HZ.DAY, CS={gusl:20}, KD={prof:{who:'o'},gusl:{}}, prayerInfo=()=>[], fdtS=HZ.fdtS;" +
  cut('function ibodat(seg,ctx){', '\n}') + '\n}\n' +
  cut('function kdState(D,now){', 'const RL=') +
  'return {HZ,ibodat,kdState};'
)();
const d = 86400000, m = 60000, t = Date.UTC(2026, 0, 1, 9);
function run(blood, options = {}) {
  const result = HZ.compute({mode:'h', who:'o', H:5*d, T:25*d, N:30*d, anchor:NaN,
    ongoing:false, trackHabit:true, blood, ...options});
  const tl = HZ.timeline(blood, result.hk, Math.max(...blood.map(iv => iv[1])));
  return {...result, tl};
}
const segments = r => r.tl.map(s => [s.k, s.b - s.a]);

for (const delta of [-2*m, -m, 0, m, 2*m]) {
  const three = 3*d + delta, ten = 10*d + delta, gap = 15*d + delta, forty = 40*d + delta;
  assert.deepEqual(segments(run([[t,t+three]])), [[delta < 0 ? 'i' : 'h', three]]);
  const h = run([[t,t+ten]]);
  assert.deepEqual(segments(h), delta > 0 ? [['h',5*d],['i',ten-5*d]] : [['h',ten]]);
  const n = run([[t,t+forty]], {mode:'n'});
  assert.deepEqual(segments(n), delta > 0 ? [['n',30*d],['i',forty-30*d]] : [['n',forty]]);
  assert.equal(n.steps[0].t.includes('40 кундан ошмади'), delta <= 0);
  const two = run([[t,t+5*d], [t+5*d+gap,t+10*d+gap]]);
  assert.deepEqual(segments(two), [['h',5*d],['p',gap],[delta < 0 ? 'i' : 'h',5*d]]);
  assert.equal(two.steps.some(s => s.t.includes('саҳиҳ поклик')), delta >= 0);
  if (delta === 0) assert(two.steps.some(s => s.t.includes('10 кун олдин')));
  for (const s of [h.hk[0], n.hk[0]]) {
    assert.equal(ibodat(s, {})[0].includes('энг кўп муддатда ('), delta === 0);
  }
}

for (const mode of ['h','n']) for (const who of ['m','o']) for (const ongoing of [false,true]) {
  const options = {mode, who, ongoing};
  const end = t + (mode === 'h' ? 12 : 41)*d;
  const split = [[t,t+5*d], [t+5*d,t+8*d], [t+8*d,end]];
  const whole = run([[t,end]], options);
  assert.deepEqual(run(split, options), whole);
  assert.deepEqual(run(split.slice().reverse(), options), whole);
  assert.equal(split[0][1], t+5*d, 'original row unchanged');
  if (mode === 'h' && who === 'm') assert.deepEqual(segments(whole), [['h',10*d],['i',2*d]]);
}
const separated = run([[t,t+5*d], [t+5*d+m,t+12*d]], {who:'m'});
assert.deepEqual(segments(separated), [['h',5*d],['p',m],['i',7*d-m]]);
const early = run([[t,t+5*d-m]]);
const now = t+5*d-m+1000;
const {odatEnd} = kdState({...early, odat:{H:early.st.H}}, now);
assert.equal(odatEnd, t+5*d);
assert(ibodat(early.hk[0], {odatEnd}).some(s => s.includes('одатидан олдин')));
console.log('OK: exact 72h / 10d / 15d / 40d limits, merged rows, real gaps and elapsed days');
