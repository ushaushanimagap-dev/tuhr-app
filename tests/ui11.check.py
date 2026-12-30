"""XL lesson jump, visible storage warning, retry and keyboard continuity."""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as w:
    browser = w.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for width,height in [(320,640),(640,320),(360,760)]:
        p = browser.new_page(viewport={"width":width,"height":height},offline=True,
                             is_mobile=True,has_touch=True,reduced_motion="reduce")
        p.set_default_timeout(5000)
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.add_init_script("""
          localStorage.setItem('hayz-fs','xl');
          localStorage.setItem('hayz-script','lat');
          localStorage.setItem('hayz-tour','1');
          localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}));
          const write=Storage.prototype.setItem;
          Storage.prototype.setItem=function(k,v){
            if(k==='hayz-test-v1'&&!window.works)throw new DOMException('full','QuotaExceededError');
            return write.call(this,k,v);
          };
        """)
        p.goto(html.resolve().as_uri()+'#talim/fasl3')
        p.tap('#opening')
        p.tap('[data-j=test]')
        def visible(selector):
            el=p.locator(selector)
            expect(el).to_be_visible()
            result=el.evaluate("""el=>{
              const r=el.getBoundingClientRect(),x=r.left+r.width/2;
              const seen=[r.top+2,r.bottom-2].map(y=>el.contains(document.elementFromPoint(x,y)));
              return [seen.every(Boolean),r.top,r.bottom,document.querySelector('.jbar').getBoundingClientRect().bottom];
            }""")
            assert result[0],(width,selector,result)
        visible('#j-test .label')
        option=p.locator('#tests .q').nth(1).locator('.opt').last
        option.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
        option.tap()
        for attempt in range(2):
            visible('#answerWarning p')
            visible('#answerWarning button')
            if attempt:
                p.evaluate('window.works=true')
            p.tap('#answerWarning button')
        expect(p.locator('#answerWarning')).to_have_count(0)
        third=p.locator('#tests .q').nth(2)
        expect(third.locator('.qt')).to_be_focused()
        visible('#tests .q[data-q="2"] .qt')
        p.keyboard.press('Tab')
        expect(third.locator('.opt').first).to_be_focused()
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        print(width,height,'OK')
        p.close()
    browser.close()
    assert not errors,errors
