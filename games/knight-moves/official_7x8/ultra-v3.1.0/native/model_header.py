"""Validate the model and emit losslessly sized quantized parameters."""
import json,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from atomic_write import atomic_text
with open(sys.argv[1] if len(sys.argv)>1 else 'policy-model.json') as f:m=json.load(f)
w=m.get('width')
def vec(a,n):return isinstance(a,list) and len(a)==n and all(type(x) in (int,float) and math.isfinite(x) and abs(x)<100 for x in a)
if m.get('version')!=1 or type(w) is not int or not 1<=w<=128 or not isinstance(m.get('w'),list) or len(m['w'])!=225 or not all(vec(a,w) for a in m['w']) or not vec(m.get('b'),w) or not vec(m.get('v'),w) or not vec([m.get('vb')],1):raise ValueError('Invalid native value model')
q=lambda a:','.join(str(round(x*1024)) for x in a)
atomic_text('native/model.h',f'// Generated quantized value network; scale 1024.\nconstexpr int WIDTH={w};\nstatic const int NW[225][WIDTH]={{'+','.join('{'+q(a)+'}' for a in m['w'])+'};\nstatic const int NB[WIDTH]={'+q(m['b'])+'};\nstatic const int NV[WIDTH]={'+q(m['v'])+'};\nstatic const int NVB='+str(round(m['vb']*1024))+';\n')
