"""Independent rules verification of sparse ranked proofs and exact-history proof DAGs.
Does not import or execute the JS search, and does not trust frontier labels or rank metadata.
"""
from collections import Counter
from pathlib import Path
import json, sys
from game_records import board, goal, receivers, knight, step, outcome, audit_game

BOARD_RULE = 'unlimited play; infinite play is draw; no repetition adjudication'
LIVE_RULE = 'goal/no-moves before threefold repetition'

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(s):
    blocks, balls, p, g = s
    return ':'.join([g, str(p), ','.join(map(str, balls)), *[','.join(map(str, x)) for x in blocks]])

def parse(k):
    g,t,b,a,c = k.split(':')
    s = board(dict(blocks=[list(map(int,a.split(','))),list(map(int,c.split(',')))], balls=list(map(int,b.split(','))), turn=int(t), geometry=g))
    need(key(s)==k,'Noncanonical key')
    return s

def moves(s):
    blocks, balls, p, _ = s
    if any(goal(i,balls[i]) for i in (0,1)):
        return []
    occupied = set(blocks[0]+blocks[1])
    return [dict(kind='pass', **{'from':balls[p], 'to':b}) for b in sorted(receivers(s))] + [dict(kind='block', **{'from':a, 'to':b}) for a in blocks[p] if a!=balls[p] for b in range(56) if b not in occupied and knight(a,b)]

def term(s, counts=None):
    w,r=outcome(s,counts if counts is not None else Counter())
    return None if r=='ply cap' else 'draw' if w is None else 'win' if w==s[2] else 'loss'

def audit_board(t):
    need(t['version']==1 and t['rule']==BOARD_RULE and type(t['closed']) is bool,'Invalid board format')
    entries=t['entries']; edges=0; labels=Counter()
    for k,e in entries.items():
        s=parse(k); v=e['value']; r=e['rank']; labels[v]+=1
        need(v in ('win','loss','draw') and (r is None and t['closed'] if v=='draw' else type(r) is int and r>=0),'Bad rank/value')
        terminal=term(s)
        if terminal is not None:
            need(v==terminal and r==0,'Wrong terminal'); continue
        children=[entries.get(key(step(s,m))) for m in moves(s)]; edges+=len(children)
        need(not t['closed'] or all(children),'False closure')
        if v=='win': need(any(c and c['value']=='loss' and c['rank']<r for c in children),'Win without decreasing witness')
        elif v=='loss': need(all(c and c['value']=='win' and c['rank']<r for c in children),'Loss without complete decreasing proof')
        else: need(all(c and c['value']!='loss' for c in children) and any(c['value']=='draw' for c in children),'Invalid draw strategy')
    if t['closed']: need(bool(t['roots']) and all(k in entries for k in t['roots']),'Missing root')
    return {'certified':len(entries),'labels':dict(labels),'checked_edges':edges}

def audit_proof(c):
    need(c['version']==1 and c['rule']==LIVE_RULE and c['result'] in ('win','loss','draw','unknown'),'Bad proof format')
    s=board(c['state']); hist=c['history']; depth=c['depth']; entries=c['entries']; counts=Counter(); previous=None
    need(type(depth) is int and 0<=depth<=12 and 1<=len(hist)<=10001 and hist[-1]==key(s),'Invalid proof history')
    need(type(c['visited']) is int and type(c['budget']) is int and len(entries)<=c['visited']<=c['budget']<=200000 and c['visited']>=1,'Invalid proof size')
    for k in hist:
        q=parse(k)
        if previous is not None: need(term(previous,counts) is None and any(step(previous,m)==q for m in moves(previous)),'Illegal history transition')
        counts[q]+=1; previous=q
    if c['result']=='unknown':
        need(c['root'] is None and not entries,'Unknown is not a certificate');return {'nodes':0,'edges':0,'result':'unknown'}
    seen={}; edges=0
    def mid(m): return m['kind'],m['from'],m['to']
    def visit(q,d,i):
        nonlocal edges
        need(type(i) is int and 0<=i<len(entries),'Invalid reference')
        n=entries[i]; ctx=(q,d,frozenset(counts.items()));v=n['value'];cs=n['children']
        need(n['key']==key(q) and v in ('win','loss','draw') and isinstance(cs,list),'Bad proof node')
        if i in seen: need(seen[i]==ctx,'Reused node in wrong context');return v
        seen[i]=ctx; terminal=term(q,counts)
        if terminal is not None: need(v==terminal and not cs,'Bad terminal certificate');return v
        need(d>0,'Unproved frontier')
        if v=='win':need(len(cs)==1,'Win must have one witness')
        else:need(len(cs)==len(moves(q)) and {mid(x['move']) for x in cs}=={mid(m) for m in moves(q)},'Incomplete universal proof')
        vals=[]
        for x in cs:
            child=step(q,x['move']); counts[child]+=1; edges+=1
            try: vals.append(visit(child,d-1,x['id']))
            finally:
                counts[child]-=1
                if counts[child]==0: del counts[child]
        expected='win' if 'loss' in vals else 'draw' if 'draw' in vals else 'loss'
        need(v==expected,'Invalid minimax');return v
    need(visit(s,depth,c['root'])==c['result'] and len(seen)==len(entries),'Bad root or unused proof nodes')
    return {'nodes':len(seen),'edges':edges,'result':c['result']}

def bounded_minimax(s, counts, depth):
    t=term(s,counts)
    if t is not None:return t
    if depth==0:return 'unknown'
    values=[]
    for m in moves(s):
        q=step(s,m); counts[q]+=1
        try: values.append(bounded_minimax(q,counts,depth-1))
        finally:
            counts[q]-=1
            if not counts[q]: del counts[q]
    return 'win' if 'loss' in values else 'unknown' if 'unknown' in values else 'draw' if 'draw' in values else 'loss'

def audit(root):
    root=Path(root); b=audit_board(json.loads((root/'board-table.json').read_text())); counts=Counter();nodes=edges=0
    queries=json.loads((root/'queries.json').read_text()); proofs=json.loads((root/'proofs.json').read_text());need(len(queries)==len(proofs),'Missing queries')
    source_games={}
    for q,p in zip(queries,proofs):
        c=p['proof'];need((q['source'],q['back'],q['state'],q['history'])==(p['source'],p['back'],c['state'],c['history']),'Query mismatch')
        if q['source'] not in source_games:
            game=json.loads((root.parent/'selfplay28'/'scale'/'games'/f"{q['source']}.json").read_text());audit_game(game);source_games[q['source']]=game
        game=source_games[q['source']]; pos=[board(x) for x in game['positions']]; end=len(pos)-q['back']
        need(q['history']==[key(s) for s in pos[:end]] and board(q['state'])==pos[end-1],'Source game mismatch')
        r=audit_proof(c);counts[r['result']]+=1;nodes+=r['nodes'];edges+=r['edges']
    deep=audit_board(json.loads((root/'board-table-deep.json').read_text()))
    ext=json.loads((root/'extended-proofs.json').read_text()); unresolved={(x['source'],x['back']):x['proof'] for x in proofs if x['proof']['result']=='unknown'}
    ext_labels=Counter()
    for x in ext:
        q=unresolved.pop((x['source'],x['back']));p=x['proof'];need((p['state'],p['history'])==(q['state'],q['history']),'Extended query mismatch');ext_labels[audit_proof(p)['result']]+=1
    need(not unresolved,'Missing extended query')
    ce=json.loads((root/'repetition-counterexample.json').read_text());audit_board(ce['board']); fresh=audit_proof(ce['fresh']); repeated=audit_proof(ce['repeated']);need(fresh['result']=='loss' and repeated['result']=='draw' and ce['fresh']['state']==ce['repeated']['state'],'Counterexample failed')
    diff=json.loads((root/'differential.json').read_text());need(len(diff)==len(queries)*3,'Incomplete differential results')
    for item,q in zip(diff,[q for q in queries for _ in range(3)]):
        need((item['source'],item['back'])==(q['source'],q['back']),'Differential query mismatch');s=board(q['state']);h=Counter(map(parse,q['history']));need(bounded_minimax(s,h,item['depth'])==item['result'],'Independent minimax mismatch')
    return {'board':b,'deep_board':deep,'live':{'queries':len(queries),'labels':dict(counts),'proof_nodes':nodes,'proof_edges':edges},'source_games':len(source_games),'extended':dict(ext_labels),'counterexample':{'fresh':fresh,'repeated':repeated},'independent_minimax_checks':len(diff),'status':'PASS'}

if __name__=='__main__':
    print(json.dumps(audit(sys.argv[1]),indent=2))
