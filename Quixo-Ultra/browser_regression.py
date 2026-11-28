"""Run independent browser suites, preserve exits and fail if any fails."""
import os,sys,subprocess,json
from pathlib import Path
from verify_release import BROWSERS
ROOT=Path(__file__).resolve().parent
out=ROOT/'evidence';out.mkdir(exist_ok=True)
name=os.environ.get('QUIXO_BROWSER','chromium')
rows=[]
for script in BROWSERS:
    try:
        result=subprocess.run([sys.executable,script],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=180)
        row={'suite':script,'exit':result.returncode,'status':'PASS' if not result.returncode else 'FAIL','output':result.stdout+result.stderr}
    except subprocess.TimeoutExpired:row={'suite':script,'status':'TIMEOUT'}
    rows.append(row);print(script,row['status'],flush=True)
    (out/f'browser-regression-{name}.json').write_text(json.dumps(rows,indent=2)+'\n')
if any(r['status']!='PASS' for r in rows):raise SystemExit(1)
