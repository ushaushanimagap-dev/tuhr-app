"""Check focus after tab re-render and readable start/end times in the calculator."""
from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page = browser.new_page(viewport={'width':360,'height':740}, reduced_motion='reduce')
    page.set_default_timeout(4000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(html.resolve().as_uri()+'#kundalik')
    page.evaluate("""()=>{
        localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,who:'o',hol:'o',H:6,T:24,N:32},log:[]}));
        localStorage.setItem('hayz-tour','1');
        localStorage.setItem('hayz-script','lat');
        localStorage.setItem('hayz-fs','xl');
    }""")
    page.reload()
    page.click('#opening')
    tabs = page.locator('#p-kundalik > .snav button')
    expect(tabs).to_have_count(4)
    assert tabs.evaluate_all('els=>els.every(el=>el.getBoundingClientRect().right<=innerWidth)')
    tabs.first.focus()
    for key,i in [('ArrowRight',1),('End',3),('ArrowRight',0)]:
        page.keyboard.press(key)
        expect(tabs.nth(i)).to_be_focused()
        expect(tabs.nth(i)).to_have_attribute('aria-selected','true')
    page.keyboard.press('Tab')
    page.keyboard.press('Enter')
    expect(tabs.nth(1)).to_be_focused()
    expect(tabs.nth(1)).to_have_attribute('aria-selected','true')
    page.evaluate("location.hash='#calc'")
    fields = page.locator('#p-calc .qrow input.uzdt-dt')
    expect(fields.first).to_be_visible()
    for size in ['s','m','l','xl']:
        page.evaluate("size=>document.documentElement.dataset.fs=size", size)
        for width in [320,360,481,768,1280]:
            page.set_viewport_size({'width':width, 'height':740})
            sizes = fields.evaluate_all("""els=>els.map(el=>{
                const s=getComputedStyle(el), ctx=document.createElement('canvas').getContext('2d');
                ctx.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;
                const visible=el.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight);
                const text=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').get.call(el);
                return [text,ctx.measureText(text).width,visible];
            })""")
            assert all(':' in t and w<=available for t,w,available in sizes),(size,width,sizes)
    assert not errors, errors
    browser.close()
    print('OK tab navigation, keyboard focus and interval date/time at five widths')
