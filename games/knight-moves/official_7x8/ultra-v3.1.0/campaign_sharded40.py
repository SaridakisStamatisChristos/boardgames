"""Reproduce physical-shard campaigns and retain verified measurements."""
import json
import sys
import time
from pathlib import Path
from sharded40 import run
from audit_sharded40 import audit
from test_sharded40 import build,comparison

def main(root):
    root=Path(root)
    root.mkdir(parents=True,exist_ok=True)
    rows=[]
    for geometry in ('queen','straight'):
        for limit in (1000,5000):
            graph=root/('%s-%d.db'%(geometry,limit))
            if graph.exists():
                raise ValueError('fresh campaign required')
            start=time.perf_counter()
            ref=build(graph,geometry,limit,4)
            base_ms=(time.perf_counter()-start)*1000
            for n in (1,4):
                folder=root/('%s-%d-%d'%(geometry,limit,n))
                start=time.perf_counter()
                result=run(graph,folder,n,max_rounds=1)
                checkpoint=result['round']
                result=run(graph,folder,n)
                elapsed=(time.perf_counter()-start)*1000
                assert result['done'] and result['counts']==ref['counts']
                start=time.perf_counter()
                verified=audit(graph,folder)
                audit_ms=(time.perf_counter()-start)*1000
                assert all(verified[k]==v for k,v in result.items())
                comparison(graph,folder,n)
                row=dict(geometry=geometry,states=limit,shards=n,checkpoint=checkpoint,
                         result=verified,graph_and_reference_ms=base_ms,sharded_ms=elapsed,
                         audit_ms=audit_ms,shard_bytes=sum(f.stat().st_size for f in folder.glob('shard-*.db')),
                         message_bytes=sum(f.stat().st_size for f in folder.glob('round-*/*.jsonl')))
                rows.append(row)
                print(json.dumps(row),flush=True)
                (root/'summary.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':
    main(sys.argv[1])
