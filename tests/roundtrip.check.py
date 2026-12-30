"""Create, transfer, edit and re-export synthetic history with mixed ISO timestamps."""
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
key = 'hayz-kd-v1'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    def open_app():
        page = browser.new_page(offline=True, timezone_id='Asia/Tashkent', reduced_motion='reduce',
                                viewport={'width':360,'height':740})
        page.set_default_timeout(6000)
        page.clock.set_fixed_time(datetime.fromisoformat('2026-06-30T12:00:00+05:00'))
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('dialog', lambda d:d.accept())
        page.add_init_script("""if(!localStorage['hayz-kd-v1']){
          localStorage.setItem('hayz-tour','1');
          localStorage.setItem('hayz-prgeo','{"lat":10,"lng":12}');
          localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,who:'o',hol:'o',H:5,T:25},log:[]}));
        }""")
        page.goto(html.resolve().as_uri()+'#kundalik')
        page.click('#opening')
        return page

    def export(page):
        page.evaluate("location.hash='#sozlama/xavfsizlik'")
        with page.expect_download() as dl:
            page.click('#tzExp')
        data = json.loads(dl.value.path().read_text(encoding='utf8'))
        assert 'hayz-prgeo' not in data['data']
        return data

    p = open_app()
    p.click('#kdMan summary')
    for field,value in [('kdMa','2026-05-01T11:00'),('kdMb','2026-05-06T11:00')]:
        p.locator('#'+field).evaluate('(el,v)=>el.value=v',value)
    p.click('#kdMadd')
    p.evaluate("location.hash='#kundalik/qayd'")
    p.select_option('#qdM','orta')
    note = "Sinov & <yozuv> — қайд"
    p.fill('#qdT',note)
    p.click('#qdAdd')
    expect(p.locator('#p-kundalik .loglist')).to_contain_text(note)
    p.evaluate("location.hash='#kundalik/nifos'")
    p.click('details:has(#kdBat) > summary')
    p.locator('#kdBat').evaluate("el=>el.value='2025-06-01T10:00'")
    p.click('#kdBadd')
    payload = export(p)
    snapshot = json.loads(payload['data'][key])
    assert len(snapshot['log'])==len(snapshot['notes'])==len(snapshot['births'])==1
    p.close()

    q = open_app()
    q.evaluate("location.hash='#sozlama/xavfsizlik'")
    def import_data():
        payload['data'][key]=json.dumps(snapshot)
        q.set_input_files('#tzImp',dict(name='test.json',mimeType='application/json',buffer=json.dumps(payload).encode()))
    before = q.evaluate("localStorage['hayz-kd-v1']")
    snapshot['notes'][0]['d']='2026-02-29'
    import_data()
    expect(q.locator('#tzMsg.bad')).to_be_visible()
    assert q.evaluate("localStorage['hayz-kd-v1']")==before
    snapshot['notes'][0]['d']='2026-06-30'
    # Legacy valid ISO records may use UTC or include seconds.
    entry=snapshot['log'][0]
    entry.update(a='2026-05-01T06:00:45.100Z',b='2026-05-06T11:00:45.100')
    with q.expect_navigation():
        import_data()
    q.click('#opening')
    q.evaluate("location.hash='#kundalik/tarix'")
    q.click('[data-edit]')
    assert q.locator('#keA').evaluate('el=>el.value')=='2026-05-01T11:00'
    q.fill('#keAge','28')
    q.click('#keS')
    restored = json.loads(export(q)['data'][key])
    assert restored['notes']==snapshot['notes'] and restored['births']==snapshot['births']
    result=restored['log'][0]
    assert result['ageAtEntry']==28
    assert (result['a'],result['b'])==(entry['a'],entry['b']),result
    q.evaluate("location.hash='#kundalik/tarix'")
    q.click('[data-edit]')
    q.locator('#keB').evaluate("el=>el.value='2026-05-06T12:30'")
    q.click('#keS')
    updated = json.loads(export(q)['data'][key])['log'][0]
    assert updated['a']==entry['a'] and updated['b']=='2026-05-06T12:30'
    assert not errors,errors
    browser.close()
    print('OK event, birth, note, invalid date rejected and exact imported timestamps preserved')
