"""Habit fields must never save invalid values or display a stale calculation."""
from pathlib import Path
import os,sys,json
from playwright.sync_api import sync_playwright, expect
html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    pg=b.new_page(viewport={'width':375,'height':812},reduced_motion='reduce')
    pg.set_default_timeout(4500)
    errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.goto(html.resolve().as_uri()+'#sozlama/odat')
    seed=dict(v=1,prof=dict(onb=True,hol='o',who='o',H=6,T=24,N=30,gusl=20),log=[])
    pg.evaluate("data=>{localStorage.setItem('hayz-kd-v1',JSON.stringify(data));localStorage.setItem('hayz-tour','1');}",seed)
    pg.reload()
    pg.click('#opening')
    def value(k):
        return pg.evaluate("k=>JSON.parse(localStorage.getItem('hayz-kd-v1')).prof[k]",k)
    for field,key,bad,good in [('kdH','H','2','3.5'),('kdT','T','12','15'),('kdN','N','45','40'),('kdGm','gusl','10.5','120'),('kdH','H','4.1','10')]:
        el=pg.locator('#'+field)
        prior=value(key)
        el.fill(bad)
        el.press('Tab')
        assert value(key)==prior,(key,value(key))
        expect(pg.locator('#'+field+'Error')).to_be_visible()
        el.fill(good)
        el.press('Tab')
        assert value(key)==float(good),(key,value(key))
    pg.evaluate("location.hash='#calc'")
    pg.locator('label[for=w-o]').click()
    pg.fill('#oH','2')
    pg.locator('#oH').press('Tab')
    expect(pg.locator('#out')).to_contain_text('3–10')
    pg.fill('#oH','5')
    pg.locator('#oH').press('Tab')
    expect(pg.locator('#out')).not_to_contain_text('3–10 оралиғида')
    assert not errors,errors
    b.close()
    print('OK settings and calculator bounds')
