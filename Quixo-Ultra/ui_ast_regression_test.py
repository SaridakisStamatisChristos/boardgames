"""Check mutation regression accounting cannot silently drop a prior detection."""
import copy
import unittest
from ui_ast_regression import compare


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(run_id=123, sourceHashes={'app.js': 'a'}, bundleHash='b', generatorHash='g',
                         counts={'detected': 1, 'survived': 1, 'runtime-error': 1},
                         rows=[{'id': 'a', 'status': 'detected'}, {'id': 'b', 'status': 'survived'},
                               {'id': 'c', 'status': 'runtime-error'}])
        self.current = copy.deepcopy(self.base)
        self.current.update(total=3, inputHashes={'ui_ast_candidates.js': 'g'})

    def test_gain(self):
        self.current['rows'][1]['status'] = 'detected'
        self.current['counts'] = {'detected': 2, 'runtime-error': 1}
        result = compare(self.base, self.current)
        self.assertTrue(result['passed'])
        self.assertEqual(result['gained'], ['b'])

    def test_lost_detection_despite_improved_total(self):
        self.current['rows'][0]['status'] = 'timeout'
        self.current['rows'][1]['status'] = 'detected'
        self.current['rows'][2]['status'] = 'detected'
        self.current['counts'] = {'detected': 2, 'timeout': 1}
        result = compare(self.base, self.current)
        self.assertFalse(result['passed'])
        self.assertEqual(result['lost'], ['a'])

    def test_duplicate_and_missing_ids(self):
        self.current['rows'][1]['id'] = 'a'
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            compare(self.base, self.current)
        self.current['rows'][1]['id'] = 'other'
        with self.assertRaisesRegex(ValueError, 'inventory mismatch'):
            compare(self.base, self.current)

    def test_count_mismatch(self):
        self.current['counts'] = {'detected': 3}
        with self.assertRaisesRegex(ValueError, 'status totals'):
            compare(self.base, self.current)

    def test_source_bundle_and_generator_mismatch(self):
        for field, value in [('sourceHashes', {'app.js': 'different'}), ('bundleHash', 'other'),
                             ('inputHashes', {'ui_ast_candidates.js': 'other'})]:
            candidate = copy.deepcopy(self.current)
            candidate[field] = value
            with self.assertRaisesRegex(ValueError, 'rebaseline'):
                compare(self.base, candidate)


if __name__ == '__main__':
    unittest.main()
