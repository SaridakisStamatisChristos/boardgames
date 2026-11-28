"""Validate complete AST inventory and staged evidence. Never convert timeouts into kills or silently discard candidates."""
from pathlib import Path
import hashlib,json,collections
ROOT=Path(__file__).resolve().parent;E=ROOT/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf8'))
def lines(p):return [json.loads(l) for l in p.read_text(encoding='utf8').splitlines()]
def ident(r):return tuple(r[k] for k in ('file','start','end','old','replacement'))
def unique(rows):
    by={r['id']:r for r in rows};assert len(by)==len(rows),'duplicate mutation ID';return by

def main():
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    from mutation_closure_gate import check
    check()
    scope=load(E/'expanded-proof-scope.json')
    for name,h in scope['hashes'].items():assert sha(ROOT/name)==h,f'Pinned input drift: {name}'
    raw=load(E/'expanded-manifest-raw.json');all_keys={ident(x) for x in raw['selected']};assert len(all_keys)==raw['available']==838
    old=load(E/'closure-fixed-manifest.json');prior={ident(x) for x in old['selected']};assert len(prior)==128
    manifest=load(E/'expanded-manifest.json');expected=unique(manifest['selected']);new_keys={ident(x) for x in expected.values()}
    assert len(new_keys)==len(expected)==710 and not prior&new_keys and prior|new_keys==all_keys,'Inventory coverage drift'
    for name,h in manifest['sourceHashes'].items():assert sha(ROOT/name)==h,'Production source changed: '+name
    for r in expected.values():s=(ROOT/r['file']).read_text(encoding='utf8');assert s[r['start']:r['end']]==r['old'],'Stale candidate source'
    stage=unique(lines(E/'expanded-results.jsonl'));assert set(stage)==set(expected)
    assert all(ident(v)==ident(expected[k]) for k,v in stage.items())
    for r in stage.values():
        if r['status']=='killed':assert 'contract difference at' in r.get('error','') or 'contract count mismatch' in r.get('error',''),'Missing distinguishing observation'
    initial=collections.Counter(r['status'] for r in stage.values());status={k:v['status'] for k,v in stage.items()};stages=[dict(initial)]
    for file,key,out,complete in [('expanded-replays.jsonl','replayStatus','replayOutput',True),('expanded-stage2.jsonl','stage2Status','stage2Output',True),('expanded-stage3.jsonl','stage3Status','stage3Output',False)]:
        replay=unique(lines(E/file));pending={k for k,v in status.items() if v!='killed'}
        assert (set(replay)==pending if complete else set(replay)<=pending),'Replay scope mismatch'
        for k,r in replay.items():
            assert ident(r)==ident(expected[k]);assert r[key] in ('killed','survived','timeout','inconclusive')
            if r[key]=='killed':assert 'ERR_ASSERTION' in r[out] and 'not ok' in r[out],'No explicit assertion failure'
            status[k]=r[key]
        stages.append(dict(collections.Counter(status.values())))
    eq=set(scope['equivalent']);killed={k for k,v in status.items() if v=='killed'};survived={k for k,v in status.items() if v=='survived'}
    assert survived==eq and len(eq)==18 and len(killed)==692 and killed|survived==set(expected),'Unclosed outcomes'
    arithmetic=load(E/'expanded-equivalence-finite.txt');assert arithmetic['masks']==2**25 and arithmetic['maskComparisons']==2**26 and arithmetic['geometryMoves']==44 and arithmetic['transformedCodes']==352 and arithmetic['catalogEntries']==132
    prior_result=load(E/'closure-gate-results.json');assert prior_result['killed']==119 and prior_result['equivalenceReviewed']==9
    modules=collections.defaultdict(lambda:collections.Counter())
    for k,v in status.items():modules[expected[k]['file']]['detected' if v=='killed' else 'equivalent']+=1
    old_eq=set(prior_result['equivalentIds'])
    for r in old['selected']:modules[r['file']]['equivalent' if r['id'] in old_eq else 'detected']+=1
    result={'total':838,'detected':811,'equivalent':27,'unresolved':0,'rawRate':811/838,'adjustedRate':1.0,'original':prior_result,'expandedStages':stages,'byModule':{k:dict(v) for k,v in modules.items()},'expandedEquivalentIds':sorted(eq),'scope':'exact generated inventory across eight modules; analytical equivalence under source-pinned documented domain; not arbitrary mutant classes or all application JS'}
    (E/'expanded-closure-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
