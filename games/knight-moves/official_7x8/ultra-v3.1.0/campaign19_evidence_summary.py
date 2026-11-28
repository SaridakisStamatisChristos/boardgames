"""Merge mutation evidence by exact source span, never sum overlapping cohorts."""
import collections,json
from pathlib import Path
D=Path(__file__).resolve().parent/'evidence';C=D/'campaign19'
def read(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def key(x):return (x['file'],x['source_sha256'],x['start'],x['end'],x['text'])
cohort={};lanes={};raw={}
for f,n in [('engine','engine'),('forge','advanced'),('ultra','ultra')]:
 orig=read(D/'campaign18'/('core-'+f)/'results.jsonl')
 for x in orig:cohort[key(x)]={'original':x,'observations':{'v3.0.18':x['result']}}
 for tag in ('replay','deep'):
  rows=read(C/(tag+'-'+n)/'results.jsonl');raw[tag+'-'+n]=dict(collections.Counter(x['result'] for x in rows))
  for x in rows:cohort[key(x)]['observations'][tag]=x['result']
for tag,p,field in [('browser-global',C/'browser-module-replay.json','browserGlobal'),('validation',C/'validation-replay'/'results.jsonl','result')]:
 rows=json.loads(p.read_text()) if p.suffix=='.json' else read(p);raw[tag]=dict(collections.Counter(x[field] for x in rows))
 for x in rows:cohort[key(x)]['observations'][tag]=x[field]
counts=collections.Counter();byfile=collections.defaultdict(collections.Counter);unresolved=[]
for ident,x in cohort.items():
 o=x['observations'];latest={k:v for k,v in o.items() if k!='v3.0.18'}
 if 'killed' in o.values():status='detected'
 elif 'invalid-mutant' in o.values():status='syntax-invalid'
 elif 'timeout' in latest.values() or not latest and o['v3.0.18']=='timeout':status='inconclusive-timeout'
 else:status='survived'
 counts[status]+=1;byfile[ident[0]][status]+=1
 if status in ('survived','inconclusive-timeout'):unresolved.append({'mutation':x['original'],'observations':o,'status':status})
summary={'population':len(cohort),'original':dict(collections.Counter(x['original']['result'] for x in cohort.values())),'cumulative':dict(counts),'by_file':{k:dict(v) for k,v in byfile.items()},'lanes':raw,'notes':['All spans target exact v3.0.18 sources, not regenerated v3.0.19 mutants.','Detected means at least one test observed a failure. Timeouts never count as detections. Earlier detections were not all rerun.','Overlapping replay lanes merged by exact mutation identity; a surviving mutation is not automatically equivalent.']}
(C/'mutation-summary.json').write_text(json.dumps(summary,indent=2));(C/'unresolved-mutations.json').write_text(json.dumps(unresolved,indent=2));print(json.dumps(summary,indent=2))
