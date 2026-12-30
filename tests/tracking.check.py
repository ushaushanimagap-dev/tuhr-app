# python tests/tracking.check.py [index.html]
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'index.html'
now = datetime(2026, 12, 17, 8, tzinfo=timezone.utc)
errors = []


def day(n):
    return (now - timedelta(days=n)).date().isoformat()


def store(key='hayz-kd-v1'):
    return pg.evaluate('k => JSON.parse(localStorage.getItem(k))', key)


def close():
    pg.click('#tuhrSheet .shx')
    pg.wait_for_selector('#tuhrSheet', state='detached')


def set_date(days):
    pg.locator('#pgD').evaluate("""(el,d) => {
        el.value=d; el.dispatchEvent(new Event('input',{bubbles:true}));
    }""", day(days))


def start(days):
    assert pg.evaluate("from => TuhrSetPreg({on:true,from,basis:'lmp'})", day(days))


with sync_playwright() as p:
    browser = p.chromium.launch(channel=os.getenv('TUHR_BROWSER'), headless=True)
    pg = browser.new_page(timezone_id='Asia/Tashkent', reduced_motion='reduce')
    pg.set_default_timeout(5000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.clock.set_fixed_time(now)
    pg.goto(html.resolve().as_uri() + '#bosh')
    recent = int(now.timestamp() * 1000) - 86400000
    old = recent - 360 * 86400000
    legacy = {'weight': [{'t': old, 'kg': 65}, {'t': recent, 'kg': 56}],
              'visits': {'12': old, '16': recent},
              'kickRun': {'t': recent, 'n': 3}, 'contrRun': {'t': recent}}
    kd = {'v': 1, 'prof': {'onb': True, 'who': 'm'}, 'log': [],
          'preg': {'on': True, 'basis': 'lmp', 'from': day(110)}}
    pg.evaluate("""([kd,legacy])=>{
        localStorage.setItem('hayz-tour','1');
        localStorage.setItem('hayz-kd-v1',JSON.stringify(kd));
        localStorage.setItem('hayz-preg-v1',JSON.stringify(legacy));
    }""", [kd, legacy])
    pg.reload()
    pg.click('#opening')
    pg.evaluate('TuhrPregSetup()')
    for basis, limit in [('lmp', 300), ('conc', 286)]:
        pg.click(f'[data-b="{basis}"]')
        for age in (limit + 1, -1):
            set_date(age)
            before = pg.inner_text('#pgPrev')
            pg.click('#pgSave')
            expect(pg.locator('#pgPrev')).to_have_text(before)
            assert store()['preg'] == kd['preg']
            assert not pg.evaluate("o=>TuhrSetPreg(o)", {'on': True, 'from': day(age), 'basis': basis})
        set_date(limit)
        expect(pg.locator('#pgPrev b')).to_have_count(2)
    close()
    print('OK  pregnancy preview and save enforce both date limits')

    pg.click('#hPgTile')
    pg.click('[data-tool=visit]')
    expect(pg.locator('[data-v="12"]')).not_to_be_checked()
    expect(pg.locator('[data-v="16"]')).to_be_checked()
    pg.check('[data-v="12"]')
    close()
    pg.click('[data-tool=weight]')
    expect(pg.locator('#wtKg')).to_have_value('56')
    expect(pg.locator('[data-wd]')).to_have_count(1)
    close()
    start(111)
    expect(pg.locator('[data-tool=weight]')).to_contain_text('56')
    pg.click('[data-tool=birth]')
    pg.click('#kdBadd')
    assert store()['births'][0]['preg']['trackingId'] == 'legacy'
    assert not store()['preg']['on']
    pg.evaluate("location.hash='#bosh'")
    start(25)
    key = store()['preg']['trackingId']
    assert key.startswith('pg_')
    if not pg.locator('#pgDash').is_visible():
        pg.click('#hPgTile')
    for tool, selector in [('visit', '[data-v]:checked'), ('kick', '#kkTap'),
                           ('contr', '#ctT:not(:text-is("—"))'), ('weight', '[data-wd]')]:
        pg.click(f'[data-tool={tool}]')
        expect(pg.locator(selector)).to_have_count(0)
        if tool == 'weight':
            pg.fill('#wtKg', '61')
            pg.click('#wtAdd')
        close()
    start(26)
    assert store()['preg']['trackingId'] == key
    expect(pg.locator('[data-tool=weight]')).to_contain_text('61')
    assert pg.evaluate("TuhrSetPreg({on:false})")
    start(26)
    assert store()['preg']['trackingId'] != key
    expect(pg.locator('[data-tool=weight]')).not_to_contain_text('61')
    data = store('hayz-preg-v1')
    sessions = data.pop('sessions')
    assert data == legacy
    assert sessions[key]['weight'][0]['kg'] == 61
    assert sessions['legacy']['weight'] == legacy['weight'][1:]
    assert sessions['legacy']['visits']['12'] > recent
    browser.close()
    assert not errors, errors
    print('OK  legacy data, edits, birth, restart and isolated pregnancy histories')
