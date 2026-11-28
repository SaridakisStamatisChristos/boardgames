from pathlib import Path
import subprocess,json,time,resource,os
P=Path(__file__).resolve().parent;B=P/'independent-campaign13'/'corpus.json';rows=json.loads(B.read_text());selected=[r for r in rows if 'searches' in r];out={}
for compiler,flags in [('g++',['-O0','-D_GLIBCXX_ASSERTIONS']),('g++',['-O3']),('clang++',['-O2','-D_GLIBCXX_ASSERTIONS']),('clang++',['-O3'])]:
 name=compiler+' '+','.join(flags);bin='/tmp/km13-'+str(len(out));p=subprocess.run([compiler,'-std=c++23',*flags,'-Wall','-Wextra','-Wpedantic','native/engine.cpp','-o',bin],capture_output=True,text=True);assert p.returncode==0,p.stderr
 payload=''.join(' '.join(map(str,[*r['s']['blocks'][0],*r['s']['blocks'][1],*r['s']['balls'],r['s']['turn'],int(r['s']['geometry']=='queen'),r['requestedDepth'],60000,2147483647,0]))+'\n' for r in selected)
 p=subprocess.run([bin],input=payload,capture_output=True,text=True,timeout=60);assert p.returncode==0,p.stderr;actual=list(map(json.loads,p.stdout.splitlines()));assert len(actual)==len(selected)
 for r,v in zip(selected,actual):
  q=r['searches']['native'];assert v[0]==0 and v[2]==q['score'] and v[3]==q['depth'],(name,r['s'],q,v)
 out[name]={'positions':len(actual),'version':subprocess.check_output([compiler,'--version'],text=True).splitlines()[0]};os.unlink(bin)
 print(name,out[name],flush=True)
(P/'evidence/campaign13/repair/compiler-matrix.json').write_text(json.dumps(out,indent=2))
