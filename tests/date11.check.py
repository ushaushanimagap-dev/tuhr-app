"""Local dates on 25h, 24.5h and 23h days and both sides of the Hijri adjustment."""
from datetime import date, datetime, timedelta
from pathlib import Path
import os
import sys
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    errors = []
    for tz,ds,zone,hoff in [
        ('Europe/Berlin','2026-10-25','+01:00',-1),
        ('Australia/Lord_Howe','2026-04-05','+10:30',-1),
        ('Europe/Berlin','2026-03-28','+01:00',1),
        ('Australia/Lord_Howe','2026-10-03','+10:30',1),
        ('Europe/Berlin','2026-03-29','+02:00',0),
        ('Asia/Tashkent','2028-03-01','+05:00',-1),
    ]:
        p = browser.new_page(viewport={'width':360,'height':740}, timezone_id=tz,
                             offline=True, reduced_motion='reduce')
        p.set_default_timeout(5000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.clock.set_fixed_time(datetime.fromisoformat(ds+'T23:45:00'+zone))
        p.add_init_script("localStorage.setItem('hayz-tour','1');localStorage.setItem('hayz-script','lat')")
        p.goto(html.resolve().as_uri()+'#bosh')
        day = date.fromisoformat(ds)
        base = dict(v=1,prof=dict(onb=True,who='o',hol='o',H=5,T=25,hoff=hoff),
                    log=[dict(id='b1',a=str(day-timedelta(days=12))+'T06:00',
                              b=str(day-timedelta(days=7))+'T06:00',c='qizil')])
        p.evaluate("d=>localStorage.setItem('hayz-kd-v1',JSON.stringify(d))",base)
        p.reload()
        expected = p.evaluate("""d=>new Intl.DateTimeFormat('en-u-ca-islamic-umalqura',
            {day:'numeric'}).formatToParts(new Date(d+'T12:00')).find(x=>x.type==='day').value""",
            str(day+timedelta(days=hoff)))
        assert p.locator('#oHij').text_content().split()[0]==expected,(tz,ds,'opening')
        p.click('#opening')
        expect(p.locator('.pray .pr:last-child.now')).to_contain_text('Xufton')
        expect(p.locator('.pray .nx')).to_contain_text('Xufton')
        assert p.locator('.shd small').inner_text().split()[0]==expected,(tz,ds,'home')
        p.close()
        print('OK',tz,ds,hoff)
    browser.close()
    assert not errors,errors
