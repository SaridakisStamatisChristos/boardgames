"""Local bounded self-play league. Never changes the distributed model or binaries automatically."""
import argparse,json,subprocess,sys,shutil,os
from pathlib import Path
from game_records import audit_games
from gatecheck import verify_gate
p=argparse.ArgumentParser();p.add_argument('--rounds',type=int,default=3);p.add_argument('--games',type=int,default=128);p.add_argument('--pairs',type=int,default=40);p.add_argument('--simulations',type=int,default=256);p.add_argument('--epochs',type=int,default=20);p.add_argument('--seed',type=int,default=1700000);p.add_argument('--out',default='league-run');p.add_argument('--base',default='evidence/combined-games.json');a=p.parse_args()
if min(a.rounds,a.games,a.pairs,a.simulations,a.epochs)<1:raise ValueError('Positive budgets required')
if a.games>=50000 or a.pairs>=20000 or a.simulations>50000 or a.epochs>500 or not 1<=a.seed or a.seed+(a.rounds-1)*100000+99999>4294967295:raise ValueError('Invalid league budgets or seed range')
replay=json.load(open(a.base));replay=replay['games'] if isinstance(replay,dict) else replay
unique=audit_games(replay)
# Check provenance on every input record before discarding duplicate trajectories.
for game in replay:
 seed=game.get('seed')
 if type(seed) is int and a.seed<=seed<=a.seed+(a.rounds-1)*100000+99999:
  r,offset=divmod(seed-a.seed,100000)
  if r<a.rounds and (offset<a.games or 75000<=offset<100000):raise ValueError('Base dataset overlaps campaign seed range')
replay=list(unique.values())
root=Path(a.out);root.mkdir(parents=True,exist_ok=False);champ=root/'champion.json';shutil.copyfile('policy-model.json',champ)
# Distinct seeds alone do not ensure distinct positions; reserve all earlier gate openings too.
used_openings=set()
# Each round uses disjoint seed ranges. Candidate training includes prior rounds; gate games are never added to replay.
for r in range(a.rounds):
 d=root/f'round-{r+1:04d}';d.mkdir();seed=a.seed+r*100000
 fresh=d/'selfplay.json';subprocess.run(['node','league.js','generate',str(champ),str(a.games),str(a.simulations),str(seed),str(fresh)],check=True)
 replay.extend(json.load(open(fresh)));data=d/'replay.json';data.write_text(json.dumps(replay,separators=(',',':')))
 candidate=d/'candidate.json';report=d/'training.json';subprocess.run([sys.executable,'train_policy.py',str(data),str(a.epochs),'--output',str(candidate),'--report',str(report),'--seed',str(seed+50000)],check=True)
 gate=d/'gate.json';reservations=d/'previous-openings.json';reservations.write_text(json.dumps(sorted(used_openings)));subprocess.run(['node','league.js','compare',str(candidate),str(champ),str(a.pairs),str(a.simulations),str(seed+75000),str(gate),str(data),str(reservations)],check=True)
 g=json.load(open(gate));independent=verify_gate(g,replay,candidate,champ,a.pairs,a.simulations,seed+75000,used_openings)
 # Before changing the champion, rerun the model decisions deterministically with the hashed inputs.
 decision_replay=json.loads(subprocess.check_output(['node','league.js','verify-decisions',str(candidate),str(champ),str(gate)],text=True))
 if decision_replay.get('verifiedDecisions') is not True or decision_replay.get('games')!=2*a.pairs:raise ValueError('Model decisions were not verified')
 (d/'decision-replay.json').write_text(json.dumps(decision_replay,indent=2))
 used_openings.update(x['opening'] for x in g['openingPlan']);(d/'independent-gate.json').write_text(json.dumps(independent,indent=2));shutil.copyfile(champ,d/'previous-champion.json')
 if independent['accepted']:
  staged=root/'champion.next.json';shutil.copyfile(candidate,staged);os.replace(staged,champ)
 (d/'decision.json').write_text(json.dumps(g['promotion'],indent=2));print('ROUND',r+1,'PROMOTED' if g['promotion']['accepted'] else 'REJECTED',flush=True)
