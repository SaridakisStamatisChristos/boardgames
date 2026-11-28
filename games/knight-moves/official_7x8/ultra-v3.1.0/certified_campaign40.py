"""Restartable campaign ledger with independently checked per-case artifacts."""
import argparse
import hashlib
import json
import os
import platform
import re
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path
from audit_retrograde40 import audit as audit_graph
from audit_reduction40 import audit as audit_reduction
from audit_proof_number40 import audit as audit_pns
from audit_external40 import require, encode, canonical, decode
from audit_tablebase29 import board

HERE=Path(__file__).resolve().parent
SOURCES=('engine.js','tablebase29.js','quotient40.js','packed40.js','external40.js',
         'retrograde40.js','reduction40.js','proof_number40.js','campaign_proof_number40.js',
         'certified_campaign40.js','certified_campaign40.py','io_guard.js','game_records.py',
         'audit_external40.py','audit_retrograde40.py','audit_tablebase29.py',
         'audit_reduction40.py','audit_proof_number40.py','evidence/tablebase29/repetition-counterexample.json')

def canonical_json(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)

def digest(file):
    h=hashlib.sha256()
    with open(file,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def identity(x):
    return hashlib.sha256(canonical_json(x).encode()).hexdigest()

def atomic(file,value):
    fd,tmp=tempfile.mkstemp(prefix='.pending-',dir=file.parent)
    try:
        with os.fdopen(fd,'w') as f:
            f.write(canonical_json(value)+'\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,file)
        if os.name=='posix':
            fd=os.open(file.parent,os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def node(*args):
    p=subprocess.run(['node','certified_campaign40.js',*map(str,args)],cwd=HERE,text=True,
                     stdout=subprocess.PIPE,check=True)
    return json.loads(p.stdout)

def jobs(geometry,preset):
    corpus=node('corpus',geometry)
    out=[]
    for limit in {'smoke':[300],'ci':[50000],'extended':[50000,100000]}[preset]:
        out.append(dict(id=f'{geometry}-graph-{limit}',kind='graph',geometry=geometry,depth=5,
                        limit=limit,maxPages=524288,roots=corpus['roots']))
    ladder={'smoke':[(2,5000)],'ci':[(4,10000),(5,30000)],'extended':[(4,10000),(5,30000),(6,100000)]}[preset]
    for q in corpus['queries']:
        for depth,nodes in ladder:
            for engine in ('pns','reduced'):
                out.append(dict(id=f"{geometry}-{q['id']}-{engine}-{depth}-{nodes}",kind='live',
                                geometry=geometry,engine=engine,depth=depth,nodes=nodes,
                                input=dict(state=q['state'],history=q['history']),query=q['id']))
    return out

def manifest(geometry,preset):
    return dict(version=1,geometry=geometry,preset=preset,sources={f:digest(HERE/f) for f in SOURCES},
                jobs=jobs(geometry,preset))

def inspect_graph(job,file):
    proof=audit_graph(file)
    require(proof['done'] and proof['states']<=job['limit'],'incomplete or over-budget graph')
    with closing(sqlite3.connect(file.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        raw,cursor,size=db.execute('SELECT config,cursor,size FROM meta').fetchone()
        cfg=json.loads(raw)
        roots=[encode(canonical(board(x['state']))) for x in job['roots']]
        require(roots==[x['packedId'] for x in job['roots']]==cfg['roots'],'graph root mismatch')
        require(cfg['depth']==job['depth'] and cfg['limit']==job['limit'] and cfg['maxPages']==job['maxPages'] and cursor==size==proof['states'],'graph budget mismatch')
        edges=db.execute('SELECT count(*) FROM edges').fetchone()[0]
        missing=db.execute('SELECT count(*) FROM edges e WHERE NOT EXISTS(SELECT 1 FROM states s WHERE s.part=(e.dst/2)%64 AND s.id=e.dst)').fetchone()[0]
        root_results=[]
        for x in job['roots']:
            label,rank=db.execute('SELECT label,rank FROM retro_labels WHERE id=?',(x['packedId'],)).fetchone()
            root_results.append(dict(id=x['id'],packedId=x['packedId'],
                value='win' if label==1 else 'loss' if label==2 else 'draw' if proof['closed'] else 'unknown',
                rank=rank if label else None))
        histogram=[dict(label=l,rank=r,n=n) for l,r,n in db.execute('SELECT label,rank,count(*) FROM retro_labels WHERE label<>0 GROUP BY label,rank ORDER BY label,rank')]
        return dict(solved=proof,rootResults=root_results,rankHistogram=histogram,
                    states=size,edges=edges,missing=missing,databaseBytes=file.stat().st_size)

def inspect_live(job,file):
    c=json.loads(file.read_text())
    require(c['state']==job['input']['state'] and c['history']==job['input']['history'],'live query mismatch')
    require(c['depth']==job['depth'] and c['budget']==job['nodes'],'live budget mismatch')
    if job['engine']=='pns':
        result=audit_pns(c)
        require(c['method']=='dual-threshold-pns','wrong engine')
        proof_nodes=sum(len(x['entries']) for x in c['certificates'])
    else:
        result=audit_reduction(c)
        require(c['method']=='reduced-history-dag' and c['reduce'] and c['symmetry'],'wrong reduction configuration')
        proof_nodes=len(c['entries'])
    return dict(result=result['result'],proofNodes=proof_nodes,visited=c['visited'])

def verify_case(job,folder,record):
    require(record['job']==job and record['jobDigest']==identity(job),'job provenance mismatch')
    file=folder/('graph.db' if job['kind']=='graph' else 'proof.json')
    require(record['sha256']==digest(file),'artifact digest mismatch')
    checked=inspect_graph(job,file) if job['kind']=='graph' else inspect_live(job,file)
    require(record['verified']==checked,'saved audit mismatch')
    return checked

def execute_case(job,folder):
    require(re.fullmatch(r'[a-z0-9-]+',job['id']) is not None,'unsafe job ID')
    folder.mkdir(exist_ok=True)
    record_file=folder/'result.json'
    if record_file.exists():
        record=json.loads(record_file.read_text())
        verify_case(job,folder,record)
        return record
    job_file=folder/'job.json'
    if job_file.exists():
        require(json.loads(job_file.read_text())==job,'changed incomplete job')
    else:
        require(not list(folder.iterdir()),'unrecognized incomplete case')
        atomic(job_file,job)
    telemetry=node('work',job_file,folder)
    file=folder/('graph.db' if job['kind']=='graph' else 'proof.json')
    checked=inspect_graph(job,file) if job['kind']=='graph' else inspect_live(job,file)
    if job['kind']=='graph':
        require(all(telemetry[k]==checked[k] for k in ('solved','rootResults','rankHistogram','databaseBytes')),'graph telemetry mismatch')
        require(all(telemetry['graph'][k]==checked[k] for k in ('states','edges','missing')),'graph statistics mismatch')
    else:
        require(all(telemetry[k]==checked[k] for k in ('result','proofNodes','visited')),'live telemetry mismatch')
    record=dict(job=job,jobDigest=identity(job),sha256=digest(file),verified=checked,telemetry=telemetry,
                environment=dict(python=sys.version.split()[0],node=subprocess.check_output(['node','--version'],text=True).strip(),platform=platform.platform()))
    atomic(record_file,record)
    return record

def summarize(cfg,records):
    board_cases=[]
    live_cases=[]
    by_query={}
    for record in records:
        j,v=record['job'],record['verified']
        if j['kind']=='graph':
            board_cases.append(dict(id=j['id'],**v))
        else:
            live_cases.append(dict(id=j['id'],engine=j['engine'],query=j['query'],depth=j['depth'],nodes=j['nodes'],**v))
            group=by_query.setdefault(j['query'],set())
            if v['result']!='unknown':
                group.add(v['result'])
            require(len(group)<=1,'conflicting certified outcomes')
    return dict(campaignDigest=identity(cfg),planned=len(cfg['jobs']),completed=len(records),
                board=board_cases,live=live_cases,
                liveCertified=sum(x['result']!='unknown' for x in live_cases),
                distinctLiveCertified=sum(bool(x) for x in by_query.values()),
                unresolvedLiveQueries=sorted(k for k,v in by_query.items() if not v))

def run(root,geometry,preset,max_cases=None):
    root=Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    cfg=manifest(geometry,preset)
    mf=root/'manifest.json'
    if mf.exists():
        require(json.loads(mf.read_text())==cfg,'campaign manifest mismatch')
    else:
        require(not list(root.iterdir()),'unrecognized campaign directory')
        atomic(mf,cfg)
    records=[]
    new=0
    for job in cfg['jobs']:
        folder=root/job['id']
        if not (folder/'result.json').exists():
            if max_cases is not None and new>=max_cases:
                continue
            new+=1
        record=execute_case(job,folder)
        records.append(record)
        atomic(root/'summary.json',summarize(cfg,records))
        print(canonical_json(dict(id=job['id'],verified=record['verified'])),flush=True)
    result=summarize(cfg,records)
    atomic(root/'summary.json',result)
    return result

def verify(root):
    root=Path(root)
    cfg=json.loads((root/'manifest.json').read_text())
    require(cfg==manifest(cfg['geometry'],cfg['preset']),'campaign source or plan mismatch')
    records=[]
    for job in cfg['jobs']:
        folder=root/job['id']
        if (folder/'result.json').exists():
            record=json.loads((folder/'result.json').read_text())
            verify_case(job,folder,record)
            records.append(record)
    result=summarize(cfg,records)
    require(result==json.loads((root/'summary.json').read_text()),'campaign summary mismatch')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root')
    parser.add_argument('--geometry',choices=['queen','straight'],default='queen')
    parser.add_argument('--preset',choices=['smoke','ci','extended'],default='ci')
    parser.add_argument('--max-cases',type=int)
    parser.add_argument('--verify',action='store_true')
    a=parser.parse_args()
    require(a.max_cases is None or a.max_cases>=0,'invalid case budget')
    result=verify(a.root) if a.verify else run(a.root,a.geometry,a.preset,a.max_cases)
    print(canonical_json(dict(planned=result['planned'],completed=result['completed'],liveCertified=result['liveCertified'],distinctLiveCertified=result['distinctLiveCertified'])))
