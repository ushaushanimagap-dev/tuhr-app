"""Diary status and accessible day counts match real entries and the forecast."""
from datetime import datetime
import os
from pathlib import Path
import sys
from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page = browser.new_page(viewport={'width':360,'height':720}, timezone_id='Asia/Tashkent',
                            offline=True, reduced_motion='reduce')
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.clock.set_fixed_time(datetime.fromisoformat('2026-01-16T12:00:00+05:00'))
    page.add_init_script("""localStorage.setItem('hayz-tour','1');
      if(!localStorage.getItem('hayz-kd-v1')) localStorage.setItem('hayz-kd-v1',JSON.stringify({
        v:1,prof:{onb:true,hol:'o',who:'o',H:5,T:25,N:30},log:[]}));""")
    page.goto(html.resolve().as_uri()+'#bosh')
    page.click('#opening')
    hero=page.locator('#p-bosh .shhero')
    dial=hero.locator('.shdial')
    expect(hero).to_contain_text('Ҳали ёзув йўқ')
    expect(dial).to_be_visible()
    expect(page.locator('#hqStart')).to_be_enabled()
    expect(page.locator('#hqStop')).to_be_visible()
    expect(page.locator('#hqStop')).to_be_disabled()

    def record(end, script):
        page.evaluate("""([end,script])=>{
          const data=JSON.parse(localStorage.getItem('hayz-kd-v1'));
          data.log=[{id:'e1',a:'2026-01-01T06:00',b:end,c:'qizil'}];
          localStorage.setItem('hayz-kd-v1',JSON.stringify(data));
          localStorage.setItem('hayz-script',script);
        }""",[end,script])
        page.reload()
        page.click('#opening')

    record('2026-01-02T06:00','cyr')
    expect(hero).to_contain_text('Тақвимда ёзув бор')
    expect(hero).to_contain_text('маълумот етарли эмас')
    expect(dial).to_have_accessible_name('Тақвимда ёзув бор. Кейинги санани тахмин қилиш учун маълумот етарли эмас.')
    assert not page.evaluate('TuhrInfo().next')

    page.clock.set_fixed_time(datetime.fromisoformat('2026-01-31T12:00:00+05:00'))
    record('2026-01-06T06:00','lat')
    expect(dial).to_have_accessible_name('Bugun davrning 31-kuni. Odatiy davr 30 kun.')
    expect(hero.locator('.shnum b')).to_have_text('31')
    assert page.evaluate("TuhrInfo().next===Date.parse('2026-01-31T06:00')")
    assert not errors, errors
    browser.close()
    print('OK diary first entry, short record, accessible day and usual cycle length')
