"""Measure condition outcomes in the browser using disposable instrumented HTML.
Excludes optional-chain internals, exception edges and implicit iterator exits.
The ordinary release verifier continues to run against uninstrumented HTML.
"""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SCRIPTS=['test_browser.py','test_forge_browser.py','test_ultra_browser.py','test_repair_browser.py','test_adversarial_browser.py','test_repair3_browser.py','test_repair4_browser.py','test_repair5_browser.py','test_repair6_browser.py','test_repair10_browser.py','test_repair12_browser.py','test_campaign14_browser.py','test_campaign15_browser.py','test_campaign16_browser.py','test_campaign17_browser.py']
if (ROOT/'test_campaign18_browser.py').exists():SCRIPTS.append('test_campaign18_browser.py')
OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'evidence/campaign18/ui-conditions').absolute();OUT.mkdir(parents=True,exist_ok=False)
with tempfile.TemporaryDirectory(prefix='km18-ui-') as name:
 d=Path(name)
 for file in [*SCRIPTS,'reported-match.json','recovered-match.json']:shutil.copy2(ROOT/file,d/file)
 (d/'evidence').mkdir();shutil.copy2(ROOT/'evidence/ultra-games.json',d/'evidence/ultra-games.json')
 subprocess.run(['node','--expose-internals',str(ROOT/'campaign18_ui_conditions.js'),str(ROOT/'ui.js'),str(d/'ui.js'),str(OUT/'manifest.json')],check=True)
 src=(ROOT/'ui.js').read_text();html=(ROOT/'KnightMoves.html').read_text();assert html.count(src)==1
 (d/'KnightMoves.html').write_text(html.replace(src,(d/'ui.js').read_text()))
 # The same page/capture points as release tests; no instrumentation in shipped HTML.
 (d/'browser_coverage.py').write_text('''import json,os\nfrom pathlib import Path\ndef attach(page): pass\ndef capture(page,name):\n counts=page.evaluate('globalThis.__km18Counts');assert counts is not None\n (Path(os.environ['KM_CONDITION_OUT'])/(name+'.json')).write_text(json.dumps(counts))\n''')
 result={}
 for f in SCRIPTS:
  try:
   q=subprocess.run([sys.executable,f],cwd=d,env={**os.environ,'KM_CONDITION_OUT':str(OUT)},capture_output=True,timeout=100)
   result[f]=q.returncode;(OUT/(f+'.log')).write_bytes(q.stdout+q.stderr)
  except subprocess.TimeoutExpired as e:
   result[f]='timeout';(OUT/(f+'.log')).write_bytes((e.stdout or b'')+(e.stderr or b''))
  print(f,result[f],flush=True)
  if result[f]!=0:print((OUT/(f+'.log')).read_text()[-1500:],flush=True)
 items=json.loads((OUT/'manifest.json').read_text());counts=[[0,0] for _ in items];captures=[]
 for f in OUT.glob('*.json'):
  if f.name=='manifest.json':continue
  rows=json.loads(f.read_text());assert len(rows)==len(items) and all(len(r)==2 and all(type(x) is int and x>=0 for x in r) for r in rows)
  for i,r in enumerate(rows):counts[i]=[a+b for a,b in zip(counts[i],r)]
  captures.append(f.name)
 total=len(items)*2;hit=sum(x>0 for r in counts for x in r);missing=[{**x,'counts':counts[x['id']]} for x in items if 0 in counts[x['id']]]
 report={'scope':'Explicit if/conditional/loop tests and logical left operands; excludes optional-chain internals, exception edges and implicit iteration exits','scripts':result,'captures':captures,'decisions':len(items),'outcomes':total,'covered':hit,'percent':100*hit/total,'missing':missing,'counts':counts}
 (OUT/'summary.json').write_text(json.dumps(report,indent=2));print('condition outcomes',hit,'/',total,report['percent'],flush=True)
 if any(v!=0 for v in result.values()):sys.exit(1)
