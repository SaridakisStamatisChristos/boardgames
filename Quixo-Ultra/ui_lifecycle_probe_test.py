"""Short-circuit evidence must be complete, named, and assertion-backed."""
import unittest
from ui_lifecycle_probe import PROBE_NAMES, probe_detected

class ProbeEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.rows=[{'name':name,'status':'PASS'} for name in PROBE_NAMES]

    def fail(self,index=0,error='Error: ASSERT: concrete behavioral mismatch'):
        self.rows[index].update(status='FAIL',error=error)

    def test_explicit_assertion_with_complete_probe_inventory(self):
        self.fail()
        self.assertTrue(probe_detected(self.rows))

    def test_passing_probe_cannot_short_circuit(self):
        self.assertFalse(probe_detected(self.rows))

    def test_missing_duplicate_reordered_or_extra_case_cannot_short_circuit(self):
        self.fail()
        for rows in (self.rows[:-1],self.rows+[self.rows[0]],list(reversed(self.rows)),self.rows+[{'name':'other','status':'PASS'}]):
            self.assertFalse(probe_detected(rows))

    def test_runtime_or_timeout_is_not_detection(self):
        for error in ('TimeoutError: expired','TypeError: undefined','Page.evaluate: Error: ASSERT: harness exception'):
            self.fail(error=error)
            self.assertFalse(probe_detected(self.rows))

    def test_page_exception_alone_is_not_detection(self):
        self.rows.append({'name':'uncaught page exceptions','status':'FAIL','error':'Error: ASSERT: untrusted page exception'})
        # Exception-only rows are not part of the named probe inventory.
        self.assertFalse(probe_detected(self.rows))

if __name__=='__main__':unittest.main()
