"""Verify campaign inputs remain frozen and source drift fails closed."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from ui_ast_mutation import INPUTS, capture_inputs, verify_inputs

class SnapshotTests(TestCase):
    def test_snapshot_and_detect_drift(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)/'root';snapshot=Path(tmp)/'snapshot';root.mkdir();snapshot.mkdir()
            for name in INPUTS:(root/name).write_bytes(name.encode())
            hashes=capture_inputs(root,snapshot)
            self.assertEqual(set(hashes),set(INPUTS))
            verify_inputs(snapshot,hashes)
            (root/'ui_protocol_test.py').write_bytes(b'changed test')
            self.assertEqual((snapshot/'ui_protocol_test.py').read_bytes(),b'ui_protocol_test.py')
            with self.assertRaisesRegex(RuntimeError,'ui_protocol_test.py'):verify_inputs(root,hashes)
            (snapshot/'app.js').write_bytes(b'changed controller')
            with self.assertRaisesRegex(RuntimeError,'app.js'):verify_inputs(snapshot,hashes)

if __name__=='__main__':main()
