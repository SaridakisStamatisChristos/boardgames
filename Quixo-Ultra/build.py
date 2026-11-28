"""Build the offline single-file distribution; fail on missing/duplicate assets."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
SCRIPTS = ('engine.js','bitboard.js','advanced.js','tactical.js','puzzles.js',
           'academy.js','visual.js','app.js','studio.js','studio-ui.js',
           'tournament.js','tournament-ui.js')

def bundle(root=ROOT):
    text = (root/'index.html').read_text(encoding='utf-8')
    if re.findall(r'<script src="([^"]+)"></script>', text) != list(SCRIPTS) or len(re.findall(r'<script\b', text, re.I)) != len(SCRIPTS):
        raise ValueError('Unexpected script dependency list or order')
    def replace(token, value):
        nonlocal text
        if text.count(token) != 1:
            raise ValueError(f'Expected exactly one occurrence of {token}')
        text = text.replace(token, value, 1)
    css = (root/'style.css').read_text(encoding='utf-8')
    if re.search(r'</style', css, re.I):
        raise ValueError('Unsafe inline CSS closing tag')
    if re.search(r'@import\b|url\s*\(', css, re.I):
        raise ValueError('Unexpected CSS asset reference')
    if re.search(r'<(?:img|iframe|frame|object|embed|audio|video|source|track|base|svg)\b', text, re.I):
        raise ValueError('Unexpected embedded asset element')
    replace('<link rel="stylesheet" href="style.css">', '<style>'+css+'</style>')
    for name in SCRIPTS:
        js = (root/name).read_text(encoding='utf-8')
        if re.search(r'</script', js, re.I):
            raise ValueError(f'Unsafe inline script closing tag: {name}')
        replace(f'<script src="{name}"></script>', '<script>'+js+'</script>')
    if re.search(r'<script\b[^>]*\bsrc\s*=|<link\b[^>]*\bhref\s*=', text, re.I):
        raise ValueError('Unexpected external asset in standalone game')
    return text.encode('utf-8')

if __name__ == '__main__':
    expected = bundle()
    target = ROOT/'Quixo-Ultra.html'
    if sys.argv[1:] == ['--check']:
        if target.read_bytes() != expected:
            raise SystemExit('Standalone artifact differs from source; rebuild required')
        print('Standalone bundle matches source byte-for-byte')
    elif not sys.argv[1:]:
        target.write_bytes(expected)
    else:
        raise SystemExit('Usage: python build.py [--check]')
