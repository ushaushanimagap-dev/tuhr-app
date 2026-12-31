// node tests/pregnancy.test.js [index.html]
process.env.TZ = 'Asia/Tashkent';
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const html = fs.readFileSync(process.argv[2] || path.join(__dirname, '../index.html'), 'utf8');
function cut(a, b) {
  const i = html.indexOf(a), j = html.indexOf(b, i);
  assert(i >= 0 && j > i, a);
  return html.slice(i, j);
}
const api = new Function(`
  ${cut('const HZ = (function(){', "if(typeof module!=='undefined') module.exports=HZ;")}
  const DAY=HZ.DAY, fdtS=HZ.fdtS, window={}, kdSave=()=>{}, route=()=>{};
  ${cut('const BKIND=', 'function defKD()')}
  ${cut('const kid=()=>', 'function withPr(')}
  let KD, agree=false;
  const confirm=()=>agree;
  ${cut('function pregInfo(now){', 'const PREGMS=')}
  ${cut('function kdDerive(now){', 'function kdState(D,now){')}
  return {use:(kd,yes=false)=>{ KD=kd; agree=yes; },info:pregInfo,derive:kdDerive,add:kdAddBirth,set:window.TuhrSetPreg};
`)();
const at = d => new Date(Date.UTC(2025, 0, 1+d)).toISOString().slice(0, 10)+'T00:00';
const t = d => Date.parse(at(d));
const log = (a,b) => ({a:at(a),b:at(b),c:'qizil'});
const now = t(300);
const state = (basis,from=at(0)) => ({
  prof:{who:'m'}, log:[log(0,5),log(35,40)], births:[], preg:{on:true,basis,from}
});
const verdicts = () => api.derive(now).hk.map(s=>[s.k,s.a,s.b]);
const lmp = state('lmp');
api.use(lmp);
assert.equal(api.info(now).conc,t(14));
assert.equal(api.info(now).due,t(280));
assert.deepEqual(api.derive(now).pregR,[]);
assert.deepEqual(verdicts(),[['h',t(0),t(5)],['h',t(35),t(40)]]);
assert.ok(api.add(at(280),'tola',now));
assert.equal(lmp.births[0].preg.basis,'lmp');
assert.deepEqual(api.derive(now).pregR,[]);

const kd = state('conc',at(14));
api.use(kd);
assert.equal(api.info(now).lmp,t(0));
assert.equal(api.info(now).due,t(280));
assert.deepEqual(verdicts(),[['h',t(0),t(5)]]);
assert.equal(api.add(at(301),'tola',now),false);
assert.ok(api.add(at(-300),'tola',now));
assert.equal(kd.preg.on,true);
assert.ok(api.add(at(280),'tola',now));
assert.equal(kd.preg.on,false);
kd.log.push(log(280,290));
const saved = JSON.parse(JSON.stringify(kd));
api.use(saved);
assert.deepEqual(api.derive(now).pregR,[[t(14),t(280)]]);
assert.deepEqual(verdicts(),[['h',t(0),t(5)],['n',t(280),t(290)]]);
saved.preg={on:true,from:at(295),basis:'conc'};
assert.ok(api.add(at(298),'saqt_y',now));
assert.deepEqual(api.derive(now).pregR,[[t(14),t(280)],[t(295),t(298)]]);

for(const from of ['', '2025-02-30T00:00', 'bad', at(301)]) {
  const unknown=state('conc',from);
  api.use(unknown);
  assert.equal(api.info(now),null);
  assert.deepEqual(api.derive(now).pregR,[]);
  assert.ok(api.add(at(-100),'tola',now));
  assert.equal(unknown.preg.on,true);
  assert.equal(unknown.births[0].preg,undefined);
}
api.use(kd);
assert.equal(api.set({on:true,from:'2999-01-01T00:00',basis:'conc'}),false);
assert.ok(api.set({on:true,from:'',basis:'lmp'}));
assert.equal(kd.preg.from,'');
assert.equal(api.info(now),null);
for(const [day,kind] of [[39,'n'],[40,'h'],[41,'h']]) {
  const oldBirth=state('lmp');
  oldBirth.preg.on=false;
  oldBirth.log=[log(day,day===39?40:day+5)];
  oldBirth.births=[{id:'old',at:at(0),kind:'tola'}];
  api.use(oldBirth);
  assert.equal(api.derive(now).hk[0].k,kind,'Tug‘ruqdan keyingi kun '+day);
}
console.log('Homiladorlik sanalari va tug‘ruq tarixi tekshirildi.');
