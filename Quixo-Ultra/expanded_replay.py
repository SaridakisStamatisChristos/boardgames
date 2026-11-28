"""Targeted isolated survivor replay. A bounded startup assertion is distinct from an outer timeout."""
from pathlib import Path
from bounded_process import run as bounded_run
import concurrent.futures, tempfile, subprocess, json, os, shutil, hashlib
ROOT=Path(__file__).resolve().parent; E=ROOT/'evidence'
SNAP={p.name:p.read_bytes() for p in ROOT.glob('*.js')}
BASE=(E/'expanded-baseline.json').read_bytes()
EXTRA={'engine.js':['mutation-small-search.test.js'],'bitboard.js':['mutation-small-search.test.js'],'advanced.js':['mutation-closure.test.js'],'tactical.js':['mutation-closure.test.js'],'studio.js':['mutation-closure.test.js'],'academy.js':['academy.test.js'],'tournament.js':['mutation-closure.test.js'],'visual.js':['visual-controller.test.js','expanded-visual.test.js']}
def replay(m):
    with tempfile.TemporaryDirectory(prefix='quixo-expanded-') as tmp:
        d=Path(tmp)
        for n,b in SNAP.items():(d/n).write_bytes(b)
        (d/'evidence').mkdir();(d/'evidence/expanded-baseline.json').write_bytes(BASE)
        p=d/m['file'];s=p.read_text();i,j=m['start'],m['end'];assert s[i:j]==m['old'];p.write_text(s[:i]+m['replacement']+s[j:])
        env={**os.environ,'QUIXO_TARGET_MODULE':m['file']}
        def test(args,timeout=12):
            try:
                p=bounded_run(['node','--test','--test-concurrency=1',*args],cwd=d,env=env,capture_output=True,text=True,timeout=timeout);out=p.stdout+p.stderr
                if p.returncode==0 and '# fail 0' in out:return 'survived',out
                if p.returncode==1 and 'not ok' in out and 'ERR_ASSERTION' in out and 'testTimeoutFailure' not in out:return 'killed',out
                return 'inconclusive',out
            except subprocess.TimeoutExpired:return 'timeout','outer runner timeout'
        # Fail fast before loading any mutated module in the Node main context.
        status,out=test(['--test-name-pattern=finite browser initialization','expanded-targets.test.js'],7)
        if status!='survived':return {**m,'replayStatus':status,'lane':'startup-assertion','replayOutput':out[-5000:]}
        status,out=test(['expanded-targets.test.js',*EXTRA[m['file']]],18)
        if status=='killed':return {**m,'replayStatus':status,'lane':'targeted-assertion','replayOutput':out[-5000:]}
        if status=='timeout':return {**m,'replayStatus':status,'lane':'targeted-assertion','replayOutput':out}
        if m['status']=='runtime-error':
            status,out=test(['expanded-contract.test.js'],18)
            return {**m,'replayStatus':status,'lane':'frozen-contract-assertion','replayOutput':out[-5000:]}
        return {**m,'replayStatus':status,'lane':'targeted-assertion','replayOutput':out[-5000:]}
if __name__=='__main__':
    rows=[json.loads(l) for l in (E/'expanded-results.jsonl').read_text().splitlines()];todo=[r for r in rows if r['status']!='killed'];print('replaying',len(todo),flush=True)
    with (E/'expanded-replays.jsonl').open('w',encoding='utf8') as f, concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(replay,todo),1):
            f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
            if i%20==0:print(i,flush=True)
    print('done',flush=True)
