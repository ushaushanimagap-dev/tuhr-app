"""Lesson search keeps the active filter visible and reversible."""
from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright, expect

html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for script in ['lat','cyr']:
        page=browser.new_page(viewport={'width':320,'height':640},offline=True,is_mobile=True,has_touch=True,reduced_motion='reduce')
        page.set_default_timeout(4500)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.add_init_script("""localStorage.setItem('hayz-script','%s');localStorage.setItem('hayz-fs','xl');
            localStorage.setItem('hayz-tour','1');localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}))"""%script)
        page.goto(html.resolve().as_uri()+'#talim')
        page.click('#opening')
        page.click('#tflt')
        buttons=page.locator('#tfp .tchips button')
        expect(buttons).to_have_count(5)
        page.evaluate('document.fonts.ready')
        assert buttons.evaluate_all("""els=>els.every(e=>{const r=e.getBoundingClientRect();
            return r.left>=0&&r.right<=innerWidth+1&&r.height>=44&&e.scrollWidth<=e.clientWidth+1})""")
        page.check('#tun')
        page.click('#tfp [data-f=qosh]')
        expect(page.locator('#tun')).not_to_be_checked()
        page.click('#tflt')
        expect(page.locator('#tselection')).to_have_text('Qoʻshimcha' if script=='lat' else 'Қўшимча')
        expect(page.locator('#textra .hcard:visible')).to_have_count(4)
        page.fill('#tq','misol')
        expect(page.locator('#textra .hcard:visible')).to_have_count(1)
        expect(page.locator('#textra [data-go="#misol"]')).to_be_visible()
        page.fill('#tq','hayz')
        expect(page.locator('#tcount')).to_contain_text('mos nom' if script=='lat' else 'мос ном')
        page.click('#treset')
        expect(page.locator('#tq')).to_have_value('hayz')
        expect(page.locator('#tactive')).to_be_hidden()
        expect(page.locator('#chl .ch')).to_have_count(10)
        expect(page.locator('#tflt')).to_have_attribute('aria-pressed','false')
        assert not errors,errors
        page.close()
    browser.close()
    print('OK wrapped filters, extra section search and reset with query retained')
