"""Home, calendar and reminder forecasts share the same timeline."""
from datetime import datetime
from pathlib import Path
import json, os, sys
from playwright.sync_api import sync_playwright, expect

html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as p:
    browser=p.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors=[]
    for day,stop,state in [('02-02','02-01','review'),('02-10','01-06','overdue'),
                           ('01-14','01-06','future'),('01-31','01-06','today'),
                           ('01-14',None,'empty')]:
        pg=browser.new_page(viewport={'width':360,'height':720},timezone_id='Asia/Tashkent',reduced_motion='reduce')
        pg.set_default_timeout(4000)
        pg.on('pageerror',lambda e: errors.append(str(e)))
        pg.clock.set_fixed_time(datetime.fromisoformat('2026-'+day+'T12:00:00+05:00'))
        diary=dict(v=1,prof=dict(onb=True,hol='o',who='o',H=5,T=25,N=30),
                   log=[dict(id='e1',a='2026-01-01T00:00',b='2026-'+stop+'T00:00',c='qizil')] if stop else [])
        pg.add_init_script("""localStorage.setItem('hayz-tour','1');
            localStorage.setItem('hayz-kd-v1',JSON.stringify(%s));""" % json.dumps(diary))
        pg.goto(html.resolve().as_uri()+'#bosh')
        pg.click('#opening')
        home=pg.locator('#p-bosh')
        predictions=home.locator('.cd.pred')
        valid=state in ('future','today')
        if valid:
            expect(home).to_contain_text('31 январ')
            expect(predictions.first).to_be_visible()
            assert '31 январ' in predictions.first.get_attribute('title')
            assert pg.evaluate("TuhrInfo().next===Date.parse('2026-01-31T00:00')")
        else:
            assert not pg.evaluate("TuhrInfo().next")
            expect(predictions).to_have_count(0)
            if state=='overdue': expect(home).to_contain_text('Кутилган сана ўтди')
            if state=='review': expect(home.locator('.om.review-day')).to_have_count(1)
        pg.evaluate("location.hash='#kundalik/taqvim'")
        section=pg.locator('#p-kundalik')
        expect(section.locator('.calg').first).to_be_visible()
        if valid:
            assert '31 январ' in section.locator('.cd.pred').first.get_attribute('title')
        else:
            expect(section.locator('.cd.pred')).to_have_count(0)
            section.locator('[data-cal="1"]').first.click()
            expect(section.locator('.cd.pred')).to_have_count(0)
            if state=='review':
                for _ in range(2): section.locator('[data-cal="-1"]').first.click()
                cell=section.locator('.review-day:not(.om)')
                expect(cell).to_have_count(1)
                assert 'Ҳайз' not in cell.get_attribute('title')
        pg.close()
    assert not errors,errors
    browser.close()
    print('OK consistent next date, overdue, review and missing entries')
