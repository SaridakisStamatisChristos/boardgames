"""Independent replay of all strategy configurations and bounded oracle comparison."""
import json
import sys
from pathlib import Path
from audit_tablebase29 import need
from audit_proof_number40 import history, bounded
from audit_targeted_pns40 import audit as audit_tree
from audit_dag_pns40 import audit as audit_dag

def campaign(file):
    rows=json.loads(Path(file).read_text())
    groups={}
    checks=thresholds=certificates=0
    for row in rows:
        c=row['proof']
        mode=row['mode']
        need(mode in ('guided','normalized','memo'),'unknown configuration')
        if mode=='guided':
            v=audit_tree(c)
        else:
            need(c['algorithm']=='memoized-targeted-strategy' and c['memo'] is (mode=='memo'),'wrong memo configuration')
            v=audit_dag(c)
        need(v['result']==row['result'],'result mismatch')
        g=(row['id'],c['depth'],c['budget'])
        old,seen,query=groups.get(g,([-1,1],set(),(c['state'],c['history'])))
        need(query==(c['state'],c['history']),'cross-configuration query drift')
        need(mode not in seen,'duplicate mode')
        seen.add(mode)
        merged=[max(old[0],v['bounds'][0]),min(old[1],v['bounds'][1])]
        need(merged[0]<=merged[1],'contradictory certified intervals')
        groups[g]=merged,seen,query
        certificates+=c['result']!='unknown'
        thresholds+=len(c['certificates'])
        if c['depth']<=2:
            s,h=history(c)
            w,n=bounded(s,h,c['depth'])
            exact={'win':w,'nonloss':n}
            outcome='win' if w is True else 'loss' if n is False else 'draw' if w is False and n is True else 'unknown'
            for cert in c['certificates']:
                need(exact[cert['goal']] is cert['truth'],'oracle threshold disagreement')
            need(c['result']==outcome or (not row['completeBudget'] and c['result']=='unknown'),'oracle result mismatch')
            checks+=1
    need(len(rows)==174 and len(groups)==58,'campaign cardinality')
    need(all(seen=={'guided','normalized','memo'} for _,seen,_ in groups.values()),'missing ablation')
    return dict(queries=len(rows),groups=len(groups),certificates=certificates,thresholds=thresholds,oracleChecks=checks)

if __name__=='__main__':
    print(json.dumps(campaign(sys.argv[1]),sort_keys=True))
