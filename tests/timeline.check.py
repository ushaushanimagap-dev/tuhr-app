# python tests/timeline.check.py [index.html]
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'index.html'
errors = []


def stamp(day):
    return day + 'T00:00'


def entry(a, b, color='qizil'):
    return dict(id='old', a=stamp(a), b=stamp(b) if b else None, c=color)


def open_app(browser, age, log, route='kundalik/qazo', **extra):
    page = browser.new_page(viewport={'width': 375, 'height': 812}, timezone_id='Asia/Tashkent',
                            reduced_motion='reduce')
    page.clock.set_fixed_time(datetime.fromisoformat('2026-02-10T12:00:00+05:00'))
    page.set_default_timeout(5000)
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.route('https://**/*', lambda r: r.abort())
    data = dict(v=1, prof=dict(onb=True, who='m', hol='m', yosh=age), log=log, **extra)
    page.add_init_script("""
        if(!localStorage.getItem('hayz-kd-v1')){
          localStorage.setItem('hayz-tour','1');
          localStorage.setItem('hayz-prcity','manual');
          localStorage.setItem('hayz-kd-v1',%s);
        }
    """ % json.dumps(json.dumps(data)))
    page.goto(html.resolve().as_uri() + '#' + route)
    page.click('#opening')
    return page


def saved(pg):
    return pg.evaluate("JSON.parse(localStorage.getItem('hayz-kd-v1'))")


def change_profile(pg, age):
    pg.evaluate("location.hash='#sozlama'")
    pg.click('#profEdit')
    pg.fill('#obY', str(age))
    pg.click('#obNext')
    pg.click('#obDone')
    pg.wait_for_selector('#onb', state='detached')
    assert saved(pg)['prof']['yosh'] == age
    pg.evaluate("location.hash='#kundalik/qazo'")
    pg.wait_for_selector('#p-kundalik .qz .big')
    pg.reload()
    pg.click('#opening')


def prayers(pg, expected):
    expect(pg.locator('#p-kundalik .qz .big').nth(1)).to_have_text(str(expected))


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'), headless=True)
    brown = entry('2025-01-01', '2025-01-06', 'jigar')
    pg = open_app(browser, 54, [brown], 'kundalik')
    pg.click('#kdMan summary')
    # The app replaces datetime-local inputs with a read-only picker and ISO value setter.
    for selector, date in [('#kdMa', '2025-02-01'), ('#kdMb', '2025-02-06')]:
        pg.locator(selector).evaluate('(el,value)=>el.value=value', stamp(date))
    pg.select_option('#kdMc', 'jigar')
    pg.click('#kdMadd')
    assert [(r['ageAtEntry'], r['ageSource']) for r in saved(pg)['log']] == [(54, 'legacy'), (54, 'profile')]
    change_profile(pg, 55)
    prayers(pg, 0)
    assert pg.evaluate("KD_LAST.D.hk.map(s=>s.k)") == ['h', 'h']
    pg.evaluate("location.hash='#kundalik/tarix'")
    pg.click('[data-edit="old"]')
    pg.fill('#keAge', '101')
    pg.click('#keS')
    assert saved(pg)['log'][0]['ageAtEntry'] == 54
    pg.fill('#keAge', '55')
    pg.click('#keS')
    assert saved(pg)['log'][0]['ageSource'] == 'manual'
    pg.evaluate("location.hash='#kundalik/qazo'")
    prayers(pg, 25)
    pg.close()
    pg = open_app(browser, 0, [brown], 'sozlama')
    change_profile(pg, 55)
    assert saved(pg)['log'][0]['ageAtEntry'] is None
    prayers(pg, 0)
    pg.close()
    print('OK  saved profile age, legacy age, unknown age, corrections and reload')

    start = stamp('2026-01-02')
    for a, b, n in [('01', '02', 5), ('02', '03', 0), ('01', '03', 5)]:
        pg = open_app(browser, 22, [entry('2026-01-' + a, '2026-01-' + b)],
                      preg={'on': True, 'from': start, 'basis': 'conc'})
        prayers(pg, n)
        pg.close()
    birth = dict(id='b1', at=stamp('2026-01-04'), kind='saqt_y', preg={'from': start, 'basis': 'conc'})
    pg = open_app(browser, 22, [entry('2026-01-01', '2026-01-05')], births=[birth])
    prayers(pg, 10)
    checks = pg.locator('[data-ign]')
    expect(checks).to_have_count(2)
    checks.first.uncheck()
    prayers(pg, 5)
    pg.close()
    print('OK  before, inside, crossing and surrounding pregnancy')

    pg = open_app(browser, 22, [entry('2026-02-09', None)], 'kundalik')
    note = pg.evaluate("KD_LAST.D.steps[0].t.split('72 ')[1]")
    assert '10 ' in note and '15 ' in note
    assert note in pg.locator('#p-kundalik').inner_text()
    pg.close()
    browser.close()
    assert not errors, errors
    print('OK  diary and history use the same timing explanation')
