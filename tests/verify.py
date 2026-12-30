"""Local release checks. Run python tests/verify.py with Node and Playwright installed.
TUHR_BROWSER=chrome selects system Chrome. Nothing is uploaded or signed.
"""
import concurrent.futures
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap

root = Path(__file__).resolve().parents[1]
tests = root / 'tests'
workflow = root / '.github/workflows/tuhr-app-1.yml'
source = root / 'index.html'
config = workflow.read_text(encoding='utf8')
original = source.read_bytes()
env = dict(os.environ, PYTHONIOENCODING='utf-8', TZ='Asia/Samarkand')
checks = sorted(tests.glob('*.check.py'))
node_tests = sorted(tests.glob('*.test.js'))
play_checks = [tests / (name+'.check.py') for name in
               re.search(r'for test in tests/\{([^}]+)\}\.check\.py', config).group(1).split(',')]
if not checks or not node_tests or not all(t in checks for t in play_checks):
    raise SystemExit('Missing test files')

def run(command):
    subprocess.run(command, cwd=tmp, env=env, check=True)

def browser_test(pair):
    name, html = pair
    try:
        result = subprocess.run([sys.executable, name, html], cwd=root, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
        detail = result.stdout.decode('utf8',errors='replace') if result.returncode else ''
        label = ('demo' if html == demo else 'play')+' '+name.name
        print(label, result.returncode, detail, flush=True)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print('Timeout', name.name, html, flush=True)
        return False

with tempfile.TemporaryDirectory(prefix='tuhr-check-') as folder:
    tmp = Path(folder)
    demo = tmp / 'index.html'
    demo.write_bytes(original)
    print('SHA-256',hashlib.sha256(original).hexdigest(),flush=True)
    for name in ['hz-test','play-patch']:
        block = config.split('cat > '+name+".mjs <<'MJS'\n",1)[1].split('\n          MJS',1)[0]
        (tmp / (name+'.mjs')).write_text(textwrap.dedent(block),encoding='utf8')
    run(['node','hz-test.mjs',demo])
    for test in node_tests:
        run(['node',test,demo])
    play = tmp / 'android/app/src/main/assets/public/index.html'
    play.parent.mkdir(parents=True)
    play.write_bytes(original.replace(b'__TUHR_VERSION__',b'1.0.999'))
    run(['node','play-patch.mjs'])
    patched = play.read_bytes()
    if b'id="tzUpd"' in patched or b'async function checkUpdate(manual){ return null;' not in patched:
        raise SystemExit('Unexpected Play HTML')
    jobs = [(t,demo) for t in checks]+[(t,play) for t in play_checks]
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.getenv('TUHR_WORKERS','2'))) as pool:
        results = list(pool.map(browser_test,jobs))
    if original!=source.read_bytes() or original!=demo.read_bytes() or patched!=play.read_bytes():
        raise SystemExit('HTML changed during checks')
    print('Browser files passed',sum(results),'of',len(jobs),'Node files passed',len(node_tests))
    if not all(results):
        raise SystemExit(1)
