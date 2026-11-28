"""Stratified AST-generated mutation campaign; isolated copies, bounded execution, evidence for every mutant."""
from pathlib import Path
import concurrent.futures, json, shutil, subprocess, tempfile, os, hashlib
ROOT=Path(__file__).resolve().parent
E=ROOT/'evidence';E.mkdir(exist_ok=True)
# Full fast suite runs on every mutant: independent rules/search oracle, tactical reference, real browser module loading,
# Academy, tournament, and visual geometry. Survivors are deliberately retained for follow-up.
TESTS=['verification.test.js','verification-boundary.test.js','visual-controller.test.js','repair-metrics.test.js','mutation-closure.test.js','mutation-small-search.test.js']
# Freeze byte-identical inputs once before workers start.
SNAPSHOT={p.name:p.read_bytes() for p in ROOT.glob('*.js')}
def node(args,root,timeout):return subprocess.run(['node',*args],cwd=root,text=True,capture_output=True,encoding='utf-8',timeout=timeout)
def run(m):
    with tempfile.TemporaryDirectory(prefix='quixo-ast-') as tmp:
        d=Path(tmp)
        for name,data in SNAPSHOT.items():(d/name).write_bytes(data)
        p=d/m['file'];s=p.read_text(encoding='utf-8');start,end=m['start'],m['end'];assert s[start:end]==m['old'],m
        p.write_text(s[:start]+m['replacement']+s[end:],encoding='utf-8')
        try:
            check=node(['--check',m['file']],d,5)
            if check.returncode:return {**m,'status':'invalid','output':check.stderr[-1500:]}
            if m['file'] in ('engine.js','bitboard.js'):
                pre=node(['--test','mutation-startup.test.js'],d,15)
                if pre.returncode==1 and 'ERR_ASSERTION' in pre.stdout and 'not ok' in pre.stdout:
                    return {**m,'status':'killed','exit':pre.returncode,'output':pre.stdout+pre.stderr}
                if pre.returncode:return {**m,'status':'inconclusive','output':pre.stdout+pre.stderr}
            r=node(['--test','--test-concurrency=1','--test-timeout=20000',*TESTS],d,90);out=r.stdout+r.stderr
            # Distinguish an observed test failure from runner/OS failure. Syntax faults are not credited.
            if 'testTimeoutFailure' in out or 'cancelledByParent' in out:status='timeout'
            elif r.returncode==0 and '# fail 0' in out:status='survived'
            elif 'not ok' in out and '# fail ' in out and 'SyntaxError' not in out:status='killed'
            else:status='inconclusive'
            return {**m,'status':status,'exit':r.returncode,'output':out[-2500:] if status!='survived' else out[-300:]}
        except subprocess.TimeoutExpired:return {**m,'status':'timeout'}
if __name__=='__main__':
    baseline=node(['--test','--test-concurrency=1','mutation-startup.test.js',*TESTS],ROOT,90);assert baseline.returncode==0,baseline.stdout+baseline.stderr
    manifest=json.loads(Path(os.environ['QUIXO_MUTATION_MANIFEST']).read_text()) if os.getenv('QUIXO_MUTATION_MANIFEST') else json.loads(node(['mutation-candidates.js',os.getenv('QUIXO_MUTANTS_PER_FILE','16')],ROOT,10).stdout)
    manifest['sourceHashes']={n:hashlib.sha256(b).hexdigest() for n,b in SNAPSHOT.items()}
    manifest['testFiles']=TESTS
    (E/'mutation-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.getenv('QUIXO_MUTATION_WORKERS','2'))) as pool:
        for r in pool.map(run,manifest['selected']):
            rows.append(r);print(r['id'],r['family'],r['status'],flush=True)
            (E/'automated-mutations.json').write_text(json.dumps(rows,indent=2)+'\n')
    print({s:sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})},flush=True)
