"""Reproducible legality, source-FEN transformation and edition smoke tests."""
import csv
import importlib.util
from pathlib import Path
import tempfile
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
spec = importlib.util.spec_from_file_location("build",ROOT/"tools"/"build.py")
build = importlib.util.module_from_spec(spec)
sys.modules["build"] = build
spec.loader.exec_module(build)


class ChessCodexContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT/"tests"/"fixtures"/"lichess_sample.csv").open(newline="") as f:
            cls.rows=list(csv.DictReader(f))

    def test_solution_fen_is_after_setup(self):
        import chess
        row=self.rows[0]
        p=build.normalize(row)
        before=chess.Board(row["FEN"])
        before.push_uci(p["setup_move_uci"])
        self.assertEqual(p["fen"],before.fen())
        self.assertEqual(p["solution_uci"],row["Moves"].split()[1:])
        self.assertEqual(p["side_to_move"],"White")

    def test_each_official_sample_replays(self):
        import chess
        for row in self.rows:
            with self.subTest(id=row["PuzzleId"]):
                p=build.normalize(row)
                b=chess.Board(p["fen"])
                for u in p["solution_uci"]:
                    m=chess.Move.from_uci(u)
                    self.assertIn(m,b.legal_moves)
                    b.push(m)

    def test_illegal_setup_is_rejected(self):
        row=dict(self.rows[0])
        row["Moves"]="a1a8 "+row["Moves"]
        with self.assertRaises(ValueError):
            build.normalize(row)

    def test_band_quota_is_exact(self):
        for n in (1,2,3,4,10,100,1000):
            self.assertEqual(sum(build.quotas(n)),n)

    def test_source_hash_and_sample_print(self):
        import json
        with tempfile.TemporaryDirectory() as temp:
            group,qa=build.select(
                str(ROOT/"tests"/"fixtures"/"lichess_sample.csv"),
                n=3,partial=True)
            self.assertGreater(qa["legal_verified"],0)
            self.assertEqual(qa["engine_checked"],0)
            manifest=build.emit(group,qa,temp)
            from print_editions import print_editions
            print_editions(group,temp)
            self.assertTrue(manifest.exists())
            self.assertTrue(list(Path(temp).rglob("problems.pdf")))
            self.assertTrue(list(Path(temp).rglob("solutions.pdf")))
            self.assertTrue(list(Path(temp).rglob("cards.pdf")))
            self.assertTrue(list(Path(temp).rglob("puzzles.pgn")))
            self.assertEqual(json.loads(manifest.read_text())["legal_verified"],
                             qa["legal_verified"])
            self.assertFalse(qa["publication_ready"])

if __name__=="__main__":
    unittest.main()
