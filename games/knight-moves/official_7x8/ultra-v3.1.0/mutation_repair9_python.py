"""Targeted Python semantic mutations. Controls and mutants run in isolated copies.
A mutant is killed only by the expected semantic counterexample, not a crash.
"""
import copy,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ENV=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
files=['atomic_write.py','game_records.py','gatecheck.py','run_league.py','train_policy.py','test_gatecheck.py','research.js','engine.js','advanced.js','ultra.js','lab.js','league.js','proof_number.js','solve.js','io_guard.js','policy-model.json','model.json','native/knight.wasm','evidence/repair6/gate-smoke.json','evidence/ultra-games.json']
results=[]
with tempfile.TemporaryDirectory(prefix='km9-python-mutation-') as name:
 d=Path(name)
 for file in files:
  target=d/file;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/file,target)
 def run(args):return subprocess.run([sys.executable,*args],cwd=d,env=ENV,capture_output=True,text=True,timeout=60)
 def record(name,control,mutant,state):
  results.append(dict(name=name,state=state,controlStatus=control.returncode,mutantStatus=mutant.returncode,controlOutput=control.stdout+control.stderr,mutantOutput=mutant.stdout+mutant.stderr));print(name,state,flush=True)
 # Gate metadata has to be checked by the independent verifier, not just JavaScript.
 args=['-m','unittest','test_gatecheck.GateTests.test_deterministic_gate_metadata'];p=d/'gatecheck.py';old=p.read_text();control=run(args)
 assert control.returncode==0,control.stderr
 anchor="    require(type(gate.get('pairs')) is int and type(gate.get('seed')) is int and type(gate.get('simulations')) is int and type(gate.get('depth')) is int and gate['depth']==2 and gate.get('ms')==30000 and gate.get('timed') is False,'Invalid deterministic gate configuration')\n"
 assert old.count(anchor)==1;p.write_text(old.replace(anchor,''));mutant=run(args);p.write_text(old)
 record('ignore-python-deterministic-gate',control,mutant,'KILLED' if mutant.returncode==1 and 'ValueError not raised' in mutant.stderr else 'SURVIVED' if mutant.returncode==0 else 'ERROR')
 control=run(args);assert control.returncode==0
 anchor="    if any(k in gate for k in ('timeControls','requestedMs','equalTimeBudget')):"
 assert old.count(anchor)==1;p.write_text(old.replace(anchor,'    if False:'));mutant=run(args);p.write_text(old)
 record('ignore-python-per-engine-controls',control,mutant,'KILLED' if mutant.returncode==1 and 'ValueError not raised' in mutant.stderr else 'SURVIVED' if mutant.returncode==0 else 'ERROR')
 # A duplicate trajectory bearing a reserved seed must be rejected before deduplication.
 data=json.loads((d/'evidence/ultra-games.json').read_text());data=[g for g in data if g['reason']!='ply cap' and g['moves']][:18];dup=copy.deepcopy(data[0]);dup['seed']=123456;src=d/'duplicate-seed.json';src.write_text(json.dumps(data+[dup]));out=d/'campaign'
 args=['run_league.py','--base',str(src),'--seed','123456','--rounds','1','--games','2','--pairs','1','--simulations','1','--epochs','1','--out',str(out)]
 control=run(args);assert control.returncode!=0 and 'overlaps campaign seed range' in control.stderr and not out.exists(),control.stderr
 p=d/'run_league.py';old=p.read_text();anchor='for game in replay:';assert old.count(anchor)==1;p.write_text(old.replace(anchor,'for game in unique.values():'));mutant=run(args);p.write_text(old)
 record('dedup-before-seed-reservation-check',control,mutant,'KILLED' if mutant.returncode==0 and out.exists() and (out/'round-0001/decision.json').exists() else 'ERROR')
summary=dict(mutants=len(results),killed=sum(x['state']=='KILLED' for x in results),survived=sum(x['state']=='SURVIVED' for x in results),errors=sum(x['state']=='ERROR' for x in results),results=results)
Path(sys.argv[1] if len(sys.argv)>1 else 'python-mutation-results.json').write_text(json.dumps(summary,indent=2));sys.exit(1 if summary['survived'] or summary['errors'] else 0)
