"""Independent offline FEN, tablebase-contract, PDF and PGN tests."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

import chess

TOOLS=Path(__file__).resolve().parents[1]/"tools"
sys.path.insert(0,str(TOOLS))
spec=importlib.util.spec_from_file_location("build_endgames",TOOLS/"build_endgames.py")
eg=importlib.util.module_from_spec(spec)
sys.modules["build_endgames"]=eg
spec.loader.exec_module(eg)


def sample_board():
    b=chess.Board("4k3/8/8/8/8/8/8/3QK3 w - - 0 1")
    assert b.is_valid()
    return b


def fake_tablebase(b, cat="win"):
    return {
       "category":cat,"dtz":10,"precise_dtz":10,"dtm":20,
       "moves":[{
          "uci":m.uci(),"san":b.san(m),
          "category":"loss" if cat=="win" else "draw",
          "dtz":-9,"precise_dtz":-9,"dtm":-19,"zeroing":False,
       } for m in b.legal_moves],
    }


class EndgameValidation(unittest.TestCase):
    def test_all_ten_families_have_deterministic_valid_positions(self):
        for book in range(len(eg.MATERIAL)):
            found=[]
            for serial in range(400):
                board=eg.position(20261105,book,serial)
                if board is not None:
                    self.assertTrue(board.is_valid())
                    self.assertFalse(board.is_game_over())
                    self.assertLessEqual(len(board.piece_map()),7)
                    self.assertEqual(board.halfmove_clock,0)
                    found.append(board.fen())
                    if len(found)==3: break
            self.assertEqual(len(found),3,eg.MATERIAL[book][0])

    def test_complete_legal_moves_and_key(self):
        b=sample_board()
        data=eg.validated_result(b,fake_tablebase(b))
        self.assertEqual(data["legal_count"],len(list(b.legal_moves)))
        self.assertEqual(data["root_category"],"win")
        self.assertEqual(data["preserving_count"],data["legal_count"])
        p=eg.certificate(b,fake_tablebase(b),0,3,11)
        self.assertEqual(len(p["preserving_uci"]),p["legal_move_count"])

    def test_missing_move_rejected(self):
        b=sample_board()
        evidence=fake_tablebase(b)
        evidence["moves"].pop()
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            eg.validated_result(b,evidence)

    def test_illegal_move_rejected(self):
        b=sample_board()
        evidence=fake_tablebase(b)
        evidence["moves"][0]["uci"]="a1a8"
        with self.assertRaises(ValueError):
            eg.validated_result(b,evidence)

    def test_incorrect_san_rejected(self):
        b=sample_board()
        evidence=fake_tablebase(b)
        evidence["moves"][0]["san"]="Qh5#"
        with self.assertRaises(ValueError):
            eg.validated_result(b,evidence)

    def test_cursed_win_rejected(self):
        b=sample_board()
        evidence=fake_tablebase(b)
        evidence["category"]="cursed-win"
        with self.assertRaisesRegex(ValueError,"Unsupported WDL"):
            eg.validated_result(b,evidence)

    def test_alternatives_are_not_hidden(self):
        b=sample_board()
        evidence=fake_tablebase(b)
        evidence["moves"][1]["category"]="draw"
        result=eg.validated_result(b,evidence)
        self.assertEqual(result["preserving_count"],result["legal_count"]-1)

    def test_pdf_pgn_jsonl_artifacts_offline(self):
        b=sample_board()
        p=eg.certificate(b,fake_tablebase(b),0,1,20261105)
        p["mainline"]=eg.verify_mainline(
            p,{"mainline":[{"uci":p["key_uci"],"san":p["key_san"],"dtz":-9}]})
        groups=[[p]]+[[] for _ in range(len(eg.MATERIAL)-1)]
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            eg.export(groups,{"publication_ready":False},out)
            from print_endgames import render_editions
            render_editions(groups,out)
            eg.checksums(out)
            self.assertTrue((out/"SHA256SUMS").exists())
            self.assertTrue(list(out.rglob("problems.pdf")))
            self.assertTrue(list(out.rglob("solutions.pdf")))
            self.assertTrue(list(out.rglob("cards.pdf")))
            self.assertTrue(list(out.rglob("endgames.pgn")))
            records=list(out.rglob("endgames.jsonl"))
            self.assertEqual(sum(bool(x.read_text().strip()) for x in records),1)
            nonempty=next(f for f in records if f.read_text().strip())
            self.assertEqual(json.loads(nonempty.read_text())["id"],p["id"])

if __name__=="__main__":
    unittest.main()
