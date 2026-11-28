"""Independent integer arithmetic and rules audit of KM4-02 artifacts."""
from math import comb
from pathlib import Path
import json, sys
from audit_tablebase29 import audit_board
N=448648848648000
def check(root):
    root=Path(root)
    rows=json.loads((root/'indices.json').read_text())
    assert len(rows)==4102
    for r in rows:
        s=r['state']; w,b=s['blocks']; balls=s['balls']
        assert len(w)==len(b)==5 and w==sorted(set(w)) and b==sorted(set(b))
        assert not set(w)&set(b) and all(0<=x<56 for x in w+b)
        assert balls[0] in w and balls[1] in b
        assert s['geometry'] in ('straight','queen') and s['turn'] in (0,1)
        available=[x for x in range(56) if x not in w]
        rank=lambda xs:sum(comb(x,i) for i,x in enumerate(xs,1))
        expected=rank(w)*comb(51,5)+rank([available.index(x) for x in b])
        expected=expected*50+10*w.index(balls[0])+2*b.index(balls[1])+s['turn']
        if s['geometry']=='straight':expected+=N
        assert expected==r['id']==int.from_bytes(bytes.fromhex(r['hex']),'little')
        assert len(bytes.fromhex(r['hex']))==7 and 0<=expected<2*N
        assert r['valid']==(not (balls[0]//7==7 and balls[1]//7==0))
    print('Independent nominal index and byte checks:',len(rows))
    for row in json.loads((root/'packed-summary.json').read_text()):
        result=audit_board(json.loads((root/(row['geometry']+'-expanded.json')).read_text()))
        assert result['certified']==row['certifiedExpanded']
        print(row,result)
if __name__=='__main__':check(sys.argv[1])
