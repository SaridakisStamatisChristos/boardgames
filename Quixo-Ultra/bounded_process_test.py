"""Regression: timed-out parent must not leave a running descendant."""
import os,sys,time,tempfile,subprocess,unittest
from pathlib import Path
from bounded_process import run
class BoundedProcess(unittest.TestCase):
    def test_normal_exit_and_output(self):
        p=run([sys.executable,'-c','print(123)'],timeout=5,capture_output=True,text=True)
        self.assertEqual(p.returncode,0);self.assertEqual(p.stdout.strip(),'123')
    def test_timeout_cleans_descendant(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'heartbeat'
            child='import time,sys; from pathlib import Path; p=Path(sys.argv[1]);\nwhile True: p.write_text(str(time.monotonic()));time.sleep(.03)'
            parent='import subprocess,sys,time;subprocess.Popen([sys.executable,"-c",sys.argv[1],sys.argv[2]]);time.sleep(30)'
            with self.assertRaises(subprocess.TimeoutExpired):run([sys.executable,'-c',parent,child,str(p)],timeout=4,capture_output=True,text=True)
            self.assertTrue(p.exists(),'descendant did not start');before=p.read_text();time.sleep(.25);self.assertEqual(p.read_text(),before,'descendant survived timeout')
if __name__=='__main__':unittest.main()
