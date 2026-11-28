"""Check the v1.0.4 historical evidence in an isolated snapshot, not against changed UI.
Current production core hashes must still match. No prior evidence/hash rewritten.
"""
import hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
E=ROOT/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    scope=json.loads((E/'closure-proof-scope.json').read_text(encoding='utf-8'))
    production=scope['productionHashes']; verification=scope['verificationInputHashes']
    allowed={'studio-ui.js','tournament-ui.js'}
    for name,h in production.items():
        if sha(ROOT/name)!=h:raise RuntimeError('Current production hash drift: '+name)
    changed={name for name,h in verification.items() if sha(ROOT/name)!=h}
    if changed!=allowed:raise RuntimeError('Unexpected historical input drift: '+str(changed))
    for name in changed:
        if sha(E/'v104-controller-snapshot'/name)!=verification[name]:raise RuntimeError('Historical controller snapshot mismatch: '+name)
    with tempfile.TemporaryDirectory(prefix='quixo-history-') as d:
        stage=Path(d)/'snapshot';shutil.copytree(ROOT,stage,ignore=shutil.ignore_patterns('__pycache__','screenshots'))
        for name in changed:shutil.copy2(E/'v104-controller-snapshot'/name,stage/name)
        proc=subprocess.run([sys.executable,'expanded_closure_gate.py'],cwd=stage,capture_output=True,text=True,encoding='utf-8',timeout=30)
        print(proc.stdout+proc.stderr);proc.check_returncode()
    print('Historical 838-candidate evidence validated; current measured production sources unchanged. Changed controllers require separate current evidence.')
if __name__=='__main__':main()
