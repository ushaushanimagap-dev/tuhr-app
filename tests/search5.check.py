"""Native offline questions must match both Uzbek scripts, regardless of UI language."""
from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for script in ('lat', 'cyr'):
        errors = []
        page = browser.new_page(viewport={'width':360,'height':740}, offline=True, reduced_motion='reduce')
        page.set_default_timeout(4500)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.add_init_script("""window.Capacitor={isNativePlatform:()=>true,Plugins:{}};
            localStorage.setItem('hayz-script','%s');
            localStorage.setItem('hayz-tour','1');
            localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}));
        """ % script)
        page.goto(html.resolve().as_uri()+'#savol')
        page.click('#opening')
        field = page.locator('#oqQ')
        results = page.locator('#oqL details')
        def search(query):
            field.fill(query)
            return results.all_text_contents()
        initial = search('')
        assert len(initial) == 47
        for lat, cyr, count in [('poklik','поклик',14),('nifos','нифос',11),('odat','одат',13)]:
            hits = search(lat)
            assert len(hits)==count and hits==search(cyr), (lat, len(hits))
            assert set(hits).issubset(initial)
            assert results.locator('mark').first.text_content().lower().find(lat if script=='lat' else cyr)>=0
        ghusl = search('ғусл')
        assert ghusl
        for mark in "ʻʼ’'`‘":
            assert search('G'+mark+'USL') == ghusl
        assert search('hayz поклик') == search('ҳайз poklik') != []
        assert not search('zzzzzz') and search('') == initial
        assert not errors,errors
        page.close()
    browser.close()
    print('OK offline Q&A search in both scripts, mixed words and apostrophes')
