# python tests/onboarding.check.py [index.html]   (Playwright ва Chrome)
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'index.html'
errors = []


def start(browser, data=None):
    page = browser.new_page(viewport={'width': 390, 'height': 844}, reduced_motion='reduce')
    page.set_default_timeout(5000)
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.add_init_script("localStorage.setItem('hayz-tour','1')")
    if data:
        page.add_init_script("localStorage.setItem('hayz-kd-v1',%s)" % json.dumps(json.dumps(data)))
    page.goto(html.resolve().as_uri() + ('#sozlama' if data else '#bosh'))
    page.click('#opening')
    return page


def saved(page):
    page.wait_for_selector('#onb', state='detached')
    return page.evaluate("JSON.parse(localStorage.getItem('hayz-kd-v1'))")


with sync_playwright() as p:
    browser = p.chromium.launch(channel=os.getenv('TUHR_BROWSER'), headless=True)
    pg = start(browser)
    expect(pg.get_by_role('dialog', name='Tuhr')).to_be_visible()
    expect(pg.locator('#obTitle')).to_be_focused()
    pg.locator('#obGuest').focus()
    pg.keyboard.press('Tab')
    expect(pg.locator('#onb .obscr button').first).to_be_focused()
    pg.keyboard.press('Shift+Tab')
    expect(pg.locator('#obGuest')).to_be_focused()
    pg.click('#obReg')
    for value in ('4', '101', '28.5'):
        pg.fill('#obY', value)
        pg.click('#obNext')
        expect(pg.locator('#obYErr')).to_be_visible()
        expect(pg.locator('#obY')).to_be_focused()
    for value in ('5', '100'):
        pg.fill('#obY', value)
        pg.click('#obNext')
        pg.click('#obBack')
        expect(pg.locator('#obY')).to_have_value(value)
    pg.fill('#obY', '')
    pg.click('#obNext')
    expect(pg.locator('[name=obH]:checked')).to_have_count(0)
    pg.click('#obDone')
    expect(pg.locator('#obHErr')).to_be_visible()
    pg.click('#obSkip')
    profile = saved(pg)['prof']
    assert profile['who'] == profile['hol'] == '' and profile['yosh'] == 0
    expect(pg.locator('#p-bosh [data-profile-setup]')).to_be_visible()
    pg.reload()
    pg.click('#opening')
    pg.evaluate("location.hash='#sozlama'")
    pg.click('#profEdit')
    pg.keyboard.press('Escape')
    expect(pg.locator('#profEdit')).to_be_focused()
    pg.click('#profEdit')
    pg.fill('#obY', '26')
    pg.click('#obNext')
    expect(pg.locator('[name=obH]:checked')).to_have_count(0)
    pg.check('[name=obH][value=o]')
    pg.click('#obDone')
    profile = saved(pg)['prof']
    assert profile['who'] == profile['hol'] == 'o' and profile['yosh'] == 26
    pg.close()
    print('OK  age, focus, skip, reload and later selection')

    pg = start(browser)
    pg.click('#obReg')
    pg.click('#obNext')
    pg.check('[name=obH][value=homila]')
    pg.click('#onb [data-s=lat]')
    expect(pg.locator('[name=obH][value=homila]')).to_be_checked()
    pg.click('#obDone')
    data = saved(pg)
    assert data['preg']['on'] and data['preg']['from'] == ''
    assert data['prof']['who'] == '' and data['prof']['hol'] == 'homila'
    assert pg.evaluate('TuhrPregInfo()') is None
    pg.click('#setPregDate')
    expect(pg.locator('#pgD')).to_have_value('')
    expect(pg.locator('#tuhrSheet')).to_have_attribute('aria-labelledby', 'sheetTitle')
    pg.keyboard.press('Escape')
    expect(pg.locator('#setPregDate')).to_be_focused()
    pg.close()
    print('OK  pregnancy pending without an invented date')

    data['prof'].update(who='o', H=6, T=24, reader=True)
    pg = start(browser, data)
    pg.click('#profReg')
    pg.click('#obNext')
    pg.click('#obSkip')
    result = saved(pg)
    assert result['prof']['who'] == 'o' and result['prof']['H'] == 6
    assert result['preg'] == data['preg']
    pg.close()
    print('OK  guest registration retains previous preferences')

    data['prof']['reader'] = False
    data['preg'].update({'from': (date.today() - timedelta(days=40)).isoformat() + 'T12:00', 'basis': 'conc'})
    pg = start(browser, data)
    pg.click('#profEdit')
    pg.click('#obNext')
    expect(pg.locator('[name=obH][value=homila]')).to_be_checked()
    pg.click('#obDone')
    assert saved(pg)['preg'] == data['preg']
    print('OK  active pregnancy date and basis retained')
    browser.close()
    assert not errors, errors
