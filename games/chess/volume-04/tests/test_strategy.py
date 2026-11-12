"""Chess Codex IV: strict tests for structural truth and real-game provenance."""
from __future__ import annotations
from pathlib import Path
import random
import sys
import tempfile
import unittest
import json

import chess
import chess.pgn
import zstandard

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import features
import build_strategy as builder

class StrategyWitnesses(unittest.TestCase):
    def board(self,fen):
        b=chess.Board(fen)
        self.assertTrue(b.is_valid(),fen)
        return b

    def test_ten_disjoint_named_book_identifiers(self):
        self.assertEqual(len(features.BOOKS),10)
        self.assertEqual(len(set(s[0] for s in features.BOOKS)),10)

    def test_isolated_pawn_and_passer_have_explicit_square(self):
        b=self.board("4k3/8/8/8/3P4/8/8/4K3 w - - 0 1")
        markers=features.evaluate(b)
        self.assertTrue(any(x["pawn"]=="d4" for x in markers[0]["witnesses"]))
        self.assertTrue(any(x["pawn"]=="d4" for x in markers[2]["witnesses"]))

    def test_doubled_pawns_not_evaluative(self):
        b=self.board("4k3/8/8/8/3P4/3P4/8/4K3 w - - 0 1")
        markers=features.evaluate(b)
        self.assertTrue(any(x["file"]=="d" and x["pawn_count"]==2
                       for x in markers[1]["witnesses"]))
        self.assertEqual(markers[1]["strategic_merit"],
                         "not established by predicate")

    def test_rook_open_file(self):
        b=self.board("4k3/8/8/8/8/8/3P4/R3K3 w - - 0 1")
        markers=features.evaluate(b)
        self.assertEqual(markers[4]["witnesses"][0]["rook"],"a1")
        self.assertEqual(markers[4]["witnesses"][0]["file_type"],"open")

    def test_knight_pawn_supported_outpost_candidate(self):
        b=self.board("4k3/p7/8/3N4/2P1P3/8/8/4K3 w - - 0 1")
        markers=features.evaluate(b)
        self.assertIn(5,markers)
        self.assertEqual(markers[5]["witnesses"][0]["knight"],"d5")
        self.assertTrue(markers[5]["witnesses"][0]["supporting_pawns"])

    def test_minor_piece_imbalance(self):
        b=self.board("4k3/8/8/8/8/8/8/2B1KB2 w - - 0 1")
        markers=features.evaluate(b)
        self.assertEqual(markers[6]["witnesses"][0]["holder"],"White")

    def test_pawn_weak_shelter_is_not_attacking_claim(self):
        b=self.board("4k3/8/8/8/8/8/8/4K3 w - - 0 1")
        markers=features.evaluate(b)
        self.assertEqual(markers[7]["witnesses"][0]["shield_count"],0)
        self.assertIn("NOT",markers[7]["witnesses"][0]["caveat"])

    def test_central_tension_is_a_legal_capture(self):
        b=self.board("4k3/8/8/4p3/3P4/8/8/4K3 w - - 0 1")
        markers=features.evaluate(b)
        self.assertTrue(any(w["legal_san"]=="dxe5"
                        for w in markers[8]["witnesses"]))


    def test_central_tension_rejects_pawn_capture_of_knight(self):
        # Pawn d4 can legally take a knight on e5, but that is NOT
        # opposed-pawn structural tension.
        b=self.board("4k3/8/8/4n3/3P4/8/8/4K3 w - - 0 1")
        self.assertNotIn(8,features.evaluate(b))

    def test_central_tension_includes_legal_en_passant_pawn_capture(self):
        b=self.board("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1")
        markers=features.evaluate(b)
        self.assertTrue(any(w["legal_uci"]=="e5d6"
                        for w in markers[8]["witnesses"]))

    def test_pawn_islands_from_file_geometry(self):
        b=self.board("4k3/8/8/8/8/8/P1P5/4K3 w - - 0 1")
        markers=features.evaluate(b)
        self.assertEqual(markers[9]["witnesses"][0]["white_count"],2)

    def test_reject_invalid_board(self):
        invalid=chess.Board(None)
        with self.assertRaises(ValueError):
            features.evaluate(invalid)

def game_fixture():
    rng=random.Random(126)
    g=chess.pgn.Game()
    g.headers["Site"]="https://lichess.org/ABCDEFGH"
    g.headers["WhiteElo"]="1700"
    g.headers["BlackElo"]="1600"
    g.headers["Date"]="2013.01.01"
    g.headers["Result"]="1-0"
    board=g.board()
    node=g
    for _ in range(55):
        if board.is_game_over():break
        choices=sorted(board.legal_moves,key=lambda m:m.uci())
        if not choices:break
        move=choices[rng.randrange(len(choices))]
        node=node.add_variation(move)
        board.push(move)
    return g

class SourcePipeline(unittest.TestCase):
    def test_legal_real_game_position_and_replay(self):
        game=game_fixture()
        moves=list(game.mainline_moves())
        self.assertGreaterEqual(len(moves),35)
        self.assertEqual(builder.game_identity(game,moves),"ABCDEFGH")
        candidates=builder.eligible_positions(game,"ABCDEFGH")
        for book,rec in candidates.items():
            self.assertEqual(rec["book"],book+1)
            self.assertEqual(rec["source_game_id"],"ABCDEFGH")
            board=chess.Board(rec["fen"])
            self.assertTrue(board.is_valid())
            self.assertIn(chess.Move.from_uci(rec["played_move_uci"]),board.legal_moves)
            self.assertEqual(builder.canonical_key(board),
                             rec["canonical_position_key"])
            self.assertEqual(rec["verification"]["engine"],"not_analyzed")

    def test_streamed_pgn_zstandard_input(self):
        game=game_fixture()
        data=str(game)+"\n\n"
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"fixture.pgn.zst"
            source.write_bytes(zstandard.ZstdCompressor().compress(data.encode()))
            restored=list(builder.open_games(source))
            self.assertEqual(len(restored),1)
            self.assertEqual(restored[0].headers.get("Site"),
                             "https://lichess.org/ABCDEFGH")

    def test_reject_inadequate_exercises_with_structured_error(self):
        game=game_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"fixture.pgn.zst"
            source.write_bytes(zstandard.ZstdCompressor().compress(
                (str(game)+"\n\n").encode()))
            with self.assertRaisesRegex(RuntimeError,"strict ten-book target"):
                builder.select_games(source,per_book=1,min_elo=1200)

    def test_export_and_30_pdf_contract_offline_sample(self):
        game=game_fixture()
        candidates=builder.eligible_positions(game,"ABCDEFGH")
        if not candidates:self.skipTest("synthetic game had no eligible structure")
        rec=next(iter(candidates.values()))
        grouped=[[] for _ in features.BOOKS]
        grouped[rec["book"]-1]=[rec]
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"publication"
            meta=builder.export(grouped,{"selected_counts":[len(x) for x in grouped],
                "engine_reviewed":0}, {"sha256":"fixture"},out)
            from print_strategy import print_all
            print_all(grouped,out)
            builder.checksum_release(out)
            self.assertTrue((out/"SHA256SUMS").is_file())
            self.assertEqual(len(list(out.rglob("problems.pdf"))),1)
            self.assertEqual(len(list(out.rglob("solutions.pdf"))),1)
            self.assertEqual(len(list(out.rglob("cards.pdf"))),1)
            self.assertEqual(len(list(out.rglob("positions.pgn"))),10)
            self.assertEqual(meta["selected_unique_real_game_ids"],1)
            target=list(out.rglob("positions.jsonl"))
            loaded=[json.loads(x.read_text().splitlines()[0])
                    for x in target if x.read_text().strip()]
            self.assertEqual(len(loaded),1)
            self.assertFalse(loaded[0]["verification"]["human_annotation"]=="approved")

if __name__=="__main__":
    unittest.main()
