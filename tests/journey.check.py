"""Real first-run path with the introductory tour, short screens and XL text."""
import os
import sys
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for script in ['lat','cyr']:
        page = browser.new_page(viewport={'width':320,'height':640},offline=True,
                                is_mobile=True,has_touch=True,reduced_motion='reduce')
        page.set_default_timeout(5000)
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.add_init_script("""localStorage.setItem('hayz-fs','xl');
            localStorage.setItem('hayz-script','%s')""" % script)
        page.goto(html.resolve().as_uri()+'#bosh')
        page.tap('#opening')
        page.tap('#obReg')
        page.fill('#obI','Abdurahmonbek')
        page.tap('#obNext')
        page.check('[name=obH][value=o]')
        page.tap('#obDone')
        title = page.locator('#tourTitle')
        expect(title).to_be_focused()
        page.keyboard.press('Shift+Tab')
        expect(page.locator('#tuhrTour .tnext')).to_be_focused()
        page.keyboard.press('Tab')
        expect(page.locator('#tuhrTour .tskip')).to_be_focused()
        for width,height in [(320,640),(568,260),(640,320),(320,640)]:
            page.set_viewport_size({'width':width,'height':height})
            page.wait_for_timeout(460)
            bounds=page.locator('#tuhrTour .tt').evaluate("""el=>{
                const r=el.getBoundingClientRect(), t=el.querySelector('h3').getBoundingClientRect();
                return [r.top>=0,r.bottom<=innerHeight,t.top>=0,t.bottom<=innerHeight,
                        el.scrollWidth<=el.clientWidth,el.scrollTop===0];
            }""")
            assert all(bounds),(script,width,bounds)
            page.tap('#tuhrTour .tnext')
        expect(page.locator('#tuhrTour')).to_have_count(0)
        expect(page.locator('#hqStart')).to_be_visible()
        page.tap('#bnav [data-b=kundalik]')
        expect(page.locator('#p-kundalik')).to_be_visible()
        page.tap('#hProf')
        page.tap('#profEdit')
        expect(page.locator('#obI')).to_have_value('Abdurahmonbek')
        page.keyboard.press('Escape')
        page.tap('#bnav [data-b=bosh]')
        expect(page.locator('#hqStart')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.close()
        print(script, 'OK')
    browser.close()
    assert not errors, errors
