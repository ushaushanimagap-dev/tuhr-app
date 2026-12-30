"""Check phone-only older periods even when both stores have the active session."""
from pathlib import Path
import json, os, sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for scenario in ('olderOnlyOnPhone','cleared','otherProfile','conflict','inactive'):
        p = browser.new_page(reduced_motion='reduce',offline=True)
        p.set_default_timeout(5000)
        p.on('dialog',lambda d:d.accept())
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script("""{
          const scenario=%s;
          const day=86400000, now=Date.now();
          const date=n=>new Date(now-day*n).toISOString().slice(0,10);
          const preg={on:scenario!=='inactive',basis:'lmp',from:date(110),trackingId:'pg_test'};
          const kd={v:1,prof:{onb:true,who:'m'},log:[],preg};
          localStorage.setItem('hayz-tour','1');
          const calendar=JSON.stringify(kd);
          const slot=(kg,age)=>({from:date(age+109),basis:'lmp',weight:kg?[{kg,t:now-day*age}]:[]});
          const local={pg_test:slot(scenario==='cleared'?null:56,1),pg_local:slot(65,900)};
          const phone={pg_test:slot(56,1),pg_old:slot(62,435)};
          if(scenario==='conflict') local.pg_old=slot(63,435);
          if(scenario==='otherProfile') kd.prof.ism='Other';
          window.raw=JSON.stringify({sessions:local});
          window.original=JSON.stringify({sessions:phone});
          if(!sessionStorage.phone){
            localStorage.setItem('hayz-kd-v1',calendar);
            localStorage.setItem('hayz-preg-v1',raw);
            sessionStorage.phone=JSON.stringify({'hayz-kd-v1':JSON.stringify(kd),'hayz-preg-v1':original});
          }
          window.mem=JSON.parse(sessionStorage.phone);
          const persist=()=>{sessionStorage.phone=JSON.stringify(mem)};
          window.Capacitor={isNativePlatform:()=>true,Plugins:{
            Filesystem:{writeFile:async({data})=>{window.payload=data;return {uri:'mock'}}},
            Share:{share:async()=>{}},
            Preferences:{keys:async()=>({keys:Object.keys(mem)}),
              get:async({key})=>({value:mem[key]??null}),
              set:async({key,value})=>{mem[key]=value;persist()},
              remove:async({key})=>{delete mem[key];persist()}}
          }};
        }""" % json.dumps(scenario))
        p.goto(html.resolve().as_uri()+'#bosh')
        p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
        p.click('#opening')
        if scenario=='inactive':
            assert p.evaluate("JSON.parse(localStorage['hayz-preg-v1']).sessions.pg_old.weight[0].kg")==62
            p.close()
            continue
        p.click('#hPgTile')
        p.click('[data-tool=weight]')
        blocked = scenario in ('conflict','otherProfile')
        recovered = scenario!='cleared'
        if blocked:
            expect(p.locator('#tuhrSheet')).to_contain_text('тиклаб бўлмади')
            assert not p.locator('#wtAdd').count()
            assert p.evaluate("localStorage.getItem('hayz-preg-v1')===raw&&mem['hayz-preg-v1']===original")
        else:
            expect(p.locator('#wtKg')).to_have_value('56' if recovered else '')
            p.fill('#wtKg','57')
            p.click('#wtAdd')
            p.evaluate('TuhrPrefs.flush()')
        p.click('#tuhrSheet .shx')
        p.evaluate("location.hash='#sozlama/xavfsizlik'")
        p.click('#tzExp')
        if blocked:
            expect(p.locator('#tzMsg.bad')).to_be_visible()
            assert p.evaluate('!window.payload')
        else:
            p.wait_for_function('!!window.payload')
            saved=p.evaluate("mem['hayz-preg-v1']")
            assert saved==p.evaluate("JSON.parse(payload).data['hayz-preg-v1']")
            sessions=json.loads(saved)['sessions']
            assert [x['kg'] for x in sessions['pg_test']['weight']]==([56,57] if recovered else [57]),scenario
            assert sessions['pg_old']['weight'][0]['kg']==62
            assert sessions['pg_local']['weight'][0]['kg']==65
            if scenario=='olderOnlyOnPhone':
                p.click('#smMore summary')
                with p.expect_navigation():
                    p.click('#smCalendarWipe')
                p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
                assert p.evaluate("!mem['hayz-preg-v1']&&!localStorage.getItem('hayz-preg-v1')")
        p.close()
    assert not errors,errors
    browser.close()
    print('OK older sessions, explicit clearing, inactive pregnancy, conflicts and wipe')
