"""Elapsed pregnancy duration must match visible and accessible readings."""
from datetime import datetime, timedelta
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
now = datetime.fromisoformat('2026-01-31T12:00:00+05:00')
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page = browser.new_page(viewport={'width':320,'height':640},timezone_id='Asia/Tashkent',
                            reduced_motion='reduce',offline=True)
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(4500)
    page.clock.set_fixed_time(now)
    page.add_init_script("localStorage.setItem('hayz-tour','1');localStorage.setItem('hayz-fs','xl');")
    page.goto(html.resolve().as_uri()+'#bosh')
    for days,script,text in [(6,'lat','0 hafta 6 kun'),(7,'cyr','1 ҳафта'),
                             (279,'lat','39 hafta 6 kun'),(287,'lat','41 hafta')]:
        diary = dict(v=1,prof=dict(onb=True,hol='o',who='o',H=5,T=25),log=[],
                     preg={'on':True,'basis':'lmp','from':(now-timedelta(days=days)).date().isoformat()})
        page.evaluate("""([d,s])=>{
            localStorage.setItem('hayz-kd-v1',JSON.stringify(d));
            localStorage.setItem('hayz-script',s);
        }""",[diary,script])
        page.reload()
        page.click('#opening')
        expect(page.locator('.shhero .shnum')).to_have_text(text)
        prefix = 'Homiladorlik: ' if script=='lat' else 'Ҳомиладорлик: '
        expect(page.locator('.shhero .shdial')).to_have_accessible_name(prefix+text)
        expect(page.locator('#hPgTile small')).to_contain_text(text+' ·')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if days==6:
            page.click('#hPgTile')
            page.click('#pgSet')
            expect(page.locator('#pgPrev b').first).to_have_text(text)
    assert not errors,errors
    browser.close()
    print('OK elapsed weeks, days, accessible dial and pregnancy preview')
