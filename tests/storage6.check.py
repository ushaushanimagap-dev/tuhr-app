"""Corrupted local pregnancy records cannot silently overwrite valid phone history."""
from pathlib import Path
import json, os, sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for case in ('null','truncated','quota','unmatched','web'):
        p = browser.new_page(reduced_motion='reduce',offline=True)
        p.set_default_timeout(4500)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('dialog',lambda d:d.accept())
        p.add_init_script("""{
          const scenario=%s;
          if(!sessionStorage.seeded){
            sessionStorage.seeded='1';
            const from=new Date(Date.now()-86400000*110).toISOString().slice(0,10);
            const preg={on:true,basis:'lmp',from,trackingId:'pg_test'};
            const kd=JSON.stringify({v:1,prof:{onb:true,who:'m'},log:[],preg});
            localStorage.setItem('hayz-tour','1');
            localStorage.setItem('hayz-kd-v1',kd);
            window.raw=scenario==='truncated'?'{"sessions":':'{"sessions":null}';
            localStorage.setItem('hayz-preg-v1',raw);
            const session={weight:[{kg:56,t:Date.now()-86400000}],from,basis:'lmp'};
            const id=scenario==='unmatched'?'pg_other':'pg_test';
            window.original=JSON.stringify({sessions:{[id]:session}});
            window.mem={'hayz-kd-v1':kd,'hayz-preg-v1':original};
            if(scenario==='quota'){
              const set=Storage.prototype.setItem;
              Storage.prototype.setItem=function(k,v){
                if(k.includes('-corrupt-')) throw Error('quota');
                return set.call(this,k,v);
              };
            }
            if(scenario!=='web') window.Capacitor={isNativePlatform:()=>true,Plugins:{
              Filesystem:{writeFile:async({data})=>{window.payload=data;return {uri:'mock'}}},
              Share:{share:async()=>{}},
              Preferences:{keys:async()=>({keys:Object.keys(mem)}),
                get:async({key})=>({value:mem[key]??null}),set:async({key,value})=>{mem[key]=value},
                remove:async({key})=>{delete mem[key]}}
            }};
          }
        }""" % json.dumps(case))
        p.goto(html.resolve().as_uri()+'#bosh')
        if case!='web':
            p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
        p.click('#opening')
        p.click('#hPgTile')
        p.click('[data-tool=weight]')
        if case!='quota':
            assert p.evaluate("Object.keys(localStorage).some(k=>k.includes('-corrupt-')&&localStorage[k]===raw)")
        assert p.evaluate("!Object.keys(mem).some(k=>k.includes('-corrupt-'))")
        if case in ('null','truncated'):
            expect(p.locator('#wtKg')).to_have_value('56')
            p.fill('#wtKg','57')
            p.click('#wtAdd')
            p.evaluate('TuhrPrefs.flush()')
            p.click('#tuhrSheet .shx')
            p.evaluate("location.hash='#sozlama/xavfsizlik'")
            p.click('#tzExp')
            p.wait_for_function('!!window.payload')
            saved = p.evaluate("mem['hayz-preg-v1']")
            assert saved==p.evaluate("JSON.parse(payload).data['hayz-preg-v1']")
            assert [x['kg'] for x in json.loads(saved)['sessions']['pg_test']['weight']]==[56,57]
            assert '-corrupt-' not in p.evaluate('payload')
            p.click('#smMore summary')
            with p.expect_navigation():
                p.click('#smCalendarWipe')
            assert p.evaluate("!Object.keys(localStorage).some(k=>k.includes('-corrupt-'))")
        else:
            expect(p.locator('#tuhrSheet')).to_contain_text('бўлмади')
            assert p.locator('#wtAdd').count()==0
            assert p.evaluate("localStorage['hayz-preg-v1']===raw&&mem['hayz-preg-v1']===original")
        p.close()
    assert not errors,errors
    browser.close()
    print('OK corrupted pregnancy snapshots, local archive, protected conflicts and wipe')
