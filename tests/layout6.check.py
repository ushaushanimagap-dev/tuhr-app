"""Narrow lesson results leave the full text width available in both scripts."""
from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for script in ['lat','cyr']:
        page=b.new_page(viewport={'width':320,'height':640},offline=True,reduced_motion='reduce',is_mobile=True,has_touch=True)
        page.set_default_timeout(5000)
        page.add_init_script("""localStorage.setItem('hayz-script','%s');
            localStorage.setItem('hayz-tour','1');
            localStorage.setItem('hayz-fs','xl');
            localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}));""" % script)
        page.goto(html.resolve().as_uri()+'#talim')
        page.click('#opening')
        box=page.locator('#tq')
        expect(box).to_be_in_viewport()
        page.evaluate('document.fonts.ready')
        assert box.evaluate("""el=>{
            const s=getComputedStyle(el), ctx=document.createElement('canvas').getContext('2d');
            ctx.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;
            return ctx.measureText(el.placeholder).width<=el.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight);
        }""")
        box.fill('hayz')
        chapter=page.locator('#chl [data-sec="fasl3"]')
        expect(chapter.locator('.snip')).to_be_visible()
        for width in [320,360,390,760]:
            page.set_viewport_size({'width':width,'height':640})
            assert chapter.evaluate("""el=>{
                const r=el.getBoundingClientRect(), t=el.querySelector('.snip').getBoundingClientRect();
                return t.width>=r.width*.9 && r.height<400 && document.documentElement.scrollWidth<=innerWidth;
            }"""),(script,width,chapter.bounding_box())
        page.close()
    b.close()
    print('OK XL lesson previews and search placeholder in both scripts')
