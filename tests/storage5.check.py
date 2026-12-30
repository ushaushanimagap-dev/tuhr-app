"""A partially cleared WebView must not overwrite phone-only pregnancy history."""
from pathlib import Path
import json, os, sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors=[]
    for scenario in ['legacy','session','other','invalid','wrongDate']:
        p=browser.new_page(reduced_motion='reduce')
        p.set_default_timeout(5000)
        p.on('dialog',lambda d:d.accept())
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script("""{
          const scenario=%s;
          const yesterday=Date.now()-86400000;
          localStorage.setItem('hayz-tour','1');
          const preg={on:true,basis:'lmp',from:new Date(Date.now()-86400000*110).toISOString().slice(0,10)};
          if(scenario!=='legacy') preg.trackingId='pg_test';
          const kd={v:1,prof:{onb:true,who:'m'},log:[],preg};
          localStorage.setItem('hayz-kd-v1',JSON.stringify(kd));
          if(scenario==='other') kd.prof.ism='Other';
          const weight=[{t:yesterday,kg:56}];
          const from=scenario==='wrongDate'?new Date(yesterday).toISOString().slice(0,10):preg.from;
          const data=scenario==='legacy'?{weight}:{sessions:{pg_test:{weight,from,basis:'lmp'},
            pg_earlier:{weight:[{t:yesterday,kg:65}],from,basis:'lmp'}}};
          window.original=scenario==='invalid'?'{"weight":null}':JSON.stringify(data);
          window.mem={'hayz-kd-v1':JSON.stringify(kd),'hayz-preg-v1':original};
          window.Capacitor={isNativePlatform:()=>true,Plugins:{
            Filesystem:{writeFile:async({data})=>{window.payload=data;return {uri:'mock'}}},
            Share:{share:async()=>{}},
            Preferences:{keys:async()=>({keys:Object.keys(mem)}),
              get:async({key})=>({value:mem[key]??null}),
              set:async({key,value})=>{mem[key]=value},remove:async({key})=>{delete mem[key]}}
          }};
        }"""%json.dumps(scenario))
        p.goto(html.resolve().as_uri()+'#bosh')
        p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
        p.click('#opening')
        p.click('#hPgTile')
        p.click('[data-tool=weight]')
        blocked=scenario in ('other','invalid','wrongDate')
        if blocked:
            expect(p.locator('#tuhrSheet')).to_contain_text('тиклаб бўлмади')
            assert p.locator('#wtAdd').count()==0
            assert p.evaluate("localStorage.getItem('hayz-preg-v1')===null&&mem['hayz-preg-v1']===original")
        else:
            expect(p.locator('#wtKg')).to_have_value('56')
            p.fill('#wtKg','57')
            p.click('#wtAdd')
            p.evaluate('TuhrPrefs.flush()')
        p.click('#tuhrSheet .shx')
        p.evaluate("location.hash='#sozlama/xavfsizlik'")
        p.click('#tzExp')
        if blocked:
            expect(p.locator('#tzMsg.bad')).to_contain_text('тиклаб бўлмади')
            assert p.evaluate('!window.payload')
        else:
            p.wait_for_function('!!window.payload')
            saved=p.evaluate("mem['hayz-preg-v1']")
            assert saved==p.evaluate("JSON.parse(payload).data['hayz-preg-v1']")
            sessions=json.loads(saved)['sessions']
            key='legacy' if scenario=='legacy' else 'pg_test'
            assert [x['kg'] for x in sessions[key]['weight']]==[56,57]
            if key=='pg_test':
                assert sessions['pg_earlier']['weight'][0]['kg']==65
        p.close()
    browser.close()
    assert not errors, errors
    print('OK phone pregnancy recovery, session isolation and history export')
