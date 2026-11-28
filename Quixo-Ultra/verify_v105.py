"""Current release verification. Historical mutation closure stays source-pinned to v1.0.4."""
import argparse,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--browser',action='store_true');p.add_argument('--ui-mutations',action='store_true');p.add_argument('--matrix',action='store_true');a=p.parse_args()
def run(*args,timeout=240):
    subprocess.run([sys.executable,*args],cwd=ROOT,check=True,timeout=timeout)
run('verify_release.py');run('verify_inherited_mutation.py');run('bounded_process_test.py');run('ui_protocol_test.py','--output','evidence/ui-protocol-final.json');run('ui_double_fault.py')
if a.ui_mutations:run('ui_mutation.py');print('UI mutation outcomes are reported, not automatically classified as equivalent.')
if a.browser:run('browser_regression.py',timeout=900)
if a.matrix:run('browser_matrix_test.py',timeout=300);print('Inspect individual native-storage and browser statuses; unavailable is not pass.')
