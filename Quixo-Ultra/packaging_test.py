import tempfile
import unittest
from pathlib import Path
from shutil import copy2
from build import ROOT, SCRIPTS, bundle

class Packaging(unittest.TestCase):
    def test_exact_bundle(self):
        self.assertEqual(bundle(), (ROOT/'Quixo-Ultra.html').read_bytes())
    def test_fail_closed(self):
        for fault in ('missing', 'duplicate', 'reorder', 'closing-tag', 'remote', 'inline-script', 'remote-image', 'remote-css'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as td:
                root=Path(td)
                for name in ('index.html','style.css',*SCRIPTS): copy2(ROOT/name,root/name)
                index=root/'index.html'; text=index.read_text(encoding='utf-8')
                if fault=='missing': (root/'engine.js').unlink()
                if fault=='duplicate': index.write_text(text.replace('<script src="engine.js"></script>','<script src="engine.js"></script>'*2),encoding='utf-8')
                if fault=='reorder': index.write_text(text.replace('src="engine.js"','src="TEMP"').replace('src="bitboard.js"','src="engine.js"').replace('src="TEMP"','src="bitboard.js"'),encoding='utf-8')
                if fault=='closing-tag': (root/'engine.js').write_text('// </script>',encoding='utf-8')
                if fault=='remote': index.write_text(text.replace('</head>','<link rel="stylesheet" href="https://example.com/a.css"></head>'),encoding='utf-8')
                if fault=='inline-script': index.write_text(text.replace('</body>','<script>globalThis.extra=1</script></body>'),encoding='utf-8')
                if fault=='remote-image': index.write_text(text.replace('</body>','<img src="https://example.com/image.png"></body>'),encoding='utf-8')
                if fault=='remote-css': (root/'style.css').write_text('@import "https://example.com/a.css";',encoding='utf-8')
                with self.assertRaises((ValueError,FileNotFoundError)): bundle(root)

if __name__=='__main__': unittest.main()
