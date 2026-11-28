"""Curated, reproducible single-edit mutants; no dependency on an external mutation tool."""
from pathlib import Path
import tempfile, shutil, subprocess, json, concurrent.futures
ROOT=Path(__file__).resolve().parent
# id, source, original, replacement, test file, test name regexp
CASES=[
('rules-simultaneous','engine.js','return z?other(mover):a?mover:0','return a?mover:z?other(mover):0','engine.test.js','all 12 winning lines'),
('rules-diagonal','engine.js','[4,8,12,16,20]','[4,8,12,16,21]','engine.test.js','all 12 winning lines'),
('rules-enemy-selection','engine.js','||b[m.from]===other(p)','||false','engine.test.js','invalid inputs'),
('rules-shift','engine.js','v[a[i]]=b[a[i+1]]','v[a[i]]=b[a[i]]','engine.test.js','partial row shift'),
('rules-turn','engine.js','turn:other(p),path','turn:p,path','engine.test.js','partial row shift'),
('bits-diagonal','bitboard.js','0x111110','0x111100','audit.test.js','4096 ternary'),
('bits-insert','bitboard.js','p===1?m.insert:0','p===2?m.insert:0','audit.test.js','4096 ternary'),
('bits-key','bitboard.js','return x+o*BASE','return x+o','bitboard.test.js','key'),
('bits-enemy','bitboard.js','if(!(enemy&m.take))','if(true)','audit.test.js','4096 ternary'),
('advanced-budget','advanced.js','if(nodes>=budget)throw STOP','if(nodes>=budget+10)throw STOP','advanced.test.js','tiny budgets'),
('advanced-tt-bound','advanced.js',"e.flag==='exact'||(e.flag==='lower'&&val>=beta)||(e.flag==='upper'&&val<=alpha)","true",'advanced.test.js','exact depth scores'),
('advanced-symmetry','advanced.js','if(p===2)[x,o]=[o,x]','if(false)[x,o]=[o,x]','advanced.test.js','canonical state'),
('advanced-cache-cap','advanced.js','tt.size>=tableSize','tt.size>tableSize','advanced.test.js','exact depth scores'),
('tactics-defender','tactical.js','if(d===null){cache.set(key,null);return null;}','if(d===null){continue;}','audit.test.js','exact tactical outcomes'),
('tactics-budget','tactical.js',"status:'unknown',distance:null,moves:[],nodes","status:'disproven',distance:null,moves:[],nodes",'audit.test.js','exact tactical outcomes'),
('tactics-root-and','tactical.js','values.length===result.length','values.length>0','audit.test.js','exact tactical outcomes'),
('studio-codec','studio.js','return position([...m[2]].map(Number),Number(m[1]))','return position([...m[2]].map(Number),1)','studio.test.js','strict position codec'),
('studio-budget','studio.js','if(nodes>=budget)throw STOP','if(nodes>=budget+100)throw STOP','studio.test.js','budgets, invalid'),
('academy-version','academy.js','d?.version!==1','false','academy.test.js','malformed, unsupported'),
('tournament-color','tournament.js','for(const color of [1,2])','for(const color of [1,1])','tournament.test.js','paired match replay'),
('tournament-scoring','tournament.js','(a+.5*u)/n','a/n','tournament.test.js','summary accounting'),
('visual-shift','visual.js','({from,to:path[i]})','({from,to:path[i+1]})','visual.test.js','all 44 geometric'),
]
def run(case):
 name,source,old,new,test,pattern=case
 with tempfile.TemporaryDirectory(prefix='quixo-mut-') as td:
  d=Path(td)
  for p in ROOT.glob('*.js'): shutil.copy2(p,d/p.name)
  p=d/source;s=p.read_text(encoding='utf-8');assert s.count(old)==1,(name,s.count(old));p.write_text(s.replace(old,new,1),encoding='utf-8')
  try:
   r=subprocess.run(['node','--test','--test-name-pattern='+pattern,test],cwd=d,capture_output=True,text=True,timeout=45)
   output=r.stdout+r.stderr
   status='killed' if r.returncode and '# fail 1' in output and 'not ok' in output and 'SyntaxError' not in output else 'survived' if r.returncode==0 and '# pass 1' in output else 'inconclusive'
   return dict(id=name,source=source,pattern=pattern,status=status,exit=r.returncode,output=output[-4000:])
  except subprocess.TimeoutExpired: return dict(id=name,status='timeout')
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: results=list(pool.map(run,CASES))
 (ROOT/'mutation-results.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
 for r in results: print(r['id'],r['status'])
 print({s:sum(r['status']==s for r in results) for s in sorted({r['status'] for r in results})})
