"""Legacy export correction preserves the diary. Guest navigation updates immediately."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as p:
    browser = p.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    pg = browser.new_page(viewport={'width':360,'height':720},reduced_motion='reduce')
    pg.set_default_timeout(5000)
    errors = []
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.on('dialog',lambda d:d.accept())
    pg.goto(html.resolve().as_uri()+'#sozlama/xavfsizlik')
    seed = dict(v=1,prof=dict(onb=True,who='m',hol='m',H=2,ism='Demo'),
                notes=[dict(id='entry',d='2025-01-01',t='test')],log=[])
    pg.evaluate("""seed=>{
        localStorage.setItem('hayz-kd-v1',JSON.stringify(seed));
        localStorage.setItem('hayz-tour','1');
        localStorage.setItem('hayz-script','lat');
    }""",seed)
    pg.reload()
    pg.click('#opening')
    pg.click('#tzExp')
    expect(pg.locator('#tzMsg')).to_contain_text('Hayz odati')
    expect(pg.locator('#tzMsg')).to_contain_text('3–10')
    pg.evaluate("location.hash='#sozlama/odat'")
    pg.fill('#kdH','5')
    pg.locator('#kdH').press('Tab')
    pg.evaluate("location.hash='#sozlama/xavfsizlik'")
    with pg.expect_download() as download:
        pg.click('#tzExp')
    data = json.loads(download.value.path().read_text(encoding='utf-8-sig'))['data']
    diary = json.loads(data['hayz-kd-v1'])
    assert diary['notes']==seed['notes'] and diary['prof']['H']==5 and diary['prof']['who']=='m'
    pg.evaluate("location.hash='#sozlama'")
    expect(pg.locator('#guestHint')).to_be_visible()
    links = [pg.locator('#smMenu [data-sgo='+key+']') for key in ['namoz','odat']]
    for link in links:
        expect(link).to_be_visible()
    pg.click('#profGuest')
    expect(pg.locator('#profReg')).to_be_visible()
    for link in links:
        expect(link).to_be_hidden()
    assert pg.evaluate("JSON.parse(localStorage.getItem('hayz-kd-v1')).notes")==seed['notes']
    assert not errors,errors
    browser.close()
    print('OK legacy export, history and guest menu')
