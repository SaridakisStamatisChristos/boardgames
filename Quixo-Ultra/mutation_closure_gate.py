"""Evidence gate for the original fixed AST sample. Never reclassify equivalence as a raw kill."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent; E=ROOT/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def identity(r):return tuple(r[k] for k in ('id','file','start','end','old','replacement'))
def check():
    if not __debug__:raise RuntimeError("Gate requires assertions enabled")
    scope=load(E/'closure-proof-scope.json'); manifest=E/'closure-fixed-manifest.json'; assert sha(manifest)==scope['manifestSha256'],'Manifest drift'
    for name,h in scope['productionHashes'].items():assert sha(ROOT/name)==h,f'Proof invalidated: {name}'
    for name,h in scope['verificationInputHashes'].items():assert sha(ROOT/name)==h,f'Verification input changed: {name}'
    for name,h in scope['evidenceHashes'].items():assert sha(E/name)==h,f'Evidence changed: {name}'
    assert sha(ROOT/'mutation_equivalence.md')==scope['equivalenceReviewSha256'],'Equivalence review changed'
    selected=load(manifest)['selected']; expected={r['id']:identity(r) for r in selected};assert len(expected)==len(selected)==128
    rows=load(E/'closure-full-replay.json');assert len(rows)==len({r['id'] for r in rows})==128
    assert {r['id']:identity(r) for r in rows}==expected,'Campaign drift'
    by={r['id']:r for r in rows}; retry=load(E/'closure-timeout-replays.json')
    for r in retry:
        assert identity(r)==expected[r['id']] and by[r['id']]['status']=='timeout','Invalid retry'
        assert r['status']=='killed' and r['exit']==1 and 'ERR_ASSERTION' in r['output'],'Retry not a test assertion failure'
        by[r['id']]=r
    equivalent={r['id']:identity(r) for r in scope['equivalent']};assert all(expected[k]==v for k,v in equivalent.items())
    killed={k for k,r in by.items() if r['status']=='killed'};survived={k for k,r in by.items() if r['status']=='survived'}
    assert survived==set(equivalent) and len(killed)==119 and killed|survived==set(expected),'Unclosed mutation outcomes'
    result={'selected':128,'killed':len(killed),'rawSurvivors':len(survived),'equivalenceReviewed':len(equivalent),'unresolved':0,'rawKillRate':len(killed)/128,'adjustedKillRate':len(killed)/(128-len(equivalent)),'isolatedTimeoutReplays':len(retry),'equivalentIds':sorted(survived),'scope':'fixed 128-mutant sample; proof scope pinned to source hashes'}
    (E/'closure-gate-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':check()
