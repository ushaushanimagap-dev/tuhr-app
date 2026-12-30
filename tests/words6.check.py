"""Compare Uzbek search spellings in chapters, snippets and glossary."""
from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for script in ('lat','cyr'):
        page = browser.new_page(viewport={'width':360,'height':720},offline=True,reduced_motion='reduce')
        page.set_default_timeout(4500)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.add_init_script("""localStorage.setItem('hayz-script','%s');
            localStorage.setItem('hayz-tour','1');
            localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}))"""%script)
        page.goto(html.resolve().as_uri()+'#talim')
        page.click('#opening')
        for section,field,results,n in [('talim','#tq','#chl .ch',6),('lugat','#q','#lug button[data-go]',1)]:
            page.evaluate('name=>location.hash=name',section)
            page.wait_for_selector(field)
            def search(text):
                page.fill(field,text)
                return page.locator(results).evaluate_all("""els=>els.map(el=>[el.dataset.sec||el.dataset.go,
                    (el.closest('.row')||el).textContent])""")
            fasting = search('рўза')
            assert len(fasting)==n
            bath = search('ғусл')
            assert bath
            for ap in "ʻʼ’'`‘´ʹ":
                assert search('RO'+ap+'ZA')==fasting,(section,script,ap)
                assert search('g'+ap+'usl')==bath,(section,script,ap)
            assert search('hayz')==search('ҳайз')
            if section=='talim':
                search('roʻza')
                assert page.locator('#chl .snip mark').count()>0
                page.click('#tlug')
                assert page.input_value('#q')=='roʻza'
        assert not errors,errors
        page.close()
    browser.close()
    print('OK chapter and glossary search, snippets and eight apostrophes')
