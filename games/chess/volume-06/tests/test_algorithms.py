"""Chess Codex VI: differential algorithms, legal moves, adversarial inputs.

The oracle for the exact finite chess search is independently written
negamax without pruning. Python-chess is the independently maintained rules
reference. These tests do NOT certify infinite-horizon chess solving.
"""
import json
import random
import sys
from pathlib import Path
import unittest
import chess

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"algorithms"))
import reference as ref
import abstract_games as dag
import retrograde
import uct

class ChessRules(unittest.TestCase):
    def test_perft_starting_position_known_counts(self):
        b=chess.Board()
        for d,known in [(0,1),(1,20),(2,400),(3,8902),(4,197281)]:
            self.assertEqual(ref.perft(b,d),known)
        self.assertEqual(b.fen(),chess.STARTING_FEN)

    def test_perft_promotion_and_en_passant(self):
        b=ref.replay(["e2e4","a7a6","e4e5","d7d5"])
        self.assertIn(chess.Move.from_uci("e5d6"),b.legal_moves)
        key=ref.graph_key(b)
        self.assertIn("d6",key)
        before=b.fen()
        ref.perft(b,2)
        self.assertEqual(b.fen(),before)

    def test_castling_and_legal_replay(self):
        b=ref.replay(["e2e4","e7e5","g1f3","b8c6","f1e2","g8f6"])
        self.assertIn(chess.Move.from_uci("e1g1"),b.legal_moves)
        with self.assertRaises(ValueError):
            ref.replay(["e2e5"])

    def test_history_sensitive_threefold_claim(self):
        cycle=["g1f3","g8f6","f3g1","f6g8"]
        b=ref.replay(cycle*2)
        fresh=chess.Board(b.fen())
        self.assertEqual(ref.graph_key(b),ref.graph_key(fresh))
        self.assertTrue(b.can_claim_threefold_repetition())
        self.assertFalse(fresh.can_claim_threefold_repetition())
        self.assertNotEqual(ref.history_key(b),ref.history_key(fresh))

    def test_50_move_claim_is_not_75_automatic(self):
        b=chess.Board("8/8/8/8/8/8/2k5/K6R w - - 100 1")
        self.assertTrue(b.is_valid())
        self.assertIsNone(ref.terminal(b,claim_draw=False))
        self.assertEqual(ref.terminal(b,claim_draw=True),0)
        b.halfmove_clock=150
        self.assertEqual(ref.terminal(b,claim_draw=False),0)

    def test_checkmate_not_stalemate(self):
        b=ref.replay(["f2f3","e7e5","g2g4","d8h4"])
        self.assertTrue(b.is_checkmate())
        self.assertEqual(ref.terminal(b),-ref.MATE)
        self.assertEqual(ref.alphabeta(b,3).value,-ref.MATE)
        self.assertEqual(ref.negamax(b,3).best_move,None)

    def test_random_state_minimax_alpha_beta_equivalence(self):
        rng=random.Random(56161)
        states=[chess.Board()]
        for sample in range(16):
            b=chess.Board()
            for _ in range(7+sample):
                if b.is_game_over():break
                m=rng.choice(list(b.legal_moves))
                b.push(m)
            states.append(b)
        for i,b in enumerate(states):
            for d in (0,1,2,3):
                with self.subTest(position=i,depth=d):
                    before=b.fen()
                    oracle=ref.negamax(b,d)
                    for order in ("natural","uci","reverse","captures"):
                        ab=ref.alphabeta(b,d,order=order)
                        self.assertEqual(oracle.value,ab.value)
                        if order=="natural":
                            self.assertEqual(oracle.best_move,ab.best_move)
                            self.assertLessEqual(ab.nodes,oracle.nodes)
                    self.assertEqual(before,b.fen())

    def test_invalid_depth_and_board(self):
        with self.assertRaises(ValueError):ref.perft(chess.Board(),-1)
        with self.assertRaises(ValueError):ref.alphabeta(chess.Board(),-2)
        with self.assertRaises(ValueError):ref.negamax(chess.Board(None),1)
        with self.assertRaises(ValueError):ref.alphabeta(chess.Board(),1,order="nonsense")

class AbstractDAG(unittest.TestCase):
    def test_minimax_alpha_beta_and_bounded_tt(self):
        edges={
           "R":["A","B"],
           "A":["C","D"],"B":["C","D"],
           "C":["X","Y"],"D":["Z","W"],
        }
        leaves={"X":3,"Y":-7,"Z":5,"W":-2}
        baseline=dag.oracle(edges,leaves,"R")
        for cache in (False,True):
            result=dag.search(edges,leaves,"R",cache=cache)
            self.assertEqual(result["value"],baseline["value"])
            if cache:self.assertGreater(result["hits"],0)
        self.assertEqual(dag.route_count(edges,leaves,"R"),8)

    def test_random_layered_dags_with_transpositions(self):
        rng=random.Random(886)
        for seed in range(80):
            # Nodes only connect between adjacent ply layers; no parity conflict.
            layer=[[f"{seed}:{p}:{i}" for i in range(4)] for p in range(4)]
            edges={}
            for i in range(3):
                for node in layer[i]:
                    edges[node]=rng.sample(layer[i+1],3)
            leaf={node:rng.randint(-100,100) for node in layer[3]}
            root=layer[0][0]
            exact=dag.oracle(edges,leaf,root)["value"]
            for cache in (False,True):
                self.assertEqual(dag.search(edges,leaf,root,cache=cache)["value"],exact)

    def test_reject_abstract_graph_cycles(self):
        with self.assertRaises(ValueError):
            dag.search({"A":["B"],"B":["A"]},{},"A")
        with self.assertRaises(ValueError):
            dag.oracle({"A":["B"]},{},"A")

class GraphRetrograde(unittest.TestCase):
    def test_win_loss_draw(self):
        edges={"Win":["Lost"],"Lost":[],
               "ForcedLoss":["Won"],"Won":[],
               "Escape":["Won","Cycle"],"Cycle":["Cycle"]}
        term={"Lost":-1,"Won":1}
        scores=retrograde.solve_wdl(edges,term)
        self.assertEqual(scores["Win"],1)
        self.assertEqual(scores["ForcedLoss"],-1)
        self.assertEqual(scores["Escape"],0)
        self.assertEqual(scores["Cycle"],0)

    def test_preserve_route_provenance(self):
        routes=[[("s","a2a4"),("t","b7b5")],[("s","a2a4")]]
        edges=retrograde.documented_route_edges(routes)
        self.assertEqual(len(edges[("s","a2a4")]),2)

class ToyUCT(unittest.TestCase):
    def test_seeded_prefers_proved_winning_terminal_in_simple_tree(self):
        edges={"R":["A","B"]}
        leaves={"A":-1,"B":1}
        first=uct.uct(edges,leaves,"R",rollouts=350,seed=99)
        second=uct.uct(edges,leaves,"R",rollouts=350,seed=99)
        self.assertEqual(first,second)
        self.assertEqual(first.action,"A")
        self.assertGreater(first.visits["A"],first.visits["B"])

    def test_invalid_parameters_and_graphs(self):
        with self.assertRaises(ValueError):
            uct.uct({},{},"R",rollouts=0)
        with self.assertRaises(ValueError):
            retrograde.solve_wdl({},{})

if __name__=="__main__":
    unittest.main()
