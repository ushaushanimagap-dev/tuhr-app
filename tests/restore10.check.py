"""Verify JSON import rollback even if a phone write silently drops the old record."""
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'index.html'
main = 'hayz-kd-v1'
test = 'hayz-test-v1'
backup = main + '-bak'
original = json.dumps(dict(v=1, prof=dict(onb=True, ism='Old'), log=[]))
other = json.dumps(dict(v=1, prof=dict(onb=True, ism='New'), log=[]))
seed = {main: original, backup: original, test: '{"1-0":true}', 'hayz-tour': '1'}
payload = json.dumps(dict(app='tuhr', v=1, data={main: other, test: '{"1-0":false}'}))

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for scenario in ('once', 'persistent', 'normal'):
        p = browser.new_page(offline=True, reduced_motion='reduce')
        p.set_default_timeout(5000)
        p.on('dialog', lambda dialog: dialog.accept())
        p.on('pageerror', lambda error: errors.append(str(error)))
        p.add_init_script("""{
          const [scenario,seed] = %s;
          if (!sessionStorage.phone) {
            for (const [key,value] of Object.entries(seed)) localStorage.setItem(key,value);
            sessionStorage.phone=JSON.stringify(seed);
          }
          window.phone=JSON.parse(sessionStorage.phone);
          const save=()=>sessionStorage.phone=JSON.stringify(phone);
          let undo=false, skipped=false;
          window.Capacitor={isNativePlatform:()=>true,Plugins:{Preferences:{
            keys:async()=>({keys:Object.keys(phone)}),
            get:async({key})=>({value:phone[key]??null}),
            remove:async({key})=>{delete phone[key];save()},
            set:async({key,value})=>{
              if(undo && key==='hayz-kd-v1' &&
                  (scenario==='persistent'||(scenario==='once'&&!skipped))){
                skipped=true;
                return;
              }
              phone[key]=value; save();
              if(key==='hayz-test-v1'&&!undo){
                undo=true;
                throw Error('phone interrupted after write');
              }
            }
          }}};
        }""" % json.dumps([scenario, seed]))
        p.goto(html.resolve().as_uri() + '#sozlama/xavfsizlik')
        p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
        p.click('#opening')
        p.set_input_files('#tzImp', dict(name='test.json', mimeType='application/json', buffer=payload.encode()))
        expect(p.locator('#tzMsg.bad')).to_contain_text('қисман' if scenario == 'persistent' else 'Амал бажарилмади')
        assert not p.evaluate('document.body.inert')
        for i in range(2):
            if i:
                p.reload()
                p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
            for key in [main, backup, test]:
                assert p.evaluate('k=>localStorage.getItem(k)', key) == seed[key], (scenario, i, key)
                expected = other if scenario == 'persistent' and key == main else seed[key]
                assert p.evaluate('k=>phone[k]', key) == expected, (scenario, i, key)
        p.close()
    assert not errors, errors
    browser.close()
    print('OK JSON import rollback verified before and after reload, persistent failure disclosed')
