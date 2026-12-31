"""Recover exact pending legacy writes on profile save, preserve divergent phone data."""
import json
import os
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for scenario in ('legacy','flat','same','phoneEdit','phoneProfile','deleted'):
        p = browser.new_page(offline=True, reduced_motion='reduce')
        p.set_default_timeout(6500)
        p.on('dialog',lambda d:d.accept())
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script("""{
          const key='hayz-preg-v1', main='hayz-kd-v1', day=86400000;
          if(!sessionStorage.db){
            const from=new Date(Date.now()-day*90).toISOString().slice(0,10);
            const preg={on:true,from};
            const weight=[{t:Date.now()-day,kg:56}];
            const nested=%s;
            if(nested) preg.basis='lmp';
            const track=nested?{sessions:{legacy:{from,basis:'lmp',weight}}}
              :{kicks:[],contr:[],visits:{},weight:[{t:Date.now()-day*200,kg:52},...weight]};
            const original={[main]:JSON.stringify({v:1,prof:{onb:true,who:'m',hol:'homila',ism:'Demo',H:5,T:25},log:[],preg}),
                            [key]:JSON.stringify(track)};
            sessionStorage.db=JSON.stringify(original);
            Object.assign(localStorage,original,{'hayz-tour':'1','hayz-script':'lat'});
          }
          window.db=JSON.parse(sessionStorage.db);
          const commit=()=>sessionStorage.db=JSON.stringify(db);
          window.Capacitor={isNativePlatform:()=>true,Plugins:{
            Filesystem:{writeFile:async({data})=>{window.payload=data;return {uri:'mock'}}},
            Share:{share:async()=>{}},
            Preferences:{keys:async()=>({keys:Object.keys(db)}),get:async({key})=>({value:db[key]??null}),
              set:async({key:k,value})=>{
                if(k===key&&!sessionStorage.once){sessionStorage.once=1;throw Error('disk')}
                db[k]=value;commit()
              },
              remove:async({key})=>{delete db[key];commit()}}
          }};
        }""" % json.dumps(scenario=='legacy'))
        # Keep Web Storage on the same secure origin across WebView reloads.
        # Fulfil the document locally, retaining offline mode and the exact bundle.
        p.route('https://tuhr.test/', lambda route: route.fulfill(
            body=html.read_bytes(), content_type='text/html; charset=utf-8'))
        p.goto('https://tuhr.test/#bosh')
        def ready():
            p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
            p.click('#opening')
        ready()
        p.click('#hPgTile')
        p.click('[data-tool=weight]')
        expect(p.locator('#wtKg')).to_have_value('56')
        p.fill('#wtKg','57')
        p.click('#wtAdd')
        p.evaluate('TuhrPrefs.flush()')
        assert p.evaluate("!!localStorage['hayz-kd-v1-track-retry']")
        local=p.evaluate("localStorage['hayz-preg-v1']")
        history=json.loads(local)
        assert [v['kg'] for v in history['sessions']['legacy']['weight']]==[56,57]
        if scenario!='legacy':
            assert [v['kg'] for v in history['weight']]==[52,56]
        p.click('#tuhrSheet .shx')
        p.evaluate("""scenario=>{
          if(scenario==='phoneEdit'){
            const t=JSON.parse(db['hayz-preg-v1']);
            t.weight[1].kg=58;db['hayz-preg-v1']=JSON.stringify(t);
          }
          if(scenario==='phoneProfile'){
            const m=JSON.parse(db['hayz-kd-v1']);
            m.prof.ism='Different';db['hayz-kd-v1']=JSON.stringify(m);
          }
          if(scenario==='deleted') delete db['hayz-preg-v1'];
          sessionStorage.db=JSON.stringify(db);
        }""",scenario)
        before=p.evaluate('db')
        p.evaluate("location.hash='#sozlama'")
        p.click('#profEdit')
        if scenario!='same':
            p.fill('#obI','Demo2')
        p.click('#obNext')
        p.click('#obDone')
        p.evaluate('TuhrPrefs.flush()')
        for _ in range(2):
            p.reload()
            ready()
            p.evaluate('TuhrPrefs.flush()')
            restored=p.evaluate("localStorage.getItem('hayz-preg-v1')")
            assert restored==local, (scenario, _, local, restored, p.evaluate(
                "[!!sessionStorage.db, !!TuhrPrefs.trackingWarning, !!localStorage['hayz-kd-v1-track-retry']]"))
            if scenario in ('phoneEdit','phoneProfile','deleted'):
                assert p.evaluate('!!TuhrPrefs.trackingWarning'),scenario
                assert p.evaluate("db['hayz-preg-v1']??null")==before.get('hayz-preg-v1')
                assert p.evaluate("db['hayz-kd-v1']")==before['hayz-kd-v1']
            else:
                assert not p.evaluate('!!TuhrPrefs.trackingWarning'),scenario
                assert p.evaluate("db['hayz-preg-v1']")==local
                assert p.evaluate("db['hayz-kd-v1']===localStorage['hayz-kd-v1']")
                assert p.evaluate("JSON.parse(db['hayz-kd-v1']).prof.ism")==('Demo' if scenario=='same' else 'Demo2')
                assert p.evaluate("!localStorage['hayz-kd-v1-track-retry']")
        if scenario in ('legacy','flat','same'):
            p.evaluate("location.hash='#sozlama/xavfsizlik'")
            p.click('#tzExp')
            p.wait_for_function('!!window.payload')
            assert p.evaluate("JSON.parse(payload).data['hayz-preg-v1']")==local
        p.close()
        print('OK',scenario,flush=True)
    browser.close()
    assert not errors,errors
