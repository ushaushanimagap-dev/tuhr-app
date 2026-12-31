"""Only replay a pending write against the exact untouched phone snapshot."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for scenario in ('empty','absent','firstSession','truncated','changed','wholeDeletion'):
        p = browser.new_page(offline=True,reduced_motion='reduce')
        p.set_default_timeout(5000)
        p.on('dialog',lambda d:d.accept())
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script("""{
          const sc=%s, key='hayz-preg-v1', day=86400000;
          if(!sessionStorage.mem){
            const from=new Date(Date.now()-110*day).toISOString().slice(0,10);
            const kd=JSON.stringify({v:1,prof:{onb:true,who:'m'},log:[],preg:{on:true,basis:'lmp',from,trackingId:'pg_test'}});
            const slot={from,basis:'lmp',weight:[]};
            if(sc==='absent') delete slot.weight;
            if(sc==='truncated') slot.weight.push({kg:55,t:Date.now()-2*day},{kg:56,t:Date.now()-day});
            localStorage.setItem('hayz-tour','1');
            localStorage.setItem('hayz-kd-v1',kd);
            const phone={'hayz-kd-v1':kd};
            if(sc!=='firstSession'){
              localStorage.setItem(key,JSON.stringify({sessions:{pg_test:slot}}));
              if(sc==='truncated') slot.weight.pop();
              phone[key]=JSON.stringify({sessions:{pg_test:slot}});
            }
            sessionStorage.mem=JSON.stringify(phone);
          }
          window.mem=JSON.parse(sessionStorage.mem);
          window.Capacitor={isNativePlatform:()=>true,Plugins:{
            Preferences:{keys:async()=>({keys:Object.keys(mem)}),
              get:async({key})=>({value:mem[key]??null}),
              set:async({key:k,value})=>{
                if(k===key&&sc!=='truncated'&&!sessionStorage.failed){
                  sessionStorage.failed='1'; throw Error('disk');
                }
                mem[k]=value;sessionStorage.mem=JSON.stringify(mem);
              },remove:async({key})=>{delete mem[key];sessionStorage.mem=JSON.stringify(mem)}}
          }};
        }""" % json.dumps(scenario))
        # Keep Web Storage on the same secure origin across WebView reloads.
        # Fulfil the document locally, retaining offline mode and the exact bundle.
        p.route('https://tuhr.test/', lambda route: route.fulfill(
            body=html.read_bytes(), content_type='text/html; charset=utf-8'))
        p.goto('https://tuhr.test/#bosh')
        p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
        if scenario!='truncated':
            p.click('#opening')
            p.click('#hPgTile')
            p.click('[data-tool=weight]')
            p.fill('#wtKg','57')
            p.click('#wtAdd')
            p.evaluate('TuhrPrefs.flush()')
            assert p.evaluate("sessionStorage.failed")=='1'
            if scenario=='changed':
                p.evaluate("""()=>{
                  const k='hayz-preg-v1', o=JSON.parse(mem[k]);
                  o.sessions.pg_test.weight.push({kg:62,t:Date.now()-2000});
                  mem[k]=JSON.stringify(o); sessionStorage.mem=JSON.stringify(mem);
                }""")
            if scenario=='wholeDeletion':
                p.evaluate("()=>{delete mem['hayz-preg-v1'];sessionStorage.mem=JSON.stringify(mem)}")
        initial=p.evaluate("mem['hayz-preg-v1']??null")
        local=p.evaluate("localStorage.getItem('hayz-preg-v1')")
        for _ in range(2):
            p.reload()
            p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
            saved=p.evaluate("mem['hayz-preg-v1']??null")
            restored=p.evaluate("localStorage.getItem('hayz-preg-v1')")
            assert restored==local, (scenario, _, local, restored, p.evaluate(
                "[!!sessionStorage.mem, !!TuhrPrefs.trackingWarning, !!localStorage['hayz-kd-v1-track-retry']]"))
            blocked=p.evaluate('!!TuhrPrefs.trackingWarning')
            if scenario in ('truncated','changed','wholeDeletion'):
                assert saved==initial and blocked,(scenario,saved,blocked)
            else:
                assert not blocked and saved==local,(scenario,saved,blocked)
                assert json.loads(saved)['sessions']['pg_test']['weight'][0]['kg']==57
        print('OK',scenario)
        p.close()
    browser.close()
    assert not errors,errors
