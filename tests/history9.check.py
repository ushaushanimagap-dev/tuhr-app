"""Failed native writes must not strand a later local entry or erase conflicting edits."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for scenario in ('once','silent','edited','deleted','persistent'):
        p = browser.new_page(offline=True,reduced_motion='reduce')
        p.set_default_timeout(4500)
        dialogs = []
        p.on('dialog',lambda d:(dialogs.append(d.message),d.accept()))
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script("""{
          const sc=%s, key='hayz-preg-v1', day=86400000;
          if(!sessionStorage.mem){
            const from=new Date(Date.now()-110*day).toISOString().slice(0,10);
            const kd=JSON.stringify({v:1,prof:{onb:true,who:'m'},log:[],preg:{on:true,basis:'lmp',from,trackingId:'pg_test'}});
            const slot={from,basis:'lmp',weight:[{kg:56,t:Date.now()-day}]};
            localStorage.setItem('hayz-tour','1');
            localStorage.setItem('hayz-kd-v1',kd);
            localStorage.setItem(key,JSON.stringify({sessions:{pg_test:slot}}));
            sessionStorage.mem=JSON.stringify({'hayz-kd-v1':kd,[key]:JSON.stringify({sessions:{pg_test:slot,pg_old:slot}})});
          }
          window.mem=JSON.parse(sessionStorage.mem);
          window.Capacitor={isNativePlatform:()=>true,Plugins:{
            Filesystem:{writeFile:async({data})=>{window.payload=data;return {uri:'mock'}}},
            Share:{share:async()=>{}},
            Preferences:{keys:async()=>({keys:Object.keys(mem)}),
              get:async({key})=>({value:mem[key]??null}),
              set:async({key:k,value})=>{
                if(k===key&&(!sessionStorage.failed||sc==='persistent')){
                  sessionStorage.failed='1';
                  if(sc==='silent') return;
                  throw Error('disk');
                }
                mem[k]=value;sessionStorage.mem=JSON.stringify(mem);
              },remove:async({key})=>{delete mem[key];sessionStorage.mem=JSON.stringify(mem)}}
          }};
        }""" % json.dumps(scenario))
        p.goto(html.resolve().as_uri()+'#bosh')
        def start():
            p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
            p.click('#opening')
            p.click('#hPgTile')
            p.click('[data-tool=weight]')
        start()
        p.fill('#wtKg','57')
        p.click('#wtAdd')
        p.evaluate('TuhrPrefs.flush()')
        assert any('нусха янгиланмади' in d for d in dialogs),dialogs
        key='hayz-preg-v1'
        phone=json.loads(p.evaluate("mem['hayz-preg-v1']"))
        weights=phone['sessions']['pg_test']['weight']
        assert [x['kg'] for x in weights]==[56]
        if scenario=='edited':
            weights[0]['kg']=59
        if scenario=='deleted':
            weights.clear()
        p.evaluate("data=>{mem['hayz-preg-v1']=JSON.stringify(data);sessionStorage.mem=JSON.stringify(mem)}",phone)
        for i in range(2):
            p.reload()
            start()
            saved=json.loads(p.evaluate("mem['hayz-preg-v1']"))
            local=json.loads(p.evaluate("localStorage['hayz-preg-v1']"))
            assert [x['kg'] for x in local['sessions']['pg_test']['weight']]==[56,57]
            assert local['sessions']['pg_old']==phone['sessions']['pg_old']
            if scenario in ('edited','deleted'):
                assert saved==phone and not p.locator('#wtAdd').count()
                assert p.evaluate('!!TuhrPrefs.trackingWarning')
                continue
            expect(p.locator('#wtKg')).to_have_value('57')
            assert saved==(phone if scenario=='persistent' else local)
            p.click('#tuhrSheet .shx')
            p.evaluate("location.hash='#sozlama/xavfsizlik'")
            p.click('#tzExp')
            p.wait_for_function('!!window.payload')
            assert json.loads(p.evaluate('window.payload'))['data'][key]==p.evaluate("localStorage['hayz-preg-v1']")
            p.evaluate("location.hash='#bosh'")
            p.wait_for_selector('#hPgTile')
        p.close()
    browser.close()
    assert not errors,errors
    print('OK retry, readback, export after failure, preserved conflicting phone edits and deletions')
