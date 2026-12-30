"""Date-only pregnancy entries use local calendar days, including DST changes."""
from datetime import datetime
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for zone,offset in [('Europe/Berlin','+02:00'),('Asia/Tashkent','+05:00')]:
        p=browser.new_page(viewport={'width':360,'height':720},timezone_id=zone,reduced_motion='reduce',offline=True)
        p.set_default_timeout(4500)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.clock.set_fixed_time(datetime.fromisoformat('2026-04-20T00:30:00'+offset))
        p.add_init_script("""localStorage.setItem('hayz-tour','1');localStorage.setItem('hayz-script','lat');
          localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,hol:'o',who:'o',H:5,T:25},
            log:[],preg:{on:true,basis:'lmp',from:'2026-04-01'}}));""")
        p.goto(html.resolve().as_uri()+'#bosh')
        p.click('#opening')
        expect(p.locator('.shhero .hnote b')).to_contain_text('6 yanvar 2027')
        p.evaluate("TuhrPregSetup()")
        expect(p.locator('#pgPrev b').last).to_have_text('06.01.2027')
        p.locator('#pgD').evaluate("""el=>{
            el.value='2026-03-23'; el.dispatchEvent(new Event('input',{bubbles:true}));
        }""")
        expect(p.locator('#pgPrev b').first).to_have_text('4 hafta')
        p.click('#pgSave')
        expect(p.locator('.shdial')).to_have_accessible_name('Homiladorlik: 4 hafta')
        assert p.evaluate("""()=>{
            const g=TuhrPregInfo(), at=(date,basis)=>TuhrPregDate(date,basis);
            const c=at('2026-04-06T00:00','conc');
            const t=at('2026-03-23T00:45','lmp');
            return g.gd===28&&g.fq===14&&g.left===252&&g.wd===0&&
                g.lmp===c.lmp&&g.conc===c.conc&&g.due===c.due&&c.left===252&&
                g.due===Date.parse('2026-12-28T00:00')&&
                t.lmp===Date.parse('2026-03-23T00:45')&&t.due-t.lmp===280*86400000&&t.gd===27;
        }"""),zone
        p.clock.set_fixed_time(datetime.fromisoformat('2026-11-01T23:30:00'+('+01:00' if zone=='Europe/Berlin' else offset)))
        assert p.evaluate("""()=>{
            const g=TuhrPregDate('2026-10-18','lmp');
            return g.gd===14&&g.left===266&&g.conc===Date.parse('2026-11-01T00:00')&&
                TuhrPregDate('2026-01-05','lmp').gd===300&&!TuhrPregDate('2026-01-04','lmp');
        }"""),zone
        p.close()
    browser.close()
assert not errors,errors
print('OK pregnancy dates, previews, limits, countdown and exact times across DST')
