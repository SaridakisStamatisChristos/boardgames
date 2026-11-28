"""Compare surviving mutants with a precomputed deterministic behavior fingerprint. Does not conflate drift with correctness."""
import concurrent.futures,hashlib,json,shutil,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent; E=ROOT/'evidence'; rows=json.loads((E/'automated-mutations.json').read_text()); survivors=[m for m in rows if m['status']=='survived']
# Avoid altering the score from the assertion-based campaign. A behavioral difference may be legitimate search-order variation.
def execute(root,file):
    p=subprocess.run(['node','survivor_probe.js',file],cwd=root,capture_output=True,timeout=40)
    if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace'))
    return hashlib.sha256(p.stdout).hexdigest()
files=sorted({m['file'] for m in survivors});base={f:execute(ROOT,f) for f in files}
def run(m):
    with tempfile.TemporaryDirectory(prefix='quixo-survivor-') as td:
        d=Path(td)
        for p in ROOT.glob('*.js'):shutil.copy2(p,d/p.name)
        p=d/m['file'];s=p.read_text();i,j=m['start'],m['end'];assert s[i:j]==m['old'];p.write_text(s[:i]+m['replacement']+s[j:]);
        try:h=execute(d,m['file']);return {'id':m['id'],'file':m['file'],'baseline':base[m['file']],'mutant':h,'status':'different' if h!=base[m['file']] else 'same-on-probe'}
        except Exception as e:return {'id':m['id'],'file':m['file'],'status':'inconclusive','error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    results=[]
    for r in pool.map(run,survivors):
        results.append(r);print(r['id'],r['status'],flush=True);(E/'survivor-probe.json').write_text(json.dumps(results,indent=2)+'\n')
