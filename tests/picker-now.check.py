# «Охирги/Олдинги ҳайз бошланган вақт» майдонлари: бўш майдонда ғилдиракни қимирлатмай «Қўшиш» босилса,
# ҳозирги вақт сақланмаслиги керак. Ишлатиш: python3 tests/picker-now.check.py [index.html]   (playwright керак)
import json, sys, os, datetime
from pathlib import Path
from playwright.sync_api import sync_playwright
F = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))
KD = {"v": 1, "prof": {"who": "o", "H": 6, "T": 24, "N": 0, "anchor": "", "pr": {}, "gusl": 20, "hoff": -1, "onb": True, "ism": "Тест", "yosh": "24", "hol": "o"},
      "log": [], "births": [], "preg": {"on": False, "from": "", "basis": "lmp"}, "qz": {"rd": 0, "nd": 0, "ign": {}, "mr": 0, "mn": 0}, "gusl": {},
      "mz": {"kind": "istihoza", "q1": "", "q2": "", "q3": ""}, "notes": [], "ui": {"m": None}}
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(('OK  ' if cond else 'FAIL') + '  ' + name)
with sync_playwright() as p:
    b = p.chromium.launch(channel=os.getenv('TUHR_BROWSER')); ctx = b.new_context(viewport={"width": 390, "height": 844}, timezone_id="Asia/Tashkent"); pg = ctx.new_page()
    pg.clock.install(time=datetime.datetime(2026, 12, 20, 10, 30, tzinfo=datetime.timezone(datetime.timedelta(hours=5))))
    pg.add_init_script("localStorage.setItem('hayz-kd-v1',%s);localStorage.setItem('hayz-tour','1');" % json.dumps(json.dumps(KD, ensure_ascii=False)))
    pg.goto(Path(F).as_uri() + "#bosh"); pg.wait_for_timeout(900)
    pg.evaluate("()=>{const o=document.getElementById('opening'); if(o) o.click();}"); pg.wait_for_timeout(500)
    anc = lambda: pg.evaluate("()=>JSON.parse(localStorage.getItem('hayz-kd-v1')).prof.anchor")
    pg.evaluate("()=>{location.hash='#sozlama/odat'}"); pg.wait_for_timeout(1200)
    pg.click('#kdAnc'); pg.wait_for_timeout(700)
    pg.click('#uzPick [data-a="ok"]'); pg.wait_for_timeout(500)
    check('kdAnc: ўзгартирилмаган «ҳозир» сақланмади', anc() == '')
    check('kdAnc: огоҳлантириш чиқди', pg.is_visible('#uzPick .uzp-err'))
    pg.click('#uzPick [data-a="now"]'); pg.wait_for_timeout(300); pg.click('#uzPick [data-a="ok"]'); pg.wait_for_timeout(700)
    check('kdAnc: «Ҳозир» атайлаб босилса сақланади', anc().startswith('2026-12-20'))
    pg.click('#kdAnc'); pg.wait_for_timeout(700); pg.click('#uzPick [data-a="ok"]'); pg.wait_for_timeout(500)
    check('kdAnc: тўлдирилган майдонда «Қўшиш» одатдагидек ишлайди', not pg.is_visible('#uzPick'))
    pg.evaluate("()=>{location.hash='#calc'}"); pg.wait_for_timeout(1000)
    if pg.is_visible('#prev'):
        pg.evaluate("()=>{const e=document.getElementById('prev'); e.value=''; e.dispatchEvent(new Event('change',{bubbles:true}));}"); pg.wait_for_timeout(300)
        pg.click('#prev'); pg.wait_for_timeout(700); pg.click('#uzPick [data-a="ok"]'); pg.wait_for_timeout(500)
        check('prev (Ҳукм ҳисоби): ўзгартирилмаган «ҳозир» сақланмади', pg.evaluate("()=>document.getElementById('prev').value") == '')
    else: print('SKIP  prev майдони кўринмади')
    b.close()
print('\nНАТИЖА:', 'ҳаммаси ўтди' if ok else 'ХАТО бор'); sys.exit(0 if ok else 1)
