"""Keep the signed 1.0.12 Play theme and the two home actions."""
from hashlib import sha256
from pathlib import Path
import sys

page = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'index.html'
html = page.read_text(encoding='utf-8')
marker = '<style id="tuhr-shafaq-css">'
assert html.count(marker) == 1
theme = html.split(marker)[1].split('</style>', 1)[0]
assert sha256(theme.encode()).hexdigest() == 'f161cbe255ce99fa6d8b501489d120a1a6d06ea75d5b20d8d629b3e863ae62d3'
assert 'tuhr-ramkasiz' not in html and 'tuhr-flower' not in html
for element in ['class="shstack"', 'class="shb2"', 'id="hqStart"', 'id="hqStop"']:
    assert element in html, element
print('OK original Play theme and home actions')
