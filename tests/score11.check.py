"""Restore selected quiz options with inverted scores and a missing choice."""
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page = browser.new_page(offline=True, viewport={'width':360,'height':740}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('dialog', lambda d: d.accept())
    page.set_default_timeout(6000)
    page.add_init_script("""if(!localStorage['hayz-kd-v1']){
      localStorage.setItem('hayz-tour','1');
      localStorage.setItem('hayz-script','lat');
      localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,who:'m',ism:'Demo'},log:[]}));
    }""")
    page.goto(html.resolve().as_uri()+'#talim/fasl3')
    page.click('#opening')
    for i in range(5):
        page.locator('#tests .q').nth(i).locator('.opt').first.click()
    score = page.locator('#scoretxt')
    wrong = page.locator('#tests .fb.bad').count()
    expect(score).to_contain_text(f'{5-wrong} / 5')
    page.evaluate("location.hash='#sozlama/xavfsizlik'")
    with page.expect_download() as downloaded:
        page.click('#tzExp')
    data = json.loads(downloaded.value.path().read_text(encoding='utf8'))
    key = 'hayz-test-v1'
    original = json.loads(data['data'][key])
    altered = {k:not v if type(v) is bool else v for k,v in original.items()}
    for incomplete in (False, True):
        if incomplete:
            del altered[next(k for k in original if k.startswith('c'))]
        data['data'][key] = json.dumps(altered)
        with page.expect_navigation():
            page.set_input_files('#tzImp', dict(name='backup.json',mimeType='application/json',buffer=json.dumps(data).encode()))
        page.click('#opening')
        page.evaluate("location.hash='#talim/fasl3'")
        if incomplete:
            expect(score).to_contain_text('4 / 5')
            expect(page.locator('#tests .q:has(.opt:enabled)')).to_have_count(1)
        else:
            expect(score).to_contain_text(f'{5-wrong} / 5')
            expect(page.locator('#tests .fb.bad')).to_have_count(wrong)
            assert page.evaluate("JSON.parse(localStorage['hayz-test-v1'])")==original
            page.evaluate("location.hash='#sozlama/xavfsizlik'")
    assert not errors, errors
    browser.close()
