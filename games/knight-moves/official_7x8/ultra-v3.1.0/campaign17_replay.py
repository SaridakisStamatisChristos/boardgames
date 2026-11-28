"""Replay exact surviving mutations with strengthened behavioral scopes; retain original evidence."""
from pathlib import Path
import campaign17_multilang as M
import json, tempfile, shutil, sys, re, hashlib, os
ROOT=M.ROOT;OUT=ROOT/os.environ.get('KM_REPLAY_OUT','evidence/campaign17/replay');OUT.mkdir(parents=True,exist_ok=True)
if (OUT/'results.jsonl').exists():raise FileExistsError('Replay evidence exists; choose a fresh KM_REPLAY_OUT directory')
js=json.loads((ROOT/'evidence/campaign17/js-mutations/mutation-summary.json').read_text())['rows']
ml=[json.loads(l) for l in (ROOT/'evidence/campaign17/multilang/results.jsonl').read_text().splitlines()]
scopes={('engine.js',10583):('test_repair8.js','shared replay stops'),('league.js',2315):('test_campaign16.js','large paired sign-test'),('league.js',5773):('test_repair9.js','model decision replay rejects contradictory'),('cli.js',1552):('test_campaign16.js','history-aware parallel CLI treats')}
for f,starts,scope in [('advanced.js',[4565,6910],'expanded Forge recursion'),('ultra.js',[3797],'expanded model'),('solve.js',[6052,1633],'expanded model'),('lab.js',[7632],'expanded model'),('research.js',[2427],'expanded model'),('research.js',[8252],'expanded CLI'),('parallel.js',[524],'expanded real parallel'),('native_parallel.js',[1168,2854,827],'expanded real parallel'),('io_guard.js',[1511],'expanded atomic cleanup'),('cli.js',[2118,469,3250],'expanded CLI'),('ultra_cli.js',[1901],'expanded CLI'),('ultra_cli.js',[646],'expanded benchmark corpus'),('benchmark.js',[276],'expanded benchmark corpus')]:
 for start in starts:scopes[(f,start)]=('test_campaign17_mutants.js',scope)
rows=[];baseline={}
def classify(q,kind):
 if q['status'] is None:return 'timeout'
 if q['status']==0:return 'survived'
 log=q['stdout']+q['stderr']
 if kind=='js':return 'killed' if re.search(r'# fail [1-9]',log) else 'infrastructure'
 if kind=='native':return 'killed' if 'Assertion' in log or 'runtime error:' in log or 'AddressSanitizer' in log else 'infrastructure'
 if kind=='ui':return 'killed' if 'AssertionError' in log else 'infrastructure'
 return 'killed' if 'FAILED (' in log and 'Ran ' in log else 'infrastructure'
with tempfile.TemporaryDirectory(prefix='km17-replay-') as name:
 d=Path(name);M.copy_project(d);(d/'evidence/campaign17').mkdir();shutil.copy2(ROOT/'evidence/campaign17/positive-statistics-fixture.json',d/'evidence/campaign17')
 def check(j,kind):
  if kind=='js':
   t,pat=scopes[(j['file'],j['start'])];return M.run(['node','--test','--test-name-pattern='+pat,t],d,45)
  if kind=='native':
   q=M.run(['clang++','-std=c++23','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all','native/test_campaign17.cpp','-o','native-test'],d,40)
   if q['status']!=0:return q
   return M.run([str(d/'native-test')],d,15)
  if kind=='ui':
   q=M.run(['node','build.js'],d,15)
   if q['status']!=0:return q
   return M.run([sys.executable,'test_campaign17_browser.py'],d,35)
  return M.run([sys.executable,'-m','unittest','test_gatecheck.GateTests.test_positive_statistics_fixture','test_gatecheck.GateTests.test_valid'],d,20)
 for j in [x for x in js+ml if x['result']=='survived']:
  f=d/j['file'];src=f.read_text();kind='js' if 'source_sha256' in j else 'native' if j['file']=='native/engine.cpp' else 'ui' if j['file']=='ui.js' else 'py'
  if kind=='js':assert M.digest(src)==j['source_sha256'] and src[j['start']:j['end']]==j['original'];mut=src[:j['start']]+j['text']+src[j['end']:];key=(kind,*scopes[(j['file'],j['start'])])
  else:mut=M.mutated(src,j);key=(kind,)
  if key not in baseline:baseline[key]=check(j,kind)
  if baseline[key]['status']!=0:result='baseline-failure';q=baseline[key]
  else:
   try:f.write_text(mut);q=check(j,kind);result=classify(q,kind)
   finally:f.write_text(src)
  if kind=='ui':shutil.copy2(ROOT/'KnightMoves.html',d/'KnightMoves.html')
  row={**j,'lane':kind,'replay':result,'replayLog':(q['stdout']+q['stderr'])[-5000:]};rows.append(row);print(j['file'],j['start'],result,flush=True)
  with (OUT/'results.jsonl').open('a') as out:out.write(json.dumps(row)+'\n')
counts={}
for r in rows:counts.setdefault(r['lane'],{});counts[r['lane']][r['replay']]=counts[r['lane']].get(r['replay'],0)+1
(OUT/'summary.json').write_text(json.dumps(counts,indent=2));print(counts,flush=True)
