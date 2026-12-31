"""Return to the actual glossary result, including when several terms share one source."""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'index.html'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('TUHR_BROWSER'))
    page = browser.new_page(viewport={'width': 320, 'height': 640}, offline=True,
                            is_mobile=True, has_touch=True, reduced_motion='reduce')
    page.set_default_timeout(3500)
    page.add_init_script("""
        localStorage.setItem('hayz-script','lat');
        localStorage.setItem('hayz-tour','1');
        localStorage.setItem('hayz-fs','xl');
        localStorage.setItem('hayz-kd-v1',JSON.stringify({v:1,prof:{onb:true,who:'o',hol:'o',H:5,T:25},log:[]}));
    """)
    page.goto(html.resolve().as_uri() + '#talim')
    page.click('#opening')
    page.fill('#tq', 'hayz')
    page.click('#tlug')
    for index in (3, 8):
        link = page.locator('#lug .row button[data-go]').nth(index)
        # Layout must settle before recording the actual reading position.
        link.wait_for(state='visible')
        page.evaluate("document.fonts.ready.then(()=>true)")
        link.evaluate("el => el.scrollIntoView({block:'center',behavior:'instant'})")
        saved = page.evaluate('scrollY')
        assert saved > 0
        link.click()
        page.wait_for_url('**#talim/*')
        if index == 3:
            page.click('#hBack')
        else:
            page.go_back()
        page.wait_for_url('**#lugat')
        page.wait_for_function("i=>document.activeElement===document.querySelectorAll('#lug .row button[data-go]')[i]", arg=index)
        assert page.input_value('#q') == 'hayz'
        # History traversal can restore focus before the route's animation frame.
        # Require the actual saved offset, then verify it persists after paint.
        page.wait_for_function('y=>Math.abs(scrollY-y)<=2', arg=saved, timeout=1500)
        page.evaluate('new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))')
        assert link.evaluate('el=>document.activeElement===el')
        restored = page.evaluate('scrollY')
        assert abs(restored - saved) <= 2, (index, saved, restored, link.bounding_box())
    page.click('#hBack')
    page.wait_for_url('**#talim')
    assert page.input_value('#tq') == 'hayz'
    page.locator('#chl .ch').first.click()
    page.wait_for_url('**#talim/*')
    page.click('#hBack')
    page.wait_for_url('**#talim')
    page.wait_for_function("()=>document.activeElement===document.querySelector('#chl .ch')")
    browser.close()
