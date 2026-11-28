from verify_release import CORE,check_coverage
import unittest
class Gate(unittest.TestCase):
    def fixture(self):return '\n'.join(f'# {m} | 100.00 | 95.01 | 100.00 |' for m in CORE)
    def test_individual_gate(self):
        text=self.fixture();self.assertEqual(len(check_coverage(text)),len(CORE));self.assertEqual(len(check_coverage("# start of coverage report\n# --------\n# file | line % | branch % | funcs % |\n# --------\n"+text)),len(CORE))
        for bad in (text.replace('95.01','95.00',1),text.replace('95.01','94.99',1),text.replace('100.00','94.99',1), '\n'.join(text.splitlines()[1:]),text+'\n'+text.splitlines()[0]):
            with self.assertRaises(ValueError):check_coverage(bad)
if __name__=='__main__':unittest.main()
