"""Second replay: source-pinned white-box observations, bounded searches and failure contracts."""
from pathlib import Path
from bounded_process import run as bounded_run
import concurrent.futures,tempfile,subprocess,json,os
ROOT=Path(__file__).resolve().parent;E=ROOT/'evidence';SNAP={p.name:p.read_bytes() for p in ROOT.glob('*.js')};BASE=(E/'expanded-baseline.json').read_bytes()
def replay(m):
    with tempfile.TemporaryDirectory(prefix='quixo-whitebox-') as tmp:
        d=Path(tmp)
        for n,b in SNAP.items():(d/n).write_bytes(b)
        (d/'evidence').mkdir();(d/'evidence/expanded-baseline.json').write_bytes(BASE)
        p=d/m['file'];s=p.read_text();i,j=m['start'],m['end'];assert s[i:j]==m['old'];p.write_text(s[:i]+m['replacement']+s[j:]);env={**os.environ,'QUIXO_TARGET_MODULE':m['file']}
        def test(args,timeout=12):
            try:
                p=bounded_run(['node','--test','--test-concurrency=1',*args],cwd=d,env=env,capture_output=True,text=True,timeout=timeout);out=p.stdout+p.stderr
                if p.returncode==0 and '# fail 0' in out:return 'survived',out
                if p.returncode==1 and 'not ok' in out and 'ERR_ASSERTION' in out and 'testTimeoutFailure' not in out:return 'killed',out
                return 'inconclusive',out
            except subprocess.TimeoutExpired:return 'timeout','outer runner timeout'
        lanes=[('startup',['--test-name-pattern=finite browser initialization','expanded-targets.test.js'])]
        if m['file']=='tournament.js':lanes.append(('bounded-search',['--test-name-pattern=bounded constant-clock','expanded-whitebox.test.js']))
        lanes.append(('whitebox',['expanded-whitebox.test.js']))
        lanes.append(('boundary',['expanded-targets.test.js']+(['expanded-visual.test.js','visual-controller.test.js'] if m['file']=='visual.js' else [])))
        for name,args in lanes:
            status,out=test(args)
            if status=='killed':return {**m,'stage2Status':status,'stage2Lane':name,'stage2Output':out[-6000:]}
            if status=='timeout':return {**m,'stage2Status':status,'stage2Lane':name,'stage2Output':out}
            if status=='inconclusive':
                return {**m,'stage2Status':status,'stage2Lane':name,'stage2Output':out[-6000:]}
        return {**m,'stage2Status':'survived','stage2Lane':'all','stage2Output':out[-2000:]}
if __name__=='__main__':
    rows=[json.loads(l) for l in (E/'expanded-replays.jsonl').read_text().splitlines()];todo=[r for r in rows if r['replayStatus']!='killed'];print('replaying',len(todo),flush=True)
    with (E/'expanded-stage2.jsonl').open('w',encoding='utf8') as f, concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(replay,todo),1):
            f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
            if i%10==0:print(i,flush=True)
    print('done',flush=True)
