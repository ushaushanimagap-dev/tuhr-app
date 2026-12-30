"""Quiz changes survive retries after a local storage failure."""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page = browser.new_page(viewport={'width':320,'height':640}, offline=True, reduced_motion='reduce')
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script("""
      localStorage.setItem('hayz-script','lat');
      localStorage.setItem('hayz-tour','1');
      localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,reader:true},log:[]}));
      const write=Storage.prototype.setItem;
      Storage.prototype.setItem=function(k,v){
        if(window.full && k==='hayz-test-v1') throw new DOMException('full','QuotaExceededError');
        return write.call(this,k,v);
      };
    """)
    page.goto(html.resolve().as_uri()+'#talim/fasl3')
    page.click('#opening')
    option = page.locator('#tests .opt:enabled').first
    warning = page.locator('#answerWarning[role=alert]')
    score = page.locator('#scoretxt')
    option.click()
    expect(score).to_contain_text('1 / 5')
    page.evaluate('window.full=true')
    option.click()
    expect(warning).to_be_visible()
    expect(warning).to_contain_text('saqlanmadi')
    expect(score).to_contain_text('2 / 5')
    warning.locator('button').click()
    expect(warning).to_be_visible()
    assert page.evaluate('Object.keys(JSON.parse(TuhrUnsavedAnswers())).length') == 4
    page.evaluate('window.full=false')
    warning.locator('button').click()
    expect(warning).to_have_count(0)
    page.reload()
    page.click('#opening')
    expect(score).to_contain_text('2 / 5')
    page.evaluate('window.full=true')
    page.click('#resetT')
    expect(warning).to_be_visible()
    page.evaluate('window.full=false')
    warning.locator('button').click()
    page.reload()
    page.click('#opening')
    expect(score).to_contain_text('0 / 5')
    assert not errors, errors
    browser.close()
