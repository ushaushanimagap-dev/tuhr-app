"""Compare chapter and glossary matches for Uzbek initial e and ye in both scripts."""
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
        page.on('pageerror', lambda e:errors.append(str(e)))
        page.add_init_script("""localStorage.setItem('hayz-script','%s');
          localStorage.setItem('hayz-tour','1');
          localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}))""" % script)
        page.goto(html.resolve().as_uri()+'#talim')
        page.click('#opening')
        for section,field,selector in [('talim','#tq','#chl .ch'),('lugat','#q','#lug button[data-go]')]:
            page.evaluate('route=>location.hash=route',section)
            page.wait_for_selector(field)
            def hits(term):
                page.fill(field,term)
                return page.locator(selector).evaluate_all("""els=>els.map(el=>[el.dataset.sec||el.dataset.go,
                    (el.closest('.row')||el).textContent])""")
            for lat,cyr,n in [('yetti','етти',4),('emas','эмас',7),('ehtimol','эҳтимол',2),
                              ('erkak','эркак',1),('erta','эрта',1),('ehtiyot','эҳтиёт',1),
                              ('ayol','аёл',10),('yoʻl','йўл',4),('ro‘za','рўза',6)]:
                result=hits(cyr)
                if section=='talim':
                    assert len(result)==n,(lat,len(result))
                if section=='lugat' and lat=='emas':
                    assert len(result)==1
                assert hits(lat.upper())==result,(script,section,lat)
            if section=='talim':
                hits('yetti')
                assert page.locator('#chl .snip mark').first.inner_text().lower() in ('yetti','етти')
            else:
                hits('')
                names=page.locator('#lug dt').all_inner_texts()
                assert len(names)==45
                for name in names:
                    hits(name)
                    assert name in page.locator('#lug dt').all_inner_texts(),name
        assert not errors,errors
        page.close()
    browser.close()
    print('OK e/ye, chapter snippets and all glossary headings in both scripts')
