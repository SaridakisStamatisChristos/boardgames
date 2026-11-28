"""Synthetic independent fixture for overlapping CDP capture accounting."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import browser_coverage as C
class Coverage(unittest.TestCase):
 def test_differently_partitioned_runs(self):
  with tempfile.TemporaryDirectory() as name:
   root=Path(name);src='abcdefghij';(root/'ui.js').write_text(src);folder=root/'captures';folder.mkdir()
   # Uncalled function: broad zero range. A later call reports subranges.
   def capture(name,ranges):
    (folder/name).write_text(json.dumps([{'source':src,'functions':[{'ranges':[{'startOffset':a,'endOffset':b,'count':c} for a,b,c in ranges]}]}]))
   capture('a.json',[(0,10,0)]);capture('b.json',[(0,5,1),(5,10,1)])
   with patch.object(C,'ROOT',root):
    q=C.summary(folder);self.assertEqual(q['range_percent'],200/3);self.assertEqual(q['canonical_range_percent'],100);self.assertEqual(q['raw_zero_ranges_fully_executed_in_union'],1)
    capture('b.json',[(0,5,1),(5,10,0)]);q=C.summary(folder);self.assertEqual(q['canonical_range_percent'],50);self.assertEqual(q['source_unit_percent'],50);self.assertEqual(q['raw_zero_ranges_fully_executed_in_union'],0)
    # Nested zero-count subrange must override a positive enclosing range.
    capture('b.json',[(0,10,1),(3,7,0)]);q=C.summary(folder);self.assertEqual(q['source_unit_percent'],60);self.assertEqual(q['canonical_executed_ranges'],2);self.assertEqual(q['canonical_ranges'],3)
if __name__=='__main__':unittest.main()
