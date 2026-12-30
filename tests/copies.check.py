"""Export two distinct histories, cancel, recheck identity, restore only the selected copy."""
from pathlib import Path
import json
import os
import sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    b = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for choice in ('local','phone'):
        p = b.new_page(offline=True, reduced_motion='reduce', viewport={'width':320,'height':640})
        p.set_default_timeout(6000)
        p.on('pageerror',lambda e: errors.append(str(e)))
        accept = False
        p.on('dialog',lambda d: d.accept() if accept else d.dismiss())
        p.add_init_script("""{
          const key='hayz-preg-v1', main='hayz-kd-v1', stamp=Date.now()-86400000;
          const from=new Date(stamp-70*86400000).toISOString().slice(0,10);
          const slot=kg=>JSON.stringify({sessions:{pg_first:{from,basis:'lmp',weight:[{t:stamp,kg}]}}});
          if(!sessionStorage.db){
            const kd=JSON.stringify({v:1,prof:{onb:true,who:'m',ism:'Sample'},log:[],preg:{on:true,from,basis:'lmp',trackingId:'pg_first'}});
            Object.assign(localStorage,{[main]:kd,[key]:slot(57),'hayz-tour':'1','hayz-prgeo':'private',
              'hayz-script':'lat','hayz-kd-v1-track-retry':'stale'});
            sessionStorage.db=JSON.stringify({[main]:kd,[key]:slot(56)});
          }
          window.db=JSON.parse(sessionStorage.db);
          window.files=[];
          const save=()=>sessionStorage.db=JSON.stringify(db);
          window.Capacitor={isNativePlatform:()=>true,Plugins:{
            Preferences:{keys:async()=>({keys:Object.keys(db)}),get:async({key})=>({value:db[key]??null}),
              set:async({key,value})=>{db[key]=value;save()},remove:async({key})=>{delete db[key];save()}},
            Filesystem:{writeFile:async({path,data})=>{files.push({path,data});return {uri:'mock'}},deleteFile:async({path})=>{window.removed=path}},
            Share:{share:async()=>{if(window.cancelShare) throw Error('Share canceled')}}
          }};
        }""")
        p.goto(html.resolve().as_uri()+'#sozlama/xavfsizlik')
        p.click('#opening')
        local = p.locator('[data-copy=local]')
        phone = p.locator('[data-copy=phone]')
        expect(local).to_be_visible()
        before = p.evaluate("[localStorage['hayz-preg-v1'],db['hayz-preg-v1']]")
        local.click()
        assert not p.evaluate('files.length')
        accept = True
        local.click()
        p.wait_for_function('files.length===1')
        phone.click()
        p.wait_for_function('files.length===2')
        files = p.evaluate('files')
        assert files[0]['path']!=files[1]['path']
        for i,f in enumerate(files):
            data=json.loads(f['data'])['data']
            assert data['hayz-preg-v1']==before[i]
            assert not set(data).intersection(['hayz-pin','hayz-kd-v1-track-retry','hayz-prgeo'])
        assert before==p.evaluate("[localStorage['hayz-preg-v1'],db['hayz-preg-v1']]")
        p.evaluate('window.cancelShare=true')
        phone.click()
        p.wait_for_function('window.removed===files[1].path')
        p.evaluate("db['hayz-kd-v1']='other'")
        phone.click()
        expect(p.locator('#tzCopyStatus')).to_contain_text('tekshirib')
        assert p.evaluate('files.length')==3
        p.evaluate("db['hayz-kd-v1']=localStorage['hayz-kd-v1']")
        i=int(choice=='phone')
        with p.expect_navigation():
            p.set_input_files('#tzImp',dict(name=files[i]['path'],mimeType='application/json',buffer=files[i]['data'].encode()))
        p.wait_for_function('window.TuhrPrefs&&!TuhrPrefs.pending')
        assert not p.evaluate('TuhrPrefs.trackingWarning')
        assert p.evaluate("[localStorage['hayz-preg-v1'],db['hayz-preg-v1']]")==[before[i]]*2
        expect(p.locator('#tzCopies')).to_be_hidden()
        p.close()
        print('OK',choice)
    b.close()
    assert not errors, errors
