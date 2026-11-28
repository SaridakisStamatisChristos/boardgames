"""Real process-level positive/negative checks of the Python research tooling."""
import copy,json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ENV=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
COV=os.environ.get('KM_PY_COVERAGE')
def run(script,args,ok=True,cwd=ROOT):
 cmd=[sys.executable]
 if COV:cmd+=['-m','coverage','run','--parallel-mode','--data-file='+str(Path(COV).resolve()),'--branch']
 cmd+=[str(ROOT/script),*map(str,args)]
 r=subprocess.run(cmd,cwd=cwd,env=ENV,capture_output=True,text=True,timeout=100)
 assert (r.returncode==0)==ok,(script,args,r.returncode,r.stdout[-1000:],r.stderr[-2000:])
 return r
with tempfile.TemporaryDirectory(prefix='knight-py-') as name:
 d=Path(name);data=json.loads((ROOT/'evidence/ultra-games.json').read_text());data=[g for g in data if g['reason']!='ply cap' and g['moves']][:24];assert len(data)==24
 def dump(filename,x):p=d/filename;p.write_text(json.dumps(x));return p
 inp=dump('games.json',data[:18]);held=dump('held.json',data[18:]);out=d/'model.json';report=d/'report.json'
 args=[inp,1,'--output',out,'--report',report,'--seed',17]
 run('train_policy.py',args);model=json.loads(out.read_text());assert model['width']==48 and len(model['w'])==225;assert json.loads(report.read_text())['test']['samples']>0
 run('train_policy.py',args+['--test',held]);assert json.loads(report.read_text())['testGames']==6
 # Negative datasets are copied; the shipped training model and records are never changed.
 for index,mut in enumerate([lambda g:g.update(winner=5),lambda g:g['positions'].pop(),lambda g:g.update(scores=[0]),lambda g:g.update(scores=[float('nan')]*len(g['moves'])),lambda g:g.update(policies=[[]]),lambda g:g.update(policies=[[{'n':-1,'move':m}] for m in g['moves']]),lambda g:g['positions'][0]['blocks'][0].__setitem__(0,-1),lambda g:g['moves'][0].__setitem__('kind','bogus')]):
  bad=copy.deepcopy(data[:18]);[mut(g) for g in bad];p=dump(f'bad-{index}.json',bad);run('train_policy.py',[p,1,'--output',d/'never.json','--report',d/'never-report.json'],False);assert not (d/'never.json').exists()
 run('train_policy.py',[dump('empty.json',[]),1],False);run('train_policy.py',[inp,0],False);run('train_policy.py',[dump('small.json',data[:1]),1],False)
 # Invalid legal trajectories and result labels must not enter any partition.
 for index,mut in enumerate([lambda g:g.update(winner=1-g['winner'] if g['winner'] is not None else 0),lambda g:g.update(reason='bogus'),lambda g:g['positions'][1].update(turn=g['positions'][0]['turn']),lambda g:g['moves'][0].update(to=55),lambda g:g.update(policies=[[{'n':1,'move':{'kind':'pass','from':3,'to':55}}]]+[None]*(len(g['moves'])-1)),lambda g:g['positions'][-1].update(turn=1-g['positions'][-1]['turn']),lambda g:g.update(scores=[1e20]*len(g['moves']))]):
  bad=copy.deepcopy(data[:18]);[mut(g) for g in bad];p=dump(f'trajectory-{index}.json',bad);run('train_policy.py',[p,1,'--output',d/'never.json','--report',d/'never-report.json'],False);assert not (d/'never.json').exists()
 duplicate=dump('duplicate.json',data[:18]+[copy.deepcopy(data[0])]);run('train_policy.py',[duplicate,1,'--output',out,'--report',report]);stats=json.loads(report.read_text());assert stats['trainGames']+stats['validationGames']+stats['testGames']==18
 overlapping=dump('overlap.json',data[12:]);run('train_policy.py',args+['--test',overlapping],False)
 # An exact reflected trajectory is leakage even when its serialized moves differ.
 mirror=copy.deepcopy(data[0]);f=lambda x:x-x%7+6-x%7
 for q in mirror['positions']:
  q['blocks']=[[f(v) for v in side] for side in q['blocks']];q['balls']=[f(v) for v in q['balls']]
 for move in mirror['moves']:
  move['from'],move['to']=f(move['from']),f(move['to'])
  if 'path' in move:move['path']=[f(v) for v in move['path']]
 reflected=dump('reflected-holdout.json',[mirror]);r=run('train_policy.py',args+['--test',reflected],False);assert 'symmetry-equivalent' in r.stderr
 original=inp.read_bytes();run('train_policy.py',[inp,1,'--output',inp,'--report',report],False);assert inp.read_bytes()==original
 badbase=dump('invalid-base.json',[{}]);folder=d/'invalid-base';run('run_league.py',['--base',badbase,'--out',folder],False);assert not folder.exists()
 seed=data[0]['seed'];folder=d/'overlapping-campaign';run('run_league.py',['--base',inp,'--seed',seed,'--out',folder],False);assert not folder.exists()
 # A reservation may skip colliding seeds throughout the entire 25,000-seed range.
 late=copy.deepcopy(data);late[0]['seed']=123456+99999;folder=d/'late-gate-seed-overlap';r=run('run_league.py',['--base',dump('late-overlap.json',late),'--seed',123456,'--rounds',1,'--out',folder],False);assert 'overlaps campaign seed range' in r.stderr;assert not folder.exists()
 # The deduplication pass must not erase a conflicting original seed.
 duplicate_seed=copy.deepcopy(data[0]);duplicate_seed['seed']=123456;folder=d/'duplicate-reserved-seed'
 r=run('run_league.py',['--base',dump('duplicate-seed.json',data+[duplicate_seed]),'--seed',123456,'--rounds',1,'--games',2,'--pairs',1,'--simulations',1,'--epochs',1,'--out',folder],False)
 assert 'overlaps campaign seed range' in r.stderr;assert not folder.exists()
 # Historical zero-visit records use the played move as the explicit supervised fallback.
 zero=copy.deepcopy(data[:18]);
 for g in zero:g['policies']=[[{'n':0,'move':m}] for m in g['moves']]
 run('train_policy.py',[dump('zero.json',zero),1,'--output',d/'zero-model.json','--report',d/'zero-report.json']);assert (d/'zero-model.json').exists()
 # Native model-header generator can represent any allowed finite value, including > 32 in fixed point.
 (d/'native').mkdir();native=copy.deepcopy(model);native['w'][0][0]=99;run('native/model_header.py',[dump('wide.json',native)],cwd=d);assert '101376' in (d/'native/model.h').read_text();assert 'static const int NW' in (d/'native/model.h').read_text()
 for bad in [{},dict(model,width=0),dict(model,w=[]),dict(model,vb=float('inf'))]:run('native/model_header.py',[dump('invalid-native.json',bad)],False,cwd=d)
 for opt,value in [('--rounds',0),('--games',50000),('--pairs',20000),('--simulations',50001),('--epochs',501),('--seed',4294967295)]:
  folder=d/'invalid-league';run('run_league.py',[opt,value,'--out',folder],False);assert not folder.exists()
 league=d/'league';run('run_league.py',['--rounds',1,'--games',2,'--pairs',1,'--simulations',1,'--epochs',1,'--base',inp,'--out',league,'--seed',123456]);assert (league/'round-0001'/'decision.json').exists();assert (league/'champion.json').exists();assert json.loads((league/'round-0001'/'decision-replay.json').read_text())['verifiedDecisions'];run('run_league.py',['--out',league],False)
 print('PASS: Python training, independent test partition, eight malformed dataset families, empty/small datasets, zero-visit compatibility, quantized model generation, league budget validation and one real league round.')
