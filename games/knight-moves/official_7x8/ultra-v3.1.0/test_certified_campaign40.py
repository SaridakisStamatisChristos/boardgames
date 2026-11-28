"""Campaign interruption, identity, tampering and independent audit regressions."""
import json
import tempfile
import unittest
from pathlib import Path
from certified_campaign40 import run,verify,manifest,execute_case,summarize,atomic

class Campaign(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'campaign'
    def test_partial_resume_and_independent_verification(self):
        first=run(self.root,'queen','smoke',max_cases=1)
        self.assertEqual(first['completed'],1)
        self.assertEqual(len(first['board']),1)
        self.assertEqual(verify(self.root),first)
        second=run(self.root,'queen','smoke',max_cases=2)
        self.assertEqual(second['completed'],3)
        self.assertEqual(verify(self.root),second)
        self.assertEqual(run(self.root,'queen','smoke',max_cases=0),second)
        with self.assertRaisesRegex(ValueError,'manifest mismatch'):
            run(self.root,'straight','smoke',max_cases=0)
        final=run(self.root,'queen','smoke')
        self.assertEqual(final['completed'],final['planned'])
        self.assertGreater(final['liveCertified'],0)
        self.assertEqual(verify(self.root),final)
    def test_tampered_result_and_artifact(self):
        run(self.root,'straight','smoke',max_cases=2)
        cfg=json.loads((self.root/'manifest.json').read_text())
        job=cfg['jobs'][1]
        folder=self.root/job['id']
        record_file=folder/'result.json'
        record=json.loads(record_file.read_text())
        bad=dict(record)
        bad['jobDigest']='0'*64
        atomic(record_file,bad)
        with self.assertRaisesRegex(ValueError,'job provenance'):
            verify(self.root)
        atomic(record_file,record)
        proof=folder/'proof.json'
        proof.write_bytes(proof.read_bytes()+b' ')
        with self.assertRaisesRegex(ValueError,'artifact digest'):
            verify(self.root)
    def test_unpublished_case_resumes_and_summary_rejects_conflict(self):
        cfg=manifest('queen','smoke')
        job=cfg['jobs'][0]
        self.root.mkdir()
        folder=self.root/job['id']
        record=execute_case(job,folder)
        (folder/'result.json').unlink()
        recovered=execute_case(job,folder)
        self.assertEqual(record['verified'],recovered['verified'])
        j=cfg['jobs'][1]
        a=dict(job=j,verified=dict(result='win'))
        b=dict(job=j,verified=dict(result='loss'))
        with self.assertRaisesRegex(ValueError,'conflicting'):
            summarize(cfg,[a,b])
    def test_zero_budget_and_unknown_directory(self):
        s=run(self.root,'queen','smoke',max_cases=0)
        self.assertEqual(s['completed'],0)
        self.assertEqual(verify(self.root),s)
        other=self.root.parent/'other'
        other.mkdir()
        (other/'unrelated').write_text('preserve')
        with self.assertRaisesRegex(ValueError,'unrecognized'):
            run(other,'queen','smoke',max_cases=0)

if __name__=='__main__':
    unittest.main()
