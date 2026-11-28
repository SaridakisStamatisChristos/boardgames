"""Independent, bounded UI AST mutation runner. No equivalence or timeout credit."""
import argparse, collections, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
from bounded_process import run
from ui_lifecycle_probe import PROBE_NAMES, probe_detected
ROOT=Path(__file__).resolve().parent
FILES=('app.js','studio-ui.js','tournament-ui.js')
INPUTS=(*FILES,'Quixo-Ultra.html','ui_ast_candidates.js','ui_ast_mutation.py','ui_protocol_test.py','ui_boundary_test.py','ui_lifecycle_probe.py','ui_residual_test.py','browser_support.py','bounded_process.py')

def capture_inputs(root,snapshot):
    hashes={}
    for name in INPUTS:
        data=(root/name).read_bytes();(snapshot/name).write_bytes(data);hashes[name]=hashlib.sha256(data).hexdigest()
    verify_inputs(root,hashes)
    return hashes

def verify_inputs(root,hashes):
    for name,expected in hashes.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=expected:
            raise RuntimeError('Mutation campaign input changed: '+name)


def child(path):
    from playwright.sync_api import sync_playwright
    from browser_support import launch
    from ui_protocol_test import exercise
    with sync_playwright() as p:
        browser=launch(p,'chromium');page=browser.new_page(reduced_motion='reduce')
        rows=exercise(page,path.read_text(encoding='utf-8'),early_probe=True);browser.close()
    print(json.dumps(rows))

def checked_run(args,cwd,timeout):
    return run(args,cwd=cwd,timeout=timeout,capture_output=True,text=True,encoding='utf-8',errors='replace')

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--child',type=Path);ap.add_argument('--per-file',type=int,default=4);ap.add_argument('--all',action='store_true');ap.add_argument('--shard',default='0/1');ap.add_argument('--strict',action='store_true');ap.add_argument('--output',type=Path,default=ROOT/'evidence/ui-ast.json');a=ap.parse_args()
    if a.child:return child(a.child)
    with tempfile.TemporaryDirectory(prefix='quixo-ui-inputs-') as tmp:
        snapshot=Path(tmp);hashes=capture_inputs(ROOT,snapshot);campaign(a,snapshot,hashes)

def campaign(a,snapshot,hashes):
    i,n=map(int,a.shard.split('/'));assert 0<=i<n and a.per_file>0
    src={f:(snapshot/f).read_bytes() for f in FILES};html=(snapshot/'Quixo-Ultra.html').read_text(encoding='utf-8')
    manifest=checked_run(['node','ui_ast_candidates.js',str(100000 if a.all else a.per_file)],snapshot,30);manifest.check_returncode();manifest=json.loads(manifest.stdout);all_selected=manifest['selected'];selected=all_selected[i::n];assert selected and len({m['id'] for m in all_selected})==len(all_selected)
    def evaluate(path):
        r=checked_run([sys.executable,str(snapshot/'ui_ast_mutation.py'),'--child',str(path)],snapshot,30)
        if r.returncode:return None,r.stderr[-2500:]
        try:return json.loads(r.stdout),None
        except ValueError:return None,r.stdout[-2500:]
    baseline,error=evaluate(snapshot/'Quixo-Ultra.html');assert baseline and not error and all(x['status']=='PASS' for x in baseline),(baseline,error)
    names=[r['name'] for r in baseline];assert len(names)==len(set(names))
    assert names[:len(PROBE_NAMES)]==list(PROBE_NAMES) and len(names)>len(PROBE_NAMES),names
    rows=[];report={'scope':'AST-selected UI controller mutations; assertion detection only; survivors and infrastructure errors retained','manifest':{**manifest,'selected':all_selected},'sourceHashes':{f:hashes[f] for f in FILES},'bundleHash':hashes['Quixo-Ultra.html'],'testHash':hashes['ui_protocol_test.py'],'inputHashes':hashes,'shard':a.shard,'baseline':baseline,'rows':rows}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    for m in selected:
        row=dict(m);s=src[m['file']].decode('utf-8');u=s.encode('utf-16-le');start,end=m['start']*2,m['end']*2
        assert u[start:end].decode('utf-16-le')==m['old'],m
        changed=(u[:start]+m['replacement'].encode('utf-16-le')+u[end:]).decode('utf-16-le');token='<script>'+s+'</script>';assert html.count(token)==1
        try:
            with tempfile.TemporaryDirectory(prefix='quixo-ui-ast-') as tmp:
                d=Path(tmp);js=d/'mutant.js';js.write_text(changed,encoding='utf-8');syntax=checked_run(['node','--check',str(js)],snapshot,5)
                if syntax.returncode:row.update(status='invalid',error=syntax.stderr[-1500:])
                else:
                    h=d/'mutant.html';h.write_text(html.replace(token,'<script>'+changed+'</script>',1),encoding='utf-8');tests,error=evaluate(h)
                    if error or not tests:row.update(status='inconclusive',error=error)
                    elif probe_detected(tests):row.update(status='detected',detection_scope='isolated-lifecycle-probe',failures=[x for x in tests if x['status']!='PASS'])
                    elif [x['name'] for x in tests if x['name']!='uncaught page exceptions']!=names:row.update(status='inconclusive',tests=tests)
                    else:
                        failures=[x for x in tests if x['status']!='PASS'];row.update(status='detected' if any(x.get('error','').startswith('Error: ASSERT: ') for x in failures) else 'runtime-error' if failures else 'survived',failures=failures)
        except subprocess.TimeoutExpired:row['status']='timeout'
        rows.append(row);report['counts']=dict(collections.Counter(r['status'] for r in rows));report['complete']=False
        if len(rows)==len(selected):
            verify_inputs(snapshot,hashes);verify_inputs(ROOT,hashes);report['complete']=True
        temp=a.output.with_suffix('.tmp');temp.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');temp.replace(a.output);print(m['id'],m['family'],row['status'],flush=True)
    print(report['counts']);assert len(rows)==len(selected)
    if a.strict and any(r['status']!='detected' for r in rows):raise SystemExit(1)
if __name__=='__main__':main()
