import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_coverage import audit
from coverage import scan_shard


class AuditTests(unittest.TestCase):
    def test_gap_free_and_missing_ranges(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp)
            scan_shard(2000,2,d/'a.jsonl')
            scan_shard(2002,2,d/'b.jsonl')
            paths=[d/'a.manifest.json',d/'b.manifest.json']
            complete=audit(paths,2000,4)
            self.assertTrue(complete['verified_complete_for_target_scope'])
            self.assertFalse(complete['entire_nominal_state_space_covered'])
            self.assertEqual(complete['target_nominal_states'],200)
            partial=audit(paths[:1],2000,4)
            self.assertFalse(partial['verified_complete_for_target_scope'])
            self.assertEqual(partial['missing_layout_intervals'],[[2002,2004]])
            with self.assertRaises(ValueError):
                audit([paths[0],paths[0]],2000,4)

    def test_manifest_without_data_is_not_verified(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp)
            scan_shard(1000,1,d/'one.jsonl')
            (d/'one.jsonl').unlink()
            self.assertFalse(audit([d/'one.manifest.json'],1000,1)['verified_complete_for_target_scope'])


if __name__=='__main__':
    unittest.main()
