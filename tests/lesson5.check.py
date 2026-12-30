"""Search above the fold, chapter return and web service availability."""
import sys, os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page = browser.new_page(viewport={'width':360,'height':720},offline=True,reduced_motion='reduce')
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""localStorage.setItem('hayz-script','lat');
        localStorage.setItem('hayz-tour','1');
        localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}));""")
    page.goto(html.resolve().as_uri()+'#savol')
    page.click('#opening')
    expect(page.locator('#svsend')).to_be_disabled()
    expect(page.locator('#svstat')).to_be_in_viewport()
    page.click('#svRead')
    q = page.locator('#tq')
    expect(q).to_be_in_viewport()
    assert q.bounding_box()['y']+q.bounding_box()['height']<page.locator('#bnav').bounding_box()['y']
    expect(page.locator('#srcCard-t')).to_have_count(1)
    q.fill('hayz')
    chapter = page.locator('#chl .ch').nth(6)
    chapter.click()
    page.wait_for_function("location.hash.startsWith('#talim/') && !document.querySelector('#tq')")
    page.click('#hBack')
    expect(q).to_have_value('hayz')
    expect(chapter).to_be_focused()
    expect(chapter).to_be_in_viewport()
    assert page.evaluate('scrollY>0')
    page.add_init_script("window.claude={use:async()=>async()=>({text:'Demo'})}")
    page.goto(html.resolve().as_uri()+'#savol')
    page.reload()
    page.click('#opening')
    expect(page.locator('#svsend')).to_be_enabled()
    expect(page.locator('#svstat')).to_be_hidden()
    assert not errors,errors
    browser.close()
    print('OK web status, lesson search and return focus')
