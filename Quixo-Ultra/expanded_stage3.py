"""Final targeted replays for nine remaining non-equivalence candidates."""
from pathlib import Path
from bounded_process import run as bounded_run
import concurrent.futures,tempfile,subprocess,json,os
ROOT=Path(__file__).resolve().parent;E=ROOT/'evidence';SNAP={p.name:p.read_bytes() for p in ROOT.glob('*.js')}
ids={f'expanded-tournament-{n}' for n in [18,72,83,109,123,129,141,143,153,173]}
rows=[json.loads(l) for l in (E/'expanded-stage2.jsonl').read_text().splitlines()];todo=[r for r in rows if r['id'] in ids];assert len(todo)==len(ids)
def replay(m):
    with tempfile.TemporaryDirectory(prefix='quixo-final-target-') as tmp:
        d=Path(tmp)
        for n,b in SNAP.items():(d/n).write_bytes(b)
        p=d/m['file'];s=p.read_text();i,j=m['start'],m['end'];assert s[i:j]==m['old'];p.write_text(s[:i]+m['replacement']+s[j:]);env={**os.environ,'QUIXO_TARGET_MODULE':m['file']}
        patterns={18:'never accepts a truncated',72:'exact deadline',83:'PRNG',109:'malformed report',123:'never accepts a truncated',129:'never accepts a truncated',141:'PRNG',143:'malformed report',153:'malformed report',173:'malformed report'}
        n=int(m['id'].split('-')[-1]);
        try:
            p=bounded_run(['node','--test',f'--test-name-pattern={patterns[n]}','expanded-final-targets.test.js'],cwd=d,env=env,capture_output=True,text=True,timeout=12);out=p.stdout+p.stderr
            status='killed' if p.returncode==1 and 'ERR_ASSERTION' in out and 'not ok' in out else 'survived' if p.returncode==0 and '# fail 0' in out else 'inconclusive'
        except subprocess.TimeoutExpired:status='timeout';out='outer runner timeout'
        return {**m,'stage3Status':status,'stage3Output':out}
with (E/'expanded-stage3.jsonl').open('w',encoding='utf8') as f,concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    for r in pool.map(replay,todo):f.write(json.dumps(r,separators=(',',':'))+'\n');print(r['id'],r['stage3Status'])
