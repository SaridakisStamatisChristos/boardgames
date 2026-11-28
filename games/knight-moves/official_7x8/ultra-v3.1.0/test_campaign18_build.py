"""Failure-injected native builds: no partial compiler output publication."""
import os, shutil, subprocess, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class NativeBuild(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name)
  shutil.copy2(ROOT/'native/build.sh',self.d/'build.sh')
  self.old={n:('previous-'+n).encode() for n in ('knight-native','knight.wasm')}
  for n,b in self.old.items():(self.d/n).write_bytes(b)
 def compiler(self,name,body):
  p=self.d/name;p.write_text('#!/bin/sh\nset -eu\nwhile [ "$#" -gt 0 ]; do if [ "$1" = -o ]; then shift; out=$1; fi; shift; done\n'+body+'\n');p.chmod(0o755);return str(p)
 def invoke(self,first='printf new-native > "$out"; chmod +x "$out"',second='printf new-wasm > "$out"',extra=None):
  env={**os.environ,'CXX':self.compiler('cc1',first),'CLANGXX':self.compiler('cc2',second),**(extra or {})}
  return subprocess.run(['sh','build.sh'],cwd=self.d,env=env,capture_output=True,timeout=10)
 def preserved(self):
  self.assertEqual({n:(self.d/n).read_bytes() for n in self.old},self.old)
  self.assertFalse(list(self.d.glob('.km-native-build.*')))
 def test_partial_first_and_second_compiler(self):
  for first,second in [('printf partial > "$out"; exit 9','exit 99'),('printf new-native > "$out"','printf partial > "$out"; exit 9'),('printf new-native > "$out"','exit 0'),('printf new-native > "$out"','touch "$out"')]:
   with self.subTest(first=first,second=second):
    q=self.invoke(first,second);self.assertNotEqual(q.returncode,0);self.preserved()
 def test_success(self):
  q=self.invoke();self.assertEqual(q.returncode,0,q.stderr);self.assertEqual((self.d/'knight-native').read_bytes(),b'new-native');self.assertEqual((self.d/'knight.wasm').read_bytes(),b'new-wasm');self.assertTrue(os.access(self.d/'knight-native',os.X_OK));self.assertFalse(list(self.d.glob('.km-native-build.*')))
 def test_reject_symlink_and_directory(self):
  target=self.d/'target';target.write_bytes(b'protected');wasm=self.d/'knight.wasm';wasm.unlink();wasm.symlink_to(target)
  q=self.invoke();self.assertNotEqual(q.returncode,0);self.assertTrue(wasm.is_symlink());self.assertEqual(target.read_bytes(),b'protected');self.assertEqual((self.d/'knight-native').read_bytes(),self.old['knight-native']);wasm.unlink();wasm.mkdir()
  q=self.invoke();self.assertNotEqual(q.returncode,0);self.assertTrue(wasm.is_dir());self.assertFalse(list(wasm.iterdir()));self.assertFalse(list(self.d.glob('.km-native-build.*')))
 def test_second_publication_failure_rolls_back_first(self):
  bin=self.d/'bin';bin.mkdir();mv=bin/'mv';real=shutil.which('mv');mv.write_text(f'#!/bin/sh\nfor arg in "$@"; do if [ "$arg" = knight.wasm ]; then exit 13; fi; done\nexec "{real}" "$@"\n');mv.chmod(0o755)
  env={'PATH':str(bin)+os.pathsep+os.environ['PATH']};q=self.invoke(extra=env);self.assertNotEqual(q.returncode,0);self.preserved()
  # A first build must not leave a lone executable after failed publication.
  for n in self.old:(self.d/n).unlink()
  q=self.invoke(extra=env);self.assertNotEqual(q.returncode,0);self.assertFalse(any((self.d/n).exists() for n in self.old));self.assertFalse(list(self.d.glob('.km-native-build.*')))
if __name__=='__main__':unittest.main()
