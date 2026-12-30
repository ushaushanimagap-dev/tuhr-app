// «Tuhr» — илк қон тести (тақвимдаги энг биринчи қон олдидан том поклик ўтган деб олинади).
// Ишлатиш:  node tests/first-blood.test.js [index.html]            -> кутилган натижалар билан солиштириш
//           node tests/first-blood.test.js new.html --diff old.html -> икки нусха натижаларини солиштириш
// Брaузер керак эмас: index.html дан HZ модули ва kdDerive функцияси кесиб олинади.
process.env.TZ = 'Asia/Tashkent';
const fs = require('fs'), path = require('path');

function load(file) {
  const html = fs.readFileSync(file, 'utf8');
  const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); if (i < 0 || j < 0) throw new Error('топилмади: ' + a); return html.slice(i, j); };
  const hz = cut('const HZ = (function(){', "if(typeof module!=='undefined') module.exports=HZ;");
  const der = cut('function kdDerive(now){', 'function kdState(D,now){');
  const src = hz + `
    const DAY=HZ.DAY, fdtS=HZ.fdtS, SIX=180*DAY-6e4;
    const BKIND={tola:'Туғруқ',saqt_z:'Ҳомила тушди (зоҳир)',saqt_y:'Ҳомила тушди (зоҳир эмас)',saqt_n:'Ҳомила тушди (номаълум)'};
    const PT=s=>{ const t=Date.parse(s); return isNaN(t)?null:t; };
    let KD=null;
    ${der}
    return function(kd, now){ KD=kd; return kdDerive(now); };`;
  return new Function(src)();
}

const DAY = 864e5;
const T0 = new Date(2026, 10, 1, 8, 0).getTime();          // 1 ноябр 2026, 08:00 (Тошкент)
const NOW = new Date(2026, 11, 20, 10, 30).getTime();      // 20 декабр 2026, 10:30
const iso = t => { const d = new Date(t), p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`; };
const at = d => iso(T0 + d * DAY);
// қон ёзуви: [бошланиш куни, тугаш куни|null(давом этмоқда)] — T0 дан нисбатан
const rec = (a, b, c = 'qizil') => ({ id: 'r' + a, a: at(a), b: b == null ? null : at(b), c });
function kd(prof, log, extra = {}) {
  return Object.assign({ v: 1, prof: Object.assign({ who: 'm', H: 0, T: 0, N: 0, anchor: '', yosh: 24, hol: 'm' }, prof), log,
    births: [], preg: { on: false, from: '', basis: 'lmp' }, gusl: {} }, extra);
}
const M = {};                                              // мубтадиа (одати йўқ)
const O = { who: 'o', H: 6, T: 24, hol: 'o' };             // мўътада: 6 кун ҳайз, 24 кун поклик, замони номаълум
const OA = (d) => Object.assign({}, O, { anchor: at(d) }); // мўътада + «Охирги ҳайз бошланган вақт (тақвимдан олдинги)»

// expect: ҳайз/нифос оралиқлари T0 га нисбатан кунларда; '' = ҳаммаси истеҳоза
const C = [
  // 1) Илк қон, мубтадиа
  ['M илк 2 кун', kd(M, [rec(0, 2)]), ''],
  ['M илк 3 кун', kd(M, [rec(0, 3)]), 'h0-3'],
  ['M илк 5 кун', kd(M, [rec(0, 5)]), 'h0-5'],
  ['M илк 7 кун', kd(M, [rec(0, 7)]), 'h0-7'],
  ['M илк 10 кун', kd(M, [rec(0, 10)]), 'h0-10'],
  ['M илк 11 кун', kd(M, [rec(0, 11)]), 'h0-10'],
  ['M илк 15 кун', kd(M, [rec(0, 15)]), 'h0-10'],
  // 2) Илк қон, мўътада (одат 6/24, замонсиз)
  ['O илк 2 кун', kd(O, [rec(0, 2)]), ''],
  ['O илк 3 кун', kd(O, [rec(0, 3)]), 'h0-3'],
  ['O илк 5 кун', kd(O, [rec(0, 5)]), 'h0-5'],
  ['O илк 7 кун', kd(O, [rec(0, 7)]), 'h0-7'],
  ['O илк 10 кун', kd(O, [rec(0, 10)]), 'h0-10'],
  ['O илк 11 кун (одатга қайтади)', kd(O, [rec(0, 11)]), 'h0-6'],
  ['O илк 15 кун (одатга қайтади)', kd(O, [rec(0, 15)]), 'h0-6'],
  // 3) Илк қон, мўътада + «Охирги ҳайз бошланган вақт (тақвимдан олдинги)».
  //    Сана илк қондан ОЛДИН бўлса — аёлнинг ўзи айтган олдинги ҳайз: 15 кунлик поклик шарти илк қонга ҳам қўйилади.
  ['OA -10: поклик 4 кун, илк 2 кун', kd(OA(-10), [rec(0, 2)]), ''],
  ['OA -10: поклик 4 кун, илк 5 кун', kd(OA(-10), [rec(0, 5)]), ''],
  ['OA -10: поклик 4 кун, илк 7 кун', kd(OA(-10), [rec(0, 7)]), ''],
  ['OA -10: поклик 4 кун, илк 10 кун', kd(OA(-10), [rec(0, 10)]), ''],
  ['OA -10: поклик 4 кун, илк 15 кун (11-кундан ҳайз)', kd(OA(-10), [rec(0, 15)]), 'h11-15'],
  ['OA -20: поклик 14 кун, илк 6 кун (1-кун истеҳоза)', kd(OA(-20), [rec(0, 6)]), 'h1-6'],
  ['OA -21: поклик роппа-роса 15 кун, илк 5 кун', kd(OA(-21), [rec(0, 5)]), 'h0-5'],
  ['OA -30: поклик 24 кун, илк 6 кун', kd(OA(-30), [rec(0, 6)]), 'h0-6'],
  //    Сана илк қон билан бир вақтда ёки ундан КЕЙИН — олдинги ҳайз эмас, эътиборга олинмайди.
  ['OA 0: сана илк қоннинг ўзи, илк 6 кун', kd(OA(0), [rec(0, 6)]), 'h0-6'],
  ['OA +3: сана илк қон ичида, илк 6 кун', kd(OA(3), [rec(0, 6)]), 'h0-6'],
  ['OA +20: сана илк қондан кейин, илк 5 кун', kd(OA(20), [rec(0, 5)]), 'h0-5'],
  ['OA +20: сана илк қондан кейин, илк 2 кун', kd(OA(20), [rec(0, 2)]), ''],
  ['OA +20: сана илк қондан кейин, илк 15 кун (одатга қайтади)', kd(OA(20), [rec(0, 15)]), 'h0-6'],
  // 4) Илк қон + иккинчи қон (орадаги поклик 14/15/20 кун)
  ['M 6 кун + 14 поклик + 5', kd(M, [rec(0, 6), rec(20, 25)]), 'h0-6'],
  ['M 6 кун + 15 поклик + 5', kd(M, [rec(0, 6), rec(21, 26)]), 'h0-6 h21-26'],
  ['M 6 кун + 20 поклик + 5', kd(M, [rec(0, 6), rec(26, 31)]), 'h0-6 h26-31'],
  ['O 6 кун + 14 поклик + 5', kd(O, [rec(0, 6), rec(20, 25)]), 'h0-6'],
  ['O 6 кун + 15 поклик + 5', kd(O, [rec(0, 6), rec(21, 26)]), 'h0-6 h21-26'],
  ['O 6 кун + 20 поклик + 5', kd(O, [rec(0, 6), rec(26, 31)]), 'h0-6 h26-31'],
  // 14 кунлик фосид поклик қон ҳукмида: жами 25 кун > 10, мўътада одат замонига (20–26-кунлар) қайтарилади (мавжуд одат мантиқи)
  ['OA -10: 6 кун + 14 поклик + 5 (одат замонига қайтади)', kd(OA(-10), [rec(0, 6), rec(20, 25)]), 'h20-25'],
  ['OA -10: 6 кун (истеҳоза) + 20 поклик + 5', kd(OA(-10), [rec(0, 6), rec(26, 31)]), 'h26-31'],
  ['OA -30: 6 кун + 20 поклик + 5', kd(OA(-30), [rec(0, 6), rec(26, 31)]), 'h0-6 h26-31'],
  ['M 2 кун + 14 поклик + 5 (ноқис поклик — давомли қон)', kd(M, [rec(0, 2), rec(16, 21)]), 'h0-10'],
  // 5) Кейин қўшилган (орқа санали) эски қон — энг эрта ёзув «илк» бўлади
  ['M кейин 24 кун олдинги қон қўшилди', kd(M, [rec(30, 36), rec(0, 6)]), 'h0-6 h30-36'],
  ['M кейин 10 кун олдинги қон қўшилди', kd(M, [rec(16, 21), rec(0, 5)]), 'h0-5'],
  ['OA +24: кейин эски қон қўшилди — сана энди илк қондан кейин', kd(OA(24), [rec(34, 40), rec(0, 5)]), 'h0-5 h34-40'],
  ['OA +10: эски қон қўшилди, сана ундан кейин, янги қондан олдин (поклик 14)', kd(OA(10), [rec(30, 36), rec(0, 5)]), 'h0-5 h30-36'],
  // 6) Давом этаётган илк қон (ҳозир)
  ['M давом этмоқда 2 кун', kd(M, [{ id: 'x', a: iso(NOW - 2 * DAY), b: null, c: 'qizil' }]), 'h' + Math.round((NOW - 2 * DAY - T0) / DAY * 100) / 100 + '-' + Math.round((NOW - T0) / DAY * 100) / 100 + 'p'],
  ['OA -10: давом этмоқда 2 кун, поклик 4 кун — истеҳоза', kd(Object.assign({}, O, { anchor: iso(NOW - 12 * DAY) }), [{ id: 'x', a: iso(NOW - 2 * DAY), b: null, c: 'qizil' }]), ''],
  ['OA сана бугун: давом этмоқда 2 кун — сана эътиборга олинмайди', kd(Object.assign({}, O, { anchor: iso(NOW) }), [{ id: 'x', a: iso(NOW - 2 * DAY), b: null, c: 'qizil' }]), 'h' + Math.round((NOW - 2 * DAY - T0) / DAY * 100) / 100 + '-' + Math.round((NOW - T0) / DAY * 100) / 100 + 'p'],
  // 7) Бошқа қоидалар ўзгармаслиги керак
  ['8 ёшли қиз — истеҳоза', kd(Object.assign({}, M, { yosh: 8 }), [rec(0, 6)]), ''],
  ['Ҳомиладорлик санаси тасдиқланган — истеҳоза', kd(M, [rec(0, 6)], { preg: { on: true, from: at(-60), basis: 'conc' } }), ''],
  ['Охирги ҳайз санаси таснифни ўзгартирмайди', kd(M, [rec(0, 6)], { preg: { on: true, from: at(-60), basis: 'lmp' } }), 'h0-6'],
  ['Туғруқдан кейин 30 кун — нифос', kd(M, [rec(0, 30)], { births: [{ id: 'b', at: at(0), kind: 'tola' }] }), 'n0-30'],
];

const fmt = D => D.hk.map(s => s.k + (Math.round((s.a - T0) / DAY * 100) / 100) + '-' + (Math.round((s.b - T0) / DAY * 100) / 100) + (s.prov ? 'p' : '')).join(' ');
function runAll(file) { const derive = load(file); return C.map(([n, K]) => { try { return fmt(derive(JSON.parse(JSON.stringify(K)), NOW)); } catch (e) { return 'THROW:' + e.message; } }); }

const args = process.argv.slice(2);
const file = path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : path.join(__dirname, '..', 'index.html'));
const got = runAll(file);
const di = args.indexOf('--diff');
if (di >= 0) {
  const old = runAll(path.resolve(args[di + 1]));
  let n = 0;
  C.forEach(([name], i) => { if (old[i] !== got[i]) { n++; console.log(`ЎЗГАРДИ  ${name}:  эски [${old[i] || 'истеҳоза'}]  ->  янги [${got[i] || 'истеҳоза'}]`); } });
  console.log(`\n${n} та ҳолатда натижа ўзгарди (жами ${C.length}).`);
  process.exit(0);
}
let bad = 0;
C.forEach(([name, , exp], i) => { const ok = got[i] === exp; if (!ok) bad++; console.log(`${ok ? 'OK  ' : 'FAIL'}  ${name}: ${got[i] || 'истеҳоза'}${ok ? '' : '   (кутилган: ' + (exp || 'истеҳоза') + ')'}`); });
console.log(`\n${C.length - bad}/${C.length} ўтди.`);
process.exit(bad ? 1 : 0);
