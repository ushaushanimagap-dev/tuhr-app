"""Calculator modes, forecasts and shared summaries use only active inputs."""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "index.html"
with sync_playwright() as p:
    browser = p.chromium.launch(channel=os.getenv("TUHR_BROWSER"))
    page = browser.new_page(viewport={"width": 375, "height": 812},
                            reduced_motion="reduce", timezone_id="Asia/Tashkent")
    page.set_default_timeout(4500)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.route("https://**/*", lambda route: route.abort())
    page.add_init_script("""
        localStorage.setItem('hayz-tour','1');
        localStorage.setItem('hayz-prcity','manual');
        localStorage.setItem('hayz-kd-v1',JSON.stringify({
            v:1,prof:{onb:true,yosh:26,who:'o',hol:'m'},log:[]}));
    """)
    page.goto(html.resolve().as_uri() + "#calc")
    page.click("#opening")

    def date(field, value):
        page.locator("#" + field).evaluate("""(el,v)=>{
            el.value=v;
            for(const type of ['input','change']) el.dispatchEvent(new Event(type,{bubbles:true}));
        }""", value)

    def summary():
        return page.evaluate("window.LAST_CALC")

    def forecast():
        return page.locator("#out .tscroll+p").inner_text()

    def switch(key):
        page.click(f'label[for="{key}"]')

    # A zero gap is one run, while an overlap is invalid even after merging.
    switch("w-m")
    date("ra-0", "2026-01-01T00:00")
    date("rb-0", "2026-01-06T00:00")
    date("ra-1", "2026-01-06T00:00")
    date("rb-1", "2026-01-13T00:00")
    assert "Танаффуссиз" in page.inner_text("#gap-1")
    split = summary()
    assert "одат:" not in split.splitlines()[0] and "10 кун" in split
    date("ra-1", "2026-01-05T23:59")
    assert summary() == "" and not page.locator("#rsteps").count()
    page.click('[data-rm="1"]')
    date("rb-0", "2026-01-13T00:00")
    assert split == summary()

    # The audit example. A hidden previous date and pregnancy must affect
    # neither the actual output nor the text attached to a question.
    switch("w-o")
    date("prev", "2025-12-02T00:00")
    date("rb-0", "2026-02-10T00:02")
    page.check("#preg")
    assert "ҳомиладор" in summary() and "2025" in summary()
    assert "2026" not in forecast()
    switch("k-n")
    page.fill("#oN", "30")
    page.click("#calcGo")
    assert not page.is_visible("#preg") and not page.is_visible("#prev")
    assert "нифос 30 кун" in summary()
    assert "2025" not in summary() and "ҳомиладор" not in summary().lower()
    assert "15 феврал 2026" in forecast(), forecast()
    assert "декабр" not in page.inner_text("#out .odt")
    page.fill("#oN", "41")
    assert summary() == "" and "1–40" in page.inner_text("#out")
    switch("w-m")
    assert summary() and "одат:" not in summary().splitlines()[0]
    switch("w-o")
    assert summary() == ""
    switch("k-h")
    assert page.is_checked("#preg") and "ҳомиладор" in summary()
    page.uncheck("#preg")
    assert "нифос" not in summary().splitlines()[0]

    # Even a visible anchor cannot make an expired forecast a future one.
    date("rb-0", "2026-01-02T00:00")
    assert "2026" not in forecast(), forecast()
    date("rb-0", "2026-01-06T00:00")
    assert "31 январ 2026" in forecast(), forecast()
    date("rb-0", "")
    assert summary() == "" and not page.locator("#rsteps").count()
    assert not errors, errors
    browser.close()
    print("OK calculator modes, adjacent rows, summary reset and future dates")
