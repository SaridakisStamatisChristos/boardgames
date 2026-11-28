"""Real graph, process recovery, corruption and differential tests for KM4-04B."""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing, ExitStack
from pathlib import Path
from sharded40 import prepare,initialize,emit,apply,run,status,bundle,shard_path,read_bundle
from audit_sharded40 import audit

HERE=Path(__file__).resolve().parent
def build(file,geometry='queen',limit=600,depth=3,terminal=False):
    code="""const E=require('./engine'),{Graph}=require('./external40'),{Retrograde}=require('./retrograde40');
    const [file,g,limit,depth,terminal]=process.argv.slice(1);
    const roots=terminal==='1'?[E.state([[3,10,17,24,52],[1,8,15,22,29]],[52,29],1,g)]:
     [E.initial(g),E.state([[2,11,12,46,53],[6,9,18,39,54]],[46,18],1,g)];
    let x=new Graph(file,roots,{depth:+depth,limit:+limit});x.run();x.close();
    let r=new Retrograde(file);console.log(JSON.stringify(r.run()));r.close();"""
    return json.loads(subprocess.check_output(['node','-e',code,str(file),geometry,str(limit),str(depth),str(int(terminal))],cwd=HERE,text=True))
def comparison(graph,root,n):
    with ExitStack() as stack:
        db=stack.enter_context(closing(sqlite3.connect(graph)))
        shards=[stack.enter_context(closing(sqlite3.connect(shard_path(root,s)))) for s in range(n)]
        for i,v,r in db.execute('SELECT id,label,rank FROM retro_labels'):
            got=shards[i//2%n].execute('SELECT label,rank FROM labels WHERE id=?',(i,)).fetchone()
            if v:
                assert got==(v,r),(i,got,v,r)
            else:
                assert got[0]==0,(i,got,v)
def crash(root,s,r,event):
    code="""import os,sys
from sharded40 import apply
def die(x):
    if x==sys.argv[4]: os._exit(79)
apply(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),die)"""
    return subprocess.run([sys.executable,'-c',code,str(root),str(s),str(r),event],cwd=HERE).returncode

class Sharded(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir=Path(self.temp.name)
        self.graph=self.dir/'graph.db'
        self.root=self.dir/'shards'
    def initialize(self,n=3,**kwargs):
        prepare(self.graph,self.root,n,**kwargs)
        for s in range(n):
            initialize(self.graph,self.root,s)
    def finish(self,n=3,**kwargs):
        result=run(self.graph,self.root,n,workers=min(n,3),**kwargs)
        self.assertTrue(result['done'])
        verified=audit(self.graph,self.root)
        for key in result:
            self.assertEqual(result[key],verified[key])
        comparison(self.graph,self.root,n)
        return result
    def test_geometries_and_shard_counts(self):
        for g in ('queen','straight'):
            graph=self.dir/(g+'.db')
            ref=build(graph,g,1200)
            for n in (1,3,5):
                with self.subTest(g=g,n=n):
                    root=self.dir/(g+str(n))
                    got=run(graph,root,n,workers=min(3,n))
                    self.assertTrue(got['done'])
                    self.assertEqual(got['counts'],ref['counts'])
                    self.assertEqual(audit(graph,root)['counts'],ref['counts'])
                    comparison(graph,root,n)
    def test_missing_and_corrupt_messages(self):
        build(self.graph)
        self.initialize()
        emit(self.root,0,0)
        with self.assertRaises(FileNotFoundError):
            apply(self.root,0,0)
        for s in (1,2):
            emit(self.root,s,0)
        f=bundle(self.root,0,0)/'00.jsonl'
        original=f.read_bytes()
        f.write_bytes(original+b'corrupt')
        with self.assertRaisesRegex(ValueError,'corrupt'):
            apply(self.root,0,0)
        f.write_bytes(original)
        self.assertEqual(status(self.root)['rounds'],[0,0,0])
        self.finish()
    def test_real_crash_and_partial_barrier(self):
        ref=build(self.graph)
        self.initialize()
        for s in range(3):
            emit(self.root,s,0)
        # Find a destination that actually receives a message.
        dest=next(d for d in range(3) if any(read_bundle(self.root,0,s)['files'][d]['count'] for s in range(3)))
        self.assertEqual(crash(self.root,dest,0,'after-message'),79)
        self.assertEqual(status(self.root)['rounds'],[0,0,0])
        self.assertEqual(crash(self.root,dest,0,'before-commit'),79)
        self.assertEqual(status(self.root)['rounds'],[0,0,0])
        self.assertEqual(crash(self.root,dest,0,'after-commit'),79)
        self.assertEqual(status(self.root)['rounds'][dest],1)
        self.assertFalse(status(self.root)['done'])
        apply(self.root,dest,0) # duplicate replay must not decrement twice
        self.assertEqual(self.finish()['counts'],ref['counts'])
    def test_budget_resume_and_provenance(self):
        ref=build(self.graph)
        a=run(self.graph,self.root,3,max_rounds=0)
        self.assertFalse(a['done'])
        a=run(self.graph,self.root,3,max_rounds=1)
        self.assertFalse(a['done'])
        self.assertEqual(a['round'],1)
        with self.assertRaisesRegex(ValueError,'incompatible'):
            prepare(self.graph,self.root,4)
        self.assertEqual(self.finish()['counts'],ref['counts'])
    def test_terminal_and_empty_shards(self):
        ref=build(self.graph,limit=2,depth=0,terminal=True)
        a=run(self.graph,self.root,8,workers=3)
        self.assertTrue(a['done'])
        self.assertTrue(a['closed'])
        self.assertEqual(a['counts'],ref['counts'])
        self.assertEqual(audit(self.graph,self.root)['messages'],0)
    def test_tampered_proof_and_transcript(self):
        build(self.graph)
        self.finish()
        for s in range(3):
            with closing(sqlite3.connect(shard_path(self.root,s))) as z:
                row=z.execute('SELECT id FROM labels WHERE label=1 AND witness IS NOT NULL LIMIT 1').fetchone()
                if row:
                    with z:
                        z.execute('UPDATE labels SET witness=id WHERE id=?',row)
                    with self.assertRaisesRegex(ValueError,'witness'):
                        audit(self.graph,self.root)
                    return
        self.fail('missing nonterminal win fixture')
    def test_message_budget(self):
        build(self.graph,limit=1200)
        # Calculate the exact required payload independently from the reference graph.
        with closing(sqlite3.connect(self.graph)) as db:
            rows=db.execute('SELECT e.dst,e.src,t.terminal FROM edges e JOIN states t ON t.id=e.dst WHERE t.terminal IN (1,2) ORDER BY e.dst,e.src')
            required=sum(len((json.dumps(list(row),separators=(',',':'))+'\n').encode()) for row in rows)
        self.assertGreater(required,1)
        self.initialize(n=1,max_bundle_bytes=required-1)
        with self.assertRaisesRegex(ValueError,'budget'):
            emit(self.root,0,0)
        self.assertFalse(bundle(self.root,0,0).exists())
        self.assertEqual(status(self.root)['round'],0)
        self.assertEqual(list(self.root.glob('.bundle-*')),[])
        # Exact boundary is accepted, with every expected byte retained.
        self.root=self.dir/'exact-budget'
        self.initialize(n=1,max_bundle_bytes=required)
        m=emit(self.root,0,0)
        self.assertEqual(m['files'][0]['bytes'],required)
        self.assertEqual(read_bundle(self.root,0,0),m)
        print('Measured round-zero payload:',required,'bytes',flush=True)
    def test_completed_transcript_tampering(self):
        build(self.graph)
        self.finish()
        folder=bundle(self.root,0,0)
        m=json.loads((folder/'manifest.json').read_text())
        m['frontier']+=1
        (folder/'manifest.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,'frontier'):
            audit(self.graph,self.root)
    def test_false_empty_frontier_cannot_terminate(self):
        build(self.graph,limit=2,depth=0,terminal=True)
        self.initialize(n=1)
        m=emit(self.root,0,0)
        self.assertEqual(m['frontier'],1)
        self.assertEqual(m['files'][0]['count'],0)
        m['frontier']=0
        (bundle(self.root,0,0)/'manifest.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,'frontier disagrees'):
            status(self.root)
    def test_frozen_winning_obligations_tampering(self):
        build(self.graph)
        self.finish()
        for s in range(3):
            with closing(sqlite3.connect(shard_path(self.root,s))) as z:
                row=z.execute('SELECT id FROM labels WHERE label=1 AND witness IS NOT NULL AND remaining>0 LIMIT 1').fetchone()
                if row:
                    with z:
                        z.execute('UPDATE labels SET remaining=remaining-1 WHERE id=?',row)
                    with self.assertRaisesRegex(ValueError,'frozen obligations'):
                        audit(self.graph,self.root)
                    return
        self.fail('missing nonterminal win fixture')
if __name__=='__main__':
    unittest.main()
