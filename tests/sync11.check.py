from pathlib import Path
import json, sys, os
from playwright.sync_api import sync_playwright
html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
errors=[]
with sync_playwright() as w:
 b=w.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
 for action in ['name','unchanged','surname','phoneEdit','delete']:
  p=b.new_page(reduced_motion='reduce',offline=True,viewport={'width':360,'height':720})
  p.set_default_timeout(5000)
  p.on('dialog',lambda d:d.accept())
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.add_init_script("""{
   const key='hayz-preg-v1', main='hayz-kd-v1';
   if(!sessionStorage.db){
    const from=new Date(Date.now()-86400000*90).toISOString().slice(0,10);
    const d={[main]:JSON.stringify({v:1,prof:{onb:true,who:'m',hol:'homila',ism:'Demo',H:5,T:25},log:[],preg:{on:true,from,basis:'lmp',trackingId:'pg_test'}}),
    [key]:JSON.stringify({sessions:{pg_test:{from,basis:'lmp',weight:[{t:Date.now()-86400000,kg:56}]}}})};
    sessionStorage.db=JSON.stringify(d);
    Object.assign(localStorage,d,{'hayz-tour':'1','hayz-script':'lat'});
   }
   window.db=JSON.parse(sessionStorage.db);
   window.Capacitor={isNativePlatform:()=>true,Plugins:{
    Filesystem:{writeFile:async({data})=>{window.payload=data;return {uri:'mock'}}},
    Share:{share:async()=>{}},
    Preferences:{keys:async()=>({keys:Object.keys(db)}),get:async({key})=>({value:db[key]??null}),
    set:async({key:k,value})=>{if(k===key&&!sessionStorage.once){sessionStorage.once=1;throw Error('disk')};db[k]=value;sessionStorage.db=JSON.stringify(db)},
    remove:async({key})=>{delete db[key];sessionStorage.db=JSON.stringify(db)}}}};
   window.observe=()=>[localStorage[main]===db[main],JSON.parse(db[main]).prof.ism,JSON.parse(localStorage[key]).sessions.pg_test.weight.map(v=>v.kg),JSON.parse(db[key]).sessions.pg_test.weight.map(v=>v.kg),!!localStorage['hayz-kd-v1-track-retry'],!!TuhrPrefs.trackingWarning];
  }""")
  p.goto(html.resolve().as_uri()+'#bosh')
  def ready():
   p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
   p.click('#opening')
  ready()
  p.click('#hPgTile')
  p.click('[data-tool=weight]')
  p.fill('#wtKg','57')
  p.click('#wtAdd')
  p.evaluate('TuhrPrefs.flush()')
  assert p.evaluate('observe()')==[True,'Demo',[56,57],[56],True,False]
  p.click('#tuhrSheet .shx')
  if action=='phoneEdit':
   p.evaluate('''()=>{
    const tracked=JSON.parse(db['hayz-preg-v1'])
    tracked.sessions.pg_test.weight[0].kg=60
    db['hayz-preg-v1']=JSON.stringify(tracked)
    sessionStorage.db=JSON.stringify(db)
   }''')
  elif action=='delete':
   p.evaluate("()=>{delete db['hayz-preg-v1'];sessionStorage.db=JSON.stringify(db)}")
  p.evaluate("location.hash='#sozlama'")
  p.click('#profEdit')
  expected='Demo' if action in ('unchanged','surname') else 'Demo2'
  if action=='surname':
   p.fill('#obF','New')
  elif action!='unchanged':
   p.fill('#obI','Demo2')
  p.click('#obNext')
  p.click('#obDone')
  p.wait_for_timeout(450)
  p.evaluate('TuhrPrefs.flush()')
  assert p.evaluate("JSON.parse(localStorage['hayz-kd-v1']).prof.ism")==expected
  for _ in range(2):
   p.reload()
   ready()
   p.evaluate('TuhrPrefs.flush()')
   if action in ('name','unchanged','surname'):
    state=p.evaluate('observe()')
    assert state==[True,expected,[56,57],[56,57],False,False],state
   else:
    assert p.evaluate('!!TuhrPrefs.trackingWarning')
    if action=='phoneEdit':
     assert p.evaluate('observe()')[3]==[60]
    else:
     assert p.evaluate("!db['hayz-preg-v1']")
    assert p.evaluate("JSON.parse(localStorage['hayz-preg-v1']).sessions.pg_test.weight.length")==2
  p.evaluate("location.hash='#sozlama/xavfsizlik'")
  p.click('#tzExp')
  p.wait_for_timeout(260)
  if action in ('name','unchanged','surname'):
   p.wait_for_function('!!window.payload')
   assert p.evaluate("JSON.parse(payload).data['hayz-preg-v1']===db['hayz-preg-v1']")
   if action=='unchanged':
    # Import the actual recovery export on a separate profile.
    payload=p.evaluate('window.payload')
    assert 'hayz-kd-v1-track-retry' not in json.loads(payload)['data']
    fresh=b.new_page(offline=True,reduced_motion='reduce')
    fresh.set_default_timeout(6500)
    fresh.on('dialog',lambda d:d.accept())
    fresh.on('pageerror',lambda e:errors.append(str(e)))
    fresh.add_init_script('''if(!localStorage['hayz-kd-v1']){
      localStorage.setItem('hayz-tour','1');
      localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,who:'m',ism:'Fresh'},log:[]}));
    }''')
    fresh.goto(html.resolve().as_uri()+'#sozlama/xavfsizlik')
    fresh.click('#opening')
    with fresh.expect_navigation():
     fresh.set_input_files('#tzImp',dict(name='recovery.json',mimeType='application/json',buffer=payload.encode()))
    assert fresh.evaluate("JSON.parse(localStorage['hayz-kd-v1']).prof.ism")=='Demo'
    assert fresh.evaluate("JSON.parse(localStorage['hayz-preg-v1']).sessions.pg_test.weight.map(x=>x.kg)")==[56,57]
    fresh.close()
  else:
   assert p.evaluate('!window.payload')
  print(action,'OK',flush=True)
  p.close()
 b.close()
 assert not errors, errors
