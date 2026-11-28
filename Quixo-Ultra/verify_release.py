"""Portable release gates: Node 22+, Python 3, optional Playwright and TypeScript parser."""
import argparse, json, os, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CORE=('engine.js','bitboard.js','advanced.js','tactical.js','studio.js','academy.js','tournament.js','visual.js')
BROWSERS=('browser_test.py','browser_adversarial_test.py','browser_puzzle_test.py','browser_studio_test.py','browser_visual_test.py','browser_tournament_test.py','browser_repair_test.py','browser_release_test.py','browser_pass2_test.py')

def run(args,timeout,env=None):
    print('>>>',' '.join(args),flush=True);subprocess.run(args,cwd=ROOT,check=True,timeout=timeout,env=env)

def check_coverage(output):
    rows={}
    for match in re.finditer(r'^#[ \t]+([^|\r\n]+?\.js)[ \t]*\|[ \t]*([\d.]+)[ \t]*\|[ \t]*([\d.]+)[ \t]*\|[ \t]*([\d.]+)[ \t]*\|',output,re.M):
        name=match[1].strip();values=tuple(float(match[i]) for i in (2,3,4))
        if name in rows:raise ValueError(f'Duplicate coverage row: {name}')
        rows[name]=values
    missing=set(CORE)-rows.keys()
    if missing:raise ValueError(f'Missing module coverage: {sorted(missing)}')
    bad={m:rows[m] for m in CORE if rows[m][0]<95 or rows[m][1]<=95 or rows[m][2]<95}
    if bad:raise ValueError(f'Individual module gate failed: {bad}')
    return rows

def core_gate():
    args=['node','--test','--test-concurrency=2','--experimental-test-coverage',*[f'--test-coverage-include={p}' for p in CORE],'--test-coverage-lines=95','--test-coverage-branches=95','--test-coverage-functions=95',*[p.name for p in sorted(ROOT.glob('*.test.js'))]]
    print('>>>',' '.join(args),flush=True)
    proc=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=240)
    output=proc.stdout+proc.stderr;print(output,flush=True)
    (ROOT/'evidence').mkdir(exist_ok=True);(ROOT/'evidence/final-core.txt').write_text(output,encoding='utf-8')
    proc.check_returncode();rows=check_coverage(output);print('All eight module coverage gates passed:',rows,flush=True)
    (ROOT/'evidence/final-coverage.json').write_text(json.dumps(rows,indent=2)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser',action='store_true',help='Run all nine integration suites in QUIXO_BROWSER (default Chromium)')
    parser.add_argument('--mutations',action='store_true',help='Run curated mutation tests; fail on survivors')
    parser.add_argument('--automated-mutations',action='store_true',help='Run AST mutation campaign; report all outcomes, no automatic equivalence claims')
    parser.add_argument('--strict-mutations',action='store_true',help='Fail on any surviving/inconclusive AST mutant, including equivalent candidates')
    parser.add_argument('--closed-mutations',action='store_true',help='Validate the fixed 128-mutant closure evidence and source-pinned equivalence arguments (not a fresh run)')
    parser.add_argument('--expanded-closure',action='store_true',help='Validate full 838-candidate source-pinned evidence (not a fresh mutation run)')
    parser.add_argument('--matrix',action='store_true',help='Require Chromium, Firefox and WebKit smoke tests AND real storage reload/restart on HTTP and file origins')
    parser.add_argument('--heap',action='store_true',help='Run Chromium post-GC renderer heap and DOM stress check')
    opts=parser.parse_args()
    run([sys.executable,'build.py','--check'],30);run([sys.executable,'packaging_test.py'],30);run([sys.executable,'coverage_gate_test.py'],30);core_gate()
    if opts.mutations:
        run([sys.executable,'mutation-audit.py'],240)
        rows=json.loads((ROOT/'mutation-results.json').read_text(encoding='utf-8'))
        if len(rows)!=22 or any(r['status']!='killed' for r in rows):raise SystemExit('Curated mutation gate failed')
    if opts.automated_mutations or opts.strict_mutations:
        run([sys.executable,'automated_mutation.py'],600)
        rows=json.loads((ROOT/'evidence/automated-mutations.json').read_text(encoding='utf-8'))
        if opts.strict_mutations and (not rows or any(r['status']!='killed' for r in rows)):raise SystemExit('Strict automated mutation gate failed (unresolved/equivalent candidates included)')
    if opts.closed_mutations:run([sys.executable,'mutation_closure_gate.py'],30)
    if opts.expanded_closure:run([sys.executable,'bounded_process_test.py'],30);run([sys.executable,'expanded_closure_gate.py'],30)
    if opts.browser:run([sys.executable,'browser_regression.py'],900)
    if opts.matrix:run([sys.executable,'browser_matrix_test.py'],300,{**os.environ,'QUIXO_REQUIRE_ALL_BROWSERS':'1'})
    if opts.heap:run([sys.executable,'browser_heap_test.py'],120,{**os.environ,'QUIXO_BROWSER':'chromium'})
    print('Requested verification gates passed.')
