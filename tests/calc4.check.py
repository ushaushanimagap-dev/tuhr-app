"""Order, uncertain repeats and paged calendar regression tests."""
from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright, expect

html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as p:
    b=p.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    pg=b.new_page(viewport={'width':360,'height':720},timezone_id='Asia/Tashkent',reduced_motion='reduce')
    pg.set_default_timeout(4500)
    errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.add_init_script("""
        localStorage.setItem('hayz-tour','1');
        localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,hol:'m',who:'m'},
            log:[{id:'e1',a:'2026-01-01T00:00',b:'2026-01-31T00:01',c:'qizil'}]}));
    """)
    pg.goto(html.resolve().as_uri()+'#calc')
    pg.click('#opening')
    def date(field,value):
        pg.locator('#'+field).evaluate("""(el,v)=>{
            el.value=v;
            for(const type of ['input','change']) el.dispatchEvent(new Event(type,{bubbles:true}));
        }""",value)
    pg.click('label[for="w-m"]')
    date('ra-0','2025-01-01T00:00')
    date('rb-0','2025-01-06T00:00')
    date('ra-1','2025-12-01T00:00')
    date('rb-1','2025-12-06T00:00')
    days=pg.locator('#out .calg .cd[title]')
    assert days.count()==196
    pg.click('#calcDays [data-offset="196"]')
    assert days.count()==144 and '6 декабр' in days.last.get_attribute('title')
    pg.click('#calcDays [data-offset="0"]')
    assert '1 январ' in days.first.get_attribute('title')
    pg.click('[data-rm="1"]')
    date('ra-0','2026-01-01T00:00')
    for end in ['2026-01-31T00:01','2026-02-02T23:59']:
        date('rb-0',end)
        expect(pg.locator('#out')).to_contain_text('фиқҳ мутахассиси')
        assert pg.evaluate('window.LAST_CALC')=='' and not pg.locator('#out .tscroll').count()
    date('rb-0','2026-02-03T00:00')
    assert pg.evaluate('window.LAST_CALC')
    pg.click('label[for="w-o"]')
    date('rb-0','2026-01-06T00:00')
    date('prev','2026-03-01T00:00')
    assert pg.evaluate('window.LAST_CALC')==''
    expect(pg.locator('#out')).to_contain_text('Олдинги ҳайз боши')
    for previous in ['2026-01-01T00:00','2025-12-02T00:00']:
        date('prev',previous)
        assert pg.evaluate('window.LAST_CALC')
    pg.evaluate("location.hash='#bosh'")
    expect(pg.locator('#p-bosh')).to_contain_text('фиқҳ мутахассиси')
    assert pg.evaluate("window.TuhrInfo().next===undefined")
    pg.evaluate("location.hash='#kundalik'")
    expect(pg.locator('#p-kundalik')).to_contain_text('фиқҳ мутахассиси')
    assert not errors,errors
    b.close()
    print('OK anchor chronology, paged calendar and repeat review')
