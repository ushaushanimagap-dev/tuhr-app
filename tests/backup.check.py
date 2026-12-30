"""End-to-end browser roundtrip on disposable synthetic data only."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
html = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as p:
    browser=p.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page=browser.new_page(viewport={'width':375,'height':812},reduced_motion='reduce')
    page.set_default_timeout(6500)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('dialog',lambda d:d.accept())
    # The first-run tour can open asynchronously after registration.
    page.add_locator_handler(page.locator('#tuhrTour'), lambda popup: popup.locator('.tskip').click())
    page.goto(html.resolve().as_uri()+'#bosh')
    page.click('#opening')
    page.click('#obReg')
    page.fill('#obI','Demo')
    page.click('#obNext')
    page.check('[name=obH][value=m]')
    page.click('#obDone')
    expect(page.locator('#hqStart')).to_be_visible()
    page.evaluate("""()=>{localStorage.setItem('hayz-prgeo','{"lat":10,"lng":12}');location.hash='#sozlama/xavfsizlik'}""")
    with page.expect_download() as dl:
        page.click('#tzExp')
    file=dl.value.path()
    payload=json.loads(file.read_text(encoding='utf8'))
    assert 'hayz-prgeo' not in payload['data']
    assert json.loads(payload['data']['hayz-kd-v1'])['prof']['ism']=='Demo'
    page.click('#smMore summary')
    with page.expect_navigation():
        page.click('#smWipe')
    assert not page.evaluate("localStorage.getItem('hayz-prgeo')")
    page.click('#opening')
    page.click('#obGuest')
    page.evaluate("location.hash='#sozlama/xavfsizlik'")
    with page.expect_navigation():
        page.set_input_files('#tzImp',file)
    assert page.evaluate("JSON.parse(localStorage.getItem('hayz-kd-v1')).prof.ism")=='Demo'
    assert not errors,errors
    browser.close()
    print('OK: profile creation, export, full wipe, guest restore')
