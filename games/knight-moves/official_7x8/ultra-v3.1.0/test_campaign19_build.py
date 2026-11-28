"""Concurrent publication and handled-signal fault tests for native builds."""
import os, shutil, subprocess, tempfile, time, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class NativePublication(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name)
  shutil.copyfile(os.environ.get('KM_TEST_BUILD_SCRIPT',ROOT/'native/build.sh'),self.d/'build.sh')
  self.old={n:('previous-'+n).encode() for n in ('knight-native','knight.wasm')}
  for n,b in self.old.items():(self.d/n).write_bytes(b)
  self.env=os.environ.copy();self.bin=self.d/'bin';self.bin.mkdir()
  self.env['PATH']=str(self.bin)+os.pathsep+self.env['PATH']
 def script(self,name,body):
  p=self.bin/name;p.write_text('#!/bin/sh\nset -eu\n'+body+'\n');p.chmod(0o755);return str(p)
 def compiler(self,name,body):
  return self.script(name,'while [ "$#" -gt 0 ]; do if [ "$1" = -o ]; then shift; out=$1; fi; shift; done\n'+body)
 def run_build(self,first,second,**kw):
  env={**self.env,'CXX':self.compiler('cc1',first),'CLANGXX':self.compiler('cc2',second)}
  return subprocess.run(['sh','build.sh'],cwd=self.d,env=env,capture_output=True,timeout=10,**kw)
 def preserved(self):
  self.assertEqual({n:(self.d/n).read_bytes() for n in self.old},self.old)
  self.assertFalse(list(self.d.glob('.km-native-build.*')))
 def test_signal_after_first_rename_rolls_back(self):
  mv=shutil.which('mv');self.script('mv',f'"{mv}" "$@"\ncase "$*" in *"/knight-native knight-native") kill -TERM "$PPID";; esac')
  q=self.run_build('printf new-native > "$out"','printf new-wasm > "$out"');self.assertNotEqual(q.returncode,0);self.preserved()
 def test_failed_second_rename_after_actual_publication_rolls_back_both(self):
  mv=shutil.which('mv');self.script('mv',f'"{mv}" "$@"\ncase "$*" in *"/knight.wasm knight.wasm") exit 13;; esac')
  q=self.run_build('printf new-native > "$out"','printf new-wasm > "$out"');self.assertNotEqual(q.returncode,0);self.preserved()
 def test_signal_after_second_rename_rolls_back_both(self):
  mv=shutil.which('mv');self.script('mv',f'"{mv}" "$@"\ncase "$*" in *"/knight.wasm knight.wasm") kill -TERM "$PPID";; esac')
  q=self.run_build('printf new-native > "$out"','printf new-wasm > "$out"');self.assertNotEqual(q.returncode,0);self.preserved()
 def test_failed_rollback_retains_lock_and_recovery_material(self):
  mv=shutil.which('mv');self.script('mv',f'case "$*" in *"/knight.wasm knight.wasm"|*"/previous-knight-native knight-native") exit 13;; esac\nexec "{mv}" "$@"')
  q=self.run_build('printf new-native > "$out"','printf new-wasm > "$out"');self.assertNotEqual(q.returncode,0);self.assertIn(b'rollback failed',q.stderr)
  self.assertTrue((self.d/'.km-native-build.lock').is_dir());stages=[x for x in self.d.glob('.km-native-build.*') if x.name!='.km-native-build.lock'];self.assertEqual(len(stages),1)
  self.assertEqual((stages[0]/'previous-knight-native').read_bytes(),self.old['knight-native']);self.assertEqual((self.d/'knight.wasm').read_bytes(),self.old['knight.wasm'])
  q2=self.run_build('printf other-native > "$out"','printf other-wasm > "$out"');self.assertNotEqual(q2.returncode,0);self.assertIn(b'locked',q2.stderr);self.assertEqual((stages[0]/'previous-knight-native').read_bytes(),self.old['knight-native'])
 def test_second_writer_cannot_publish_while_first_build_holds_lock(self):
  cc1=self.compiler('slow1','printf first-native > "$out"; touch started; while [ ! -f release ]; do sleep .02; done')
  cc2=self.compiler('slow2','printf first-wasm > "$out"')
  p=subprocess.Popen(['sh','build.sh'],cwd=self.d,env={**self.env,'CXX':cc1,'CLANGXX':cc2},stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  try:
   for _ in range(250):
    if (self.d/'started').exists():break
    time.sleep(.02)
   self.assertTrue((self.d/'started').exists())
   q=self.run_build('printf second-native > "$out"','printf second-wasm > "$out"');self.assertNotEqual(q.returncode,0);self.assertEqual({n:(self.d/n).read_bytes() for n in self.old},self.old)
  finally:
   (self.d/'release').touch();stdout,stderr=p.communicate(timeout=10)
  self.assertEqual(p.returncode,0,stderr);self.assertEqual((self.d/'knight-native').read_bytes(),b'first-native');self.assertEqual((self.d/'knight.wasm').read_bytes(),b'first-wasm');self.assertFalse(list(self.d.glob('.km-native-build.*')))
if __name__=='__main__':unittest.main()
