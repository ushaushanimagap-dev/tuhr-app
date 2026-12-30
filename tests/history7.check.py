"""A valid tracker may be missing the active session without being malformed."""
from pathlib import Path
import json, os, sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for scenario in ('empty','otherSession','cleared','otherProfile','conflict','newSession'):
        p = browser.new_page(reduced_motion='reduce',offline=True)
        p.set_default_timeout(5000)
        p.on('dialog',lambda d:d.accept())
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script("""{
          const scenario=%s;
          const from=new Date(Date.now()-86400000*110).toISOString().slice(0,10);
          const preg={on:true,basis:'lmp',from,trackingId:'pg_test'};
          const kd={v:1,prof:{onb:true,who:'m'},log:[],preg};
          localStorage.setItem('hayz-tour','1');
          localStorage.setItem('hayz-kd-v1',JSON.stringify(kd));
          const slot=kg=>({from,basis:'lmp',weight:kg?[{kg,t:Date.now()-86400000}]:[]});
          const local={}, phone={};
          if(scenario==='cleared') local.pg_test=slot(null);
          if(scenario==='otherSession'||scenario==='conflict') local.pg_old=slot(62);
          if(scenario==='conflict') phone.pg_old=slot(63);
          if(scenario!=='newSession') phone.pg_test=slot(56);
          if(scenario==='otherSession'||scenario==='newSession') phone.pg_earlier=slot(65);
          if(scenario==='otherProfile') kd.prof.ism='Other';
          window.raw=JSON.stringify({sessions:local});
          window.original=JSON.stringify({sessions:phone});
          localStorage.setItem('hayz-preg-v1',raw);
          window.mem={'hayz-kd-v1':JSON.stringify(kd),'hayz-preg-v1':original};
          window.Capacitor={isNativePlatform:()=>true,Plugins:{
            Filesystem:{writeFile:async({data})=>{window.payload=data;return {uri:'mock'}}},
            Share:{share:async()=>{}},
            Preferences:{keys:async()=>({keys:Object.keys(mem)}),
              get:async({key})=>({value:mem[key]??null}),
              set:async({key,value})=>{mem[key]=value},remove:async({key})=>{delete mem[key]}}
          }};
        }""" % json.dumps(scenario))
        p.goto(html.resolve().as_uri()+'#bosh')
        p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
        p.click('#opening')
        p.click('#hPgTile')
        p.click('[data-tool=weight]')
        blocked = scenario in ('conflict','otherProfile')
        recovered = scenario in ('empty','otherSession')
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
            if scenario=='otherSession':
                assert sessions['pg_old']['weight'][0]['kg']==62
            if scenario in ('otherSession','newSession'):
                assert sessions['pg_earlier']['weight'][0]['kg']==65
        p.close()
    assert not errors,errors
    browser.close()
    print('OK missing session reconciliation, conflicts, prior sessions, and explicit clearing')
