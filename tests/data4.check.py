"""Exercise stale exports and simulated share/notification failures."""
from pathlib import Path
import json, os, sys
from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors=[]
    for native in (False,True):
        pg=b.new_page(viewport={'width':360,'height':740},reduced_motion='reduce',offline=True)
        pg.set_default_timeout(5000)
        pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.on('dialog',lambda d:d.accept())
        pg.add_init_script("""
          localStorage.setItem('hayz-tour','1');
          localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,hol:'o',who:'o',H:5,T:25,N:30},log:[]}));
        """)
        if native:
            pg.add_init_script("""
              window.shareError='Share canceled';
              window.Capacitor={isNativePlatform:()=>true, Plugins:{
                Filesystem:{
                  writeFile:async({path})=>{window.cached=path; return {uri:'cache://test'};},
                  deleteFile:async({path,directory})=>{
                    if(window.noCleanup||directory!=='CACHE'||path!==window.cached) throw Error('cleanup');
                    window.cached=null;
                  }},
                Share:{share:async()=>{if(window.shareError) throw Error(window.shareError)}},
                LocalNotifications:{registerActionTypes(){},addListener(){},
                  requestPermissions:async()=>({display:'granted'}),
                  cancel:async()=>{if(window.blockCancel) throw Error('cancel failed')},
                  schedule:async({notifications})=>{
                    window.scheduleId=notifications[0].id;
                    if(!window.allowSchedule) throw Error('failed');
                  }}
              }};
            """)
        pg.goto(html.resolve().as_uri()+'#sozlama/odat')
        pg.click('#opening')
        if not native:
            pg.evaluate("""()=>{
              const set=Storage.prototype.setItem;
              Storage.prototype.setItem=function(k,v){
                if(k==='hayz-kd-v1') throw new DOMException('Full','QuotaExceededError');
                set.call(this,k,v);
              };
            }""")
            pg.fill('#kdH','7')
            pg.locator('#kdH').press('Tab')
            expect(pg.locator('#kdSetOdat [role=alert]')).to_be_visible()
            assert pg.evaluate("JSON.parse(localStorage.getItem('hayz-kd-v1')).prof.H")==5
        pg.evaluate("location.hash='#sozlama/xavfsizlik'")
        msg=pg.locator('#tzMsg')
        if not native:
            with pg.expect_download() as d:
                pg.click('#tzExp')
            data=json.loads(d.value.path().read_text(encoding='utf-8-sig'))['data']
            assert json.loads(data['hayz-kd-v1'])['prof']['H']==7
        else:
            for error,expected in [('Share canceled','Бекор қилинди'),('failed','улашиб бўлмади'),('','Захира улашилди')]:
                pg.evaluate('s=>window.shareError=s',error)
                pg.click('#tzExp')
                expect(msg).to_contain_text(expected)
                assert pg.evaluate('!!window.cached')==bool(not error)
            pg.evaluate("()=>{window.noCleanup=true;window.shareError='Share canceled'}")
            pg.click('#tzExp')
            expect(msg).to_contain_text('Вақтинчалик файлни ўчириб бўлмади')
            assert pg.evaluate('!!window.cached')
            pg.evaluate("()=>{window.TuhrInfo=()=>({next:Date.now()+86400000*3});location.hash='#sozlama/eslatma'}")
            warning=pg.locator('#tzSchedule')
            pg.click('[data-n="1"]')
            expect(warning).to_be_visible()
            assert pg.evaluate('window.scheduleId')==101
            expect(msg).to_be_hidden()
            pg.evaluate('window.allowSchedule=true')
            pg.click('[data-n="1"]')
            expect(msg).to_contain_text('режалаштирилди')
            expect(warning).to_be_hidden()
            pg.evaluate('window.blockCancel=true')
            pg.click('[data-n="0"]')
            expect(warning).to_be_visible()
            expect(msg).to_be_hidden()
            pg.evaluate('window.blockCancel=false')
            pg.click('[data-n="0"]')
            expect(msg).to_contain_text('ўчирилди')
        pg.close()
    assert not errors,errors
    b.close()
    print('OK latest unsaved diary, share cancellation and notification outcomes')
