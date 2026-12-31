// node tests/backup.test.js [index.html]
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const assert = require('node:assert/strict'), test = require('node:test');
const html = fs.readFileSync(process.argv[2] || path.join(__dirname,'../index.html'), 'utf8');
function script(id) {
  const marker = '<script id="' + id + '">';
  assert.ok(html.includes(marker));
  return html.split(marker)[1].split('</script>')[0];
}
const main = 'hayz-kd-v1', bak = main + '-bak', geo = 'hayz-prgeo';
const record = {id:'abc', a:'2026-02-01T09:30', b:null, c:'qizil'};
const calendar = {v:1, prof:{onb:true, who:'', hol:''}, log:[record], preg:{on:true, from:'', basis:'lmp'}};
const old = JSON.stringify({...calendar, log:[]});
const initial = {[main]:old, [bak]:old, [geo]:'private', 'hayz-prcity':'geo', 'hayz-pin':'code',
  'hayz-test-v1':'{"c1":1}', 'hayz-preg-v1':'{"weight":[]}', 'hayz-notify':'1', 'hayz-kd-v1-corrupt-1':'damaged', other:'ok'};
const pack = (o,more={}) => JSON.stringify({app:'tuhr',v:1,data:{[main]:JSON.stringify(o),...more}});
async function fixture(native=false, seed=initial) {
  class Storage {
    constructor(values={}) { this.data = new Map(Object.entries(values)); }
    get length() { return this.data.size; }
    getItem(k) { return this.data.get(k) ?? null; }
    setItem(k,v) { if(this.fail===k) throw Error('quota'); this.data.set(k,String(v)); }
    removeItem(k) { this.data.delete(k); }
    key(i) { return [...this.data.keys()][i]; }
  }
  const localStorage = new Storage(seed), prefs = new Storage({...seed, 'hayz-orphan':'stale'});
  const calls = {reload:0, confirm:0, freeze:false, deleted:[]};
  const Plugins = {
    Preferences:{
      keys:async()=>({keys:[...prefs.data.keys()]}), get:async({key})=>({value:prefs.getItem(key)}),
      set:async({key,value})=>{ if(prefs.fail===key){ prefs.fail=null; throw Error('disk'); } prefs.setItem(key,value); },
      remove:async({key})=>prefs.removeItem(key)
    },
    LocalNotifications:{cancel:async({notifications})=>{ calls.cancel=notifications.map(x=>x.id).join(','); }},
    Filesystem:{
      readdir:async()=>({files:[{name:'tuhr-zaxira-2026-01-01.json'},{name:'unrelated.json'}]}),
      deleteFile:async({path})=>calls.deleted.push(path)
    }
  };
  const ctx = vm.createContext({Storage, localStorage, sessionStorage:new Storage(), prefs, calls,
    Capacitor:native?{isNativePlatform:()=>true,Plugins}:undefined,
    setTimeout:()=>0, clearTimeout(){}, addEventListener(){}, document:{body:{},addEventListener(){}},
    confirm(text){ calls.confirm++; calls.prompt=text; return !calls.decline; }, location:{reload(){ calls.reload++; }},
    TuhrKdFreeze(){ calls.freeze=true; return ()=>{ calls.freeze=false; }; }
  });
  ctx.window=ctx;
  vm.runInContext(script('tuhr-store-js'),ctx);
  if(native) await ctx.TuhrPrefs.ready;
  const src = script('tuhr-native-js');
  assert.ok(src.includes('card(); lockNow();'));
  vm.runInContext(src.slice(0,src.indexOf('card(); lockNow();')) + 'window.api={backupData,restoreData}; })();',ctx);
  return ctx;
}
test('Buzilgan, bo‘sh va nomaʼlum formatlarni tasdiqlashdan oldin rad etadi', async()=>{
  const x=await fixture();
  for(const text of ['{','{}','{"log":[]}',pack({}),pack({log:[]}),pack({log:[null]}),
    pack({...calendar,log:[{...record,a:'2026-02-30'}]}),pack({...calendar,births:[null]}),
    pack({...calendar,notes:{}}),pack({...calendar,prof:[]}),pack(calendar,{'hayz-preg-v1':'{"weight":null}'}),
    pack(calendar,{'hayz-test-v1':'false'}),pack(calendar,{[main]:{}}),pack(calendar).replace('"v":1','"v":2')]){
    assert.ok(await x.api.restoreData(text),text);
  }
  assert.equal(x.calls.confirm,0); assert.equal(x.calls.reload,0);
  assert.deepEqual(Object.fromEntries(x.localStorage.data),initial);
});
test('Profil chegaralari va zid yozuvlar tasdiqdan ham, eksportdan ham o‘tmaydi',async()=>{
  const x=await fixture(true), source=await fixture();
  const next={...record,id:'next',a:'2026-02-02T09:30'}, future='2099-01-01T00:00';
  const invalid=[
    ...[150,'150',4,101,5.5].map(yosh=>({yosh})),
    ...['29:59','24:00','23:60'].map(f=>({pr:{f}})),
    {H:2},{H:10.5},{H:7.1},{T:12},{T:401},{N:0.5},{N:45},{gusl:0},{gusl:121},{hoff:-3},{anchor:future}
  ].map(prof=>({prof}));
  invalid.push(
    {log:[{...record,a:future},{...next,a:'2099-01-02T00:00'}]},
    {log:[record,next]}, {log:[next,{...record,b:'2026-02-02T09:31'}]},
    {log:[record,{...next,b:'2026-02-03T00:00'}]},
    ...[{a:future},{a:'2026-01-01T24:00'},{b:future},{b:record.a},{ageAtEntry:101},{ageSource:'bad'}]
      .map(fields=>({log:[{...record,...fields}]})),
    {preg:{on:true,from:future}}, {births:[{id:'b',at:future,kind:'tola'}]},
    {births:[{id:'b',at:record.a,kind:'tola',preg:next.a}]},
    {notes:[{id:'n',d:'2099-01-01',t:'abc'}]}, {qz:{mr:20001}}, {qz:{mn:-1}}
  );
  for(const fields of invalid){
    const cal={...calendar,...fields};
    assert.ok(await x.api.restoreData(pack(cal)),JSON.stringify(fields));
    source.localStorage.setItem(main,JSON.stringify(cal));
    assert.throws(()=>source.api.backupData(),/Backup/,JSON.stringify(fields));
  }
  for(const fields of [{weight:[{t:1,kg:201}]},{contr:[{t:5,e:4}]},{kickRun:{t:2,n:-1}},{visits:{12:'bad'}}]){
    const sessions={pg_xyz:{from:'2026-01-01',basis:'lmp',...fields}};
    assert.ok(await x.api.restoreData(pack(calendar,{'hayz-preg-v1':JSON.stringify({sessions})})));
  }
  assert.equal(x.calls.confirm,0); assert.equal(x.calls.reload,0); assert.equal(x.calls.freeze,false);
  assert.deepEqual(Object.fromEntries(x.localStorage.data),initial);
  assert.deepEqual(Object.fromEntries(x.prefs.data),{...initial,'hayz-orphan':'stale'});
});
test('Tutash yozuvlar, alohida kuzatuvlar va eski profil shakllari tiklanadi',async()=>{
  const session={from:'2025-01-01',basis:'lmp',visits:{12:Date.now()},weight:[{kg:65.5,t:Date.now()}]};
  const tracking=JSON.stringify({sessions:{legacy:session,pg_ab12:session}});
  for(const yosh of [0,'','24',5,100]){
    const cal={...calendar,prof:{yosh,H:3.5,T:400,N:0,gusl:120,hoff:2,pr:{f:'',s:'00:00',i:'23:59'}},
      log:[{...record,ageAtEntry:5,ageSource:'profile'},{...record,id:'white',c:'oq'},
        {...record,id:'older',a:'2026-01-30T00:00',b:record.a,ageAtEntry:null,ageSource:'legacy'}]};
    const source=await fixture(false,{...initial,[main]:JSON.stringify(cal),'hayz-preg-v1':tracking});
    const x=await fixture(true);
    assert.equal(await x.api.restoreData(source.api.backupData()),'');
    assert.equal(x.calls.reload,1);
    for(const store of [x.localStorage,x.prefs]){
      assert.deepEqual(JSON.parse(store.getItem(main)),cal);
      assert.equal(store.getItem('hayz-preg-v1'),tracking);
      assert.equal(store.getItem('hayz-test-v1'),initial['hayz-test-v1']);
    }
  }
});
test('Faylda yo‘q javoblar va kuzatuvlar faqat tasdiqdan so‘ng ikkala ombordan o‘chadi',async()=>{
  for(const file of [pack(calendar),JSON.stringify(calendar)]){
    const x=await fixture(true,{...initial,'hayz-theme':'dark','hayz-script':'lat'});
    x.calls.decline=true; await x.api.restoreData(file);
    assert.match(x.calls.prompt,/test javoblari/); assert.match(x.calls.prompt,/PIN/);
    for(const store of [x.localStorage,x.prefs]) assert.equal(store.getItem('hayz-test-v1'),initial['hayz-test-v1']);
    x.calls.decline=false; assert.equal(await x.api.restoreData(file),'');
    for(const store of [x.localStorage,x.prefs]){
      assert.equal(store.getItem('hayz-test-v1'),null); assert.equal(store.getItem('hayz-preg-v1'),null);
      assert.equal(store.getItem('hayz-theme'),'dark'); assert.equal(store.getItem('hayz-pin'),'code');
    }
  }
});
test('Eksport va qayta tiklash GPS, PIN, shahar va eslatmalarni ko‘chirmaydi', async()=>{
  const info={...calendar,prof:{onb:true,who:'',hol:'homila'},births:[
    {id:'b',at:'2026-01-30T10:00',kind:'tola',preg:{from:'2025-05-01T00:00',basis:'conc'}}]};
  const source=await fixture(false,{...initial,[main]:JSON.stringify(info)}), target=await fixture(true);
  const file=JSON.parse(source.api.backupData());
  for(const key of [geo,bak,'hayz-pin','hayz-prcity','hayz-notify','hayz-kd-v1-corrupt-1']) assert.equal(file.data[key],undefined);
  Object.assign(file.data,{[geo]:'different','hayz-pin':'other','hayz-notify':'0',[bak]:'bad','hayz-other':'unknown'});
  assert.equal(await target.api.restoreData(JSON.stringify(file)),'');
  assert.equal(target.calls.reload,1);
  for(const store of [target.localStorage,target.prefs]){
    for(const key of [main,bak]) assert.deepEqual(JSON.parse(store.getItem(key)),info);
    assert.equal(store.getItem(geo),'private'); assert.equal(store.getItem('hayz-pin'),'code');
    assert.equal(store.getItem('hayz-notify'),'1'); assert.equal(store.getItem('hayz-other'),null);
  }
});
test('Eski taqvim nusxasi va bekor qilish',async()=>{
  const x=await fixture(), text=JSON.stringify({log:[record]});
  x.calls.decline=true; await x.api.restoreData(text); assert.equal(x.localStorage.getItem(main),old);
  x.calls.decline=false; assert.equal(await x.api.restoreData(text),'');
  assert.equal(x.localStorage.getItem(main),text); assert.equal(x.localStorage.getItem(bak),text);
  assert.equal(x.calls.reload,1);
});
for(const store of ['localStorage','prefs']) test(store+' yozish xatosida ikkala ombor ham avvalgi holatiga qaytadi',async()=>{
  const x=await fixture(true); x[store].fail=bak;
  assert.ok(await x.api.restoreData(pack(calendar,{'hayz-theme':'dark'})));
  assert.deepEqual(Object.fromEntries(x.localStorage.data),initial);
  assert.deepEqual(Object.fromEntries(x.prefs.data),{...initial,'hayz-orphan':'stale'});
  assert.equal(x.calls.freeze,false); assert.equal(x.calls.reload,0); assert.equal(x.document.body.inert,false);
});
for(const all of [true,false]) test(all?'To‘liq o‘chirish':'Taqvim bilan profilni o‘chirish',async()=>{
  const x=await fixture(true);
  assert.equal(await x.TuhrWipe(all),''); assert.equal(x.calls.reload,1);
  assert.equal(x.calls.cancel,'101,102'); assert.deepEqual(x.calls.deleted,all?['tuhr-zaxira-2026-01-01.json']:[]);
  for(const store of [x.localStorage,x.prefs]){
    for(const key of [main,bak,'hayz-kd-v1-corrupt-1','hayz-preg-v1']) assert.equal(store.getItem(key),null);
    assert.equal(store.getItem('other'),'ok');
    if(all) assert.equal(store.length,1);
    else for(const key of [geo,'hayz-pin','hayz-test-v1']) assert.equal(store.getItem(key),initial[key]);
  }
});
