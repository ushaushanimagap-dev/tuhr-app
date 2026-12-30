"""Bottom navigation scales with text preferences without clipping words."""
from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for script,guest in [('lat',False),('cyr',False),('lat',True)]:
        pg=browser.new_page(viewport={'width':320,'height':640},is_mobile=True,has_touch=True,offline=True,reduced_motion='reduce')
        pg.set_default_timeout(5000)
        pg.add_init_script("""localStorage.setItem('hayz-tour','1');localStorage.setItem('hayz-script','%s');
          localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:%s,who:'o',hol:'o',H:5,T:25},log:[]}));"""%(script,str(guest).lower()))
        pg.goto(html.resolve().as_uri()+'#talim')
        pg.click('#opening')
        tabs=pg.locator('#bnav button')
        expect(tabs).to_have_count(3 if guest else 4)
        pg.evaluate('document.fonts.ready')
        for width in [320,360,390,480,760]:
            pg.set_viewport_size({'width':width,'height':640})
            sizes=[]
            for size in ['s','m','l','xl']:
                pg.evaluate('s=>document.documentElement.dataset.fs=s',size)
                stats=tabs.evaluate_all(r"""tabs=>tabs.map(b=>{
                    const r=b.getBoundingClientRect(),range=document.createRange();
                    const words=[...b.childNodes].filter(n=>n.nodeType===3).every(n=>
                      [...n.textContent.matchAll(/\S+/g)].every(m=>{
                        range.setStart(n,m.index);range.setEnd(n,m.index+m[0].length);
                        const w=range.getBoundingClientRect();
                        return range.getClientRects().length===1 && w.left>=r.left-1 && w.right<=r.right+1 && w.bottom<=innerHeight;
                      }));
                    return [parseFloat(getComputedStyle(b).fontSize),b.innerText,words,r.height>=44&&r.bottom<=innerHeight+1&&r.left>=0&&r.right<=innerWidth+1];
                })""")
                assert all(words and fits for _,_,words,fits in stats),(script,width,size,stats)
                sizes.append(stats[0][0])
            assert all(a<b for a,b in zip(sizes,sizes[1:])),sizes
        pg.set_viewport_size({'width':320,'height':640})
        pg.click('#bnav [data-b=calc]')
        expect(pg.locator('#p-calc')).to_be_visible()
        pg.close()
    browser.close()
    print('OK navigation scale and word fit in both scripts, guest and diary modes')
