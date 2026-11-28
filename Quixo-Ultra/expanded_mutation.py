"""Full AST enumeration with immutable baseline contracts; incremental JSONL, no timeout credit."""
from pathlib import Path
from bounded_process import run as bounded_run
import hashlib, json, subprocess, concurrent.futures, os
ROOT=Path(__file__).resolve().parent; E=ROOT/'evidence'; E.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,timeout=10,env=None):return bounded_run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=timeout,env=env)
def ident(m):return tuple(m[k] for k in ('file','start','end','old','replacement'))
def probe(m):
    try:
        p=run(['node','expanded-probe.js',m['file'],json.dumps(m,separators=(',',':'))],12)
        if p.returncode:return {**m,'status':'inconclusive','error':p.stderr[-1000:]}
        r=json.loads(p.stdout);status=r.pop('status'); status={'observed':'survived','distinguished':'killed'}.get(status,status)
        return {**m,**r,'status':status}
    except (subprocess.TimeoutExpired,ValueError) as e:return {**m,'status':'timeout' if isinstance(e,subprocess.TimeoutExpired) else 'inconclusive','error':str(e)}
if __name__=='__main__':
    manifest=json.loads(run(['node','mutation-candidates.js','9999']).stdout);old=json.loads((E/'closure-fixed-manifest.json').read_text())['selected']; old_keys={ident(x) for x in old}; assert len(old_keys)==128
    remaining=[x for x in manifest['selected'] if ident(x) not in old_keys];assert len(remaining)==710
    for x in remaining:x['id']='expanded-'+x['id']
    manifest['selected']=remaining;manifest['sourceHashes']={x['file']:sha(ROOT/x['file']) for x in remaining};manifest['probeHash']=sha(ROOT/'expanded-probe.js');manifest['priorSample']=128
    (E/'expanded-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    baseline={}
    for f in manifest['sourceHashes']:
        p=run(['node','expanded-probe.js',f],10,{**os.environ,'QUIXO_PROBE_ROWS':'1'});p.check_returncode();baseline[f]=json.loads(p.stdout);assert baseline[f]['status']=='observed',baseline[f]
    (E/'expanded-baseline.json').write_text(json.dumps(baseline,separators=(',',':'))+'\n')
    with (E/'expanded-results.jsonl').open('w',encoding='utf-8') as out,concurrent.futures.ThreadPoolExecutor(max_workers=int(os.getenv('QUIXO_EXPANDED_WORKERS','4'))) as pool:
        futures={pool.submit(probe,m):m for m in remaining};counts={}
        for f in concurrent.futures.as_completed(futures):
            r=f.result();out.write(json.dumps(r,separators=(',',':'))+'\n');out.flush();counts[r['status']]=counts.get(r['status'],0)+1
            if sum(counts.values())%25==0:print(sum(counts.values()),counts,flush=True)
    print(counts,flush=True)
