"""Chess Codex III independent contracts: legality, transposition and prints."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

import chess

ROOT=Path(__file__).resolve().parents[1]
TOOLS=ROOT/"tools"
sys.path.insert(0,str(TOOLS))
spec=importlib.util.spec_from_file_location("build_openings",TOOLS/"build_openings.py")
mod=importlib.util.module_from_spec(spec)
sys.modules["build_openings"]=mod
spec.loader.exec_module(mod)

def row(identifier,eco,name,pgn):
    return {
        "record_id":identifier,
        "source_filename":eco[0].lower()+".tsv",
        "source_line":2,
        "eco":eco,"name":name,"pgn_source":pgn,
    }

class OpeningContracts(unittest.TestCase):
    def test_ten_books_and_exact_eco_ranges(self):
        self.assertEqual(len(mod.BOOKS),10)
        self.assertEqual(mod.group_for("A00"),0)
        self.assertEqual(mod.group_for("A99"),1)
        self.assertEqual(mod.group_for("B50"),3)
        self.assertEqual(mod.group_for("C89"),5)
        self.assertEqual(mod.group_for("E99"),9)

    def test_legal_pgn_to_named_terminal(self):
        graph,edges={},{}
        source=row("r1","B20","Sicilian Defense","1. e4 c5 2. Nf3")
        moments=mod.parse_record(source,graph,edges)
        self.assertEqual(len(moments),3)
        self.assertEqual([m["catalogued_next_san"] for m in moments],
                         ["e4","c5","Nf3"])
        for p in moments:
            b=chess.Board(p["fen"])
            mv=chess.Move.from_uci(p["catalogued_next_uci"])
            self.assertIn(mv,b.legal_moves)
            b.push(mv)
            self.assertEqual(mod.key(b),p["after_key"])
        self.assertEqual(source["terminal_key"],moments[-1]["after_key"])
        self.assertTrue(moments[-1]["is_named_terminal_move"])

    def test_transpositions_merge_nodes_not_histories(self):
        graph,edges={},{}
        a=row("t1","A04","Reti route","1. Nf3 d5 2. d4")
        b=row("t2","D00","Queen pawn route","1. d4 d5 2. Nf3")
        mod.parse_record(a,graph,edges)
        mod.parse_record(b,graph,edges)
        self.assertEqual(a["terminal_key"],b["terminal_key"])
        node=graph[a["terminal_key"]]
        self.assertEqual(len(node["histories"]),2)
        self.assertEqual(len(node["named_terminals"]),2)

    def test_rejects_illegal_pgn(self):
        graph,edges={},{}
        bad=row("x","B20","Bad","1. e4 e5 2. Qh5 Ke7 3. Qxf7#")
        # The position may allow Ke7; force an obviously impossible move instead.
        bad["pgn_source"]="1. e4 e5 2. Qh5 Ra5"
        with self.assertRaises(ValueError):
            mod.parse_record(bad,graph,edges)

    def test_canonical_key_respects_castling(self):
        a=chess.Board()
        b=chess.Board()
        b.castling_rights=0
        self.assertNotEqual(mod.key(a),mod.key(b))
        self.assertEqual(len(mod.key(a).split()),4)

    def test_route_selection_keeps_distinct_record_contexts(self):
        a=row("aa","A00","Amar Opening","1. Nh3 d5")
        b=row("bb","A01","Larsen Opening","1. b3 d5")
        nodes,edges={},{}
        x=mod.parse_record(a,nodes,edges)
        y=mod.parse_record(b,nodes,edges)
        buckets=[[(a,x),(b,y)] for _ in range(10)]
        got=mod.select(buckets,2)
        self.assertEqual(len(got[0]),2)
        self.assertEqual({z["source_record_id"] for z in got[0]},{"aa","bb"})
        mod.attach_context(got,nodes,edges)
        self.assertEqual(got[0][0]["verification"]["engine"],"not_run")
        self.assertIn("source-recorded continuation",mod.explain(got[0][0]))

    def test_pdf_card_and_graph_jsonl_export(self):
        a=row("aa","A00","Amar Opening","1. Nh3 d5 2. g3")
        nodes,edges={},{}
        z=mod.parse_record(a,nodes,edges)
        selected=[[z[-1]]]+[[] for _ in range(9)]
        mod.attach_context(selected,nodes,edges)
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            src=root/"source"
            src.mkdir()
            for fname in list(mod.EXPECTED_ROWS)+["README.md","COPYING.txt"]:
                (src/fname).write_text("fixture\n",encoding="utf8")
            (src/"source_manifest.json").write_text("{}")
            out=root/"edition"
            mod.publish([a],nodes,edges,selected,{"publication_ready":False},src,out)
            from print_openings import render_editions
            render_editions(selected,out)
            mod.checksums(out)
            self.assertEqual(len(list(out.rglob("problems.pdf"))),1)
            self.assertEqual(len(list(out.rglob("solutions.pdf"))),1)
            self.assertEqual(len(list(out.rglob("cards.pdf"))),1)
            self.assertEqual(sum(bool(f.read_text().strip()) for f in out.rglob("route_moments.pgn")),1)
            self.assertEqual(sum(1 for _ in open(out/"named_openings.jsonl")),1)
            self.assertTrue((out/"opening_graph.jsonl").exists())
            self.assertTrue((out/"opening_edges.jsonl").exists())
            self.assertTrue((out/"SHA256SUMS").exists())

if __name__=="__main__":
    unittest.main()
