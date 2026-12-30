"""Cycle dial follows civil dates while timed events keep their exact duration."""
from datetime import datetime
import json
import os
from pathlib import Path
import re
import sys

from playwright.sync_api import sync_playwright, expect

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'index.html'
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    for zone in ('Europe/Berlin', 'Asia/Tashkent'):
        for start, end, today, offset in [
            ('2026-03-23', '2026-03-28', '2026-04-20', '+02:00'),
            ('2026-10-19', '2026-10-24', '2026-11-16', '+01:00'),
            ('2026-03-27', '', '2026-03-30', '+02:00'),
            ('2026-10-23', '', '2026-10-26', '+01:00'),
        ]:
            p = browser.new_page(timezone_id=zone, reduced_motion='reduce', offline=True)
            p.on('pageerror', lambda e: errors.append(str(e)))
            local = offset if zone == 'Europe/Berlin' else '+05:00'
            p.clock.set_fixed_time(datetime.fromisoformat(today + 'T12:30:00' + local))
            entry = dict(id='b1', a=start + 'T06:00', b=end + 'T06:00' if end else '', c='qizil')
            data = dict(v=1, prof=dict(onb=True, who='o', hol='o', H=5, T=25), log=[entry])
            p.add_init_script("""localStorage.setItem('hayz-tour','1');
                localStorage.setItem('hayz-script','lat');
                localStorage.setItem('hayz-kd-v1', JSON.stringify(%s));""" % json.dumps(data))
            p.goto(html.resolve().as_uri() + '#bosh')
            p.evaluate("document.querySelector('#opening')?.click()")
            day = 29 if end else 4
            expect(p.locator('.shdial')).to_have_accessible_name(re.compile(fr'\b{day}-kuni'))
            if not end:
                assert p.evaluate("""a => {
                    const info = TuhrInfo();
                    return info.inH && info.odatEnd - Date.parse(a) === 5 * 86400000;
                }""", entry['a']), (zone, start)
            p.close()
    browser.close()
assert not errors, errors
print('OK cycle labels and timed event boundaries across both DST changes and control zone')
