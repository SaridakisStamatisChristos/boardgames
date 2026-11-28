"""Real OS file-size exhaustion: preserve prior game/model outputs. Also inject rename errors."""
from pathlib import Path
import tempfile,subprocess,os,sys,resource,signal,shutil,json,unittest
from unittest.mock import patch
from atomic_write import atomic_text
ROOT=Path(__file__).resolve().parent
class Atomic(unittest.TestCase):
 def test_atomic_text(self):
  with tempfile.TemporaryDirectory() as name:
   d=Path(name);p=d/'model.json';atomic_text(p,'old');p.chmod(0o640);atomic_text(p,'new');self.assertEqual(p.read_text(),'new');self.assertEqual(p.stat().st_mode&0o777,0o640)
   with patch('atomic_write.os.replace',side_effect=OSError('rename failed')):
    with self.assertRaisesRegex(OSError,'rename failed'):atomic_text(p,'bad')
   self.assertEqual(p.read_text(),'new');self.assertEqual(list(d.iterdir()),[p]);link=d/'link';link.symlink_to(p)
   for q in (link,d):
    with self.assertRaises(ValueError):atomic_text(q,'bad')
   self.assertTrue(link.is_symlink());self.assertEqual(p.read_text(),'new')
 def test_real_file_size_limit(self):
  with tempfile.TemporaryDirectory() as name:
   d=Path(name)
   for file in ('build.js','io_guard.js','template.html','engine.js','advanced.js','ultra.js','ui.js','model.json','opening-book.json','policy-model.json','KnightMoves.html','atomic_write.py'):
    shutil.copyfile(ROOT/file,d/file)
   (d/'native').mkdir();shutil.copyfile(ROOT/'native/knight.wasm',d/'native/knight.wasm')
   def limit():
    signal.signal(signal.SIGXFSZ,signal.SIG_IGN);resource.setrlimit(resource.RLIMIT_FSIZE,(2048,2048))
   f=d/'KnightMoves.html';before=f.read_bytes();p=subprocess.run(['node','build.js'],cwd=d,preexec_fn=limit,capture_output=True,timeout=10);self.assertNotEqual(p.returncode,0);self.assertEqual(before,f.read_bytes());self.assertFalse(list(d.glob('.km-write-*')))
   model=d/'output-model.json';model.write_text('old model');p2=subprocess.run([sys.executable,'-c','from atomic_write import atomic_text;atomic_text("output-model.json","x"*5000)'],cwd=d,preexec_fn=limit,capture_output=True,timeout=10);self.assertNotEqual(p2.returncode,0);self.assertEqual(model.read_text(),'old model');self.assertFalse(list(d.glob('.km-write-*')))
   # Build output cannot alias source through a hard link.
   f.unlink();os.link(d/'engine.js',f);old=(d/'engine.js').read_bytes();p3=subprocess.run(['node','build.js'],cwd=d,capture_output=True,timeout=10);self.assertNotEqual(p3.returncode,0);self.assertEqual((d/'engine.js').read_bytes(),old);self.assertIn(b'aliases input',p3.stderr)
   print(json.dumps({'limit_bytes':2048,'standalone_bytes':len(before),'standalone_preserved':True,'python_model_preserved':True,'hardlink_source_preserved':True,'temp_files_after_failure':0}))
if __name__=='__main__':unittest.main()
