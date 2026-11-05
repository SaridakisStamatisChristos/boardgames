# Chess Codex VI — mathematics, computation and audit method

## Computational contract

Reference rules: orthodox chess, including legal en passant and castling rights, standard promotion, checkmate, stalemate and claimable/automatic draws as specified by [M01]. Historical moves and engine search shall not be represented as proven winning when they are only bounded finite-depth calculations.

**Finite-depth scores.** Let E(s,p) be an integer static score from the perspective of player p to move at leaf state s. For nonterminal s, V_d(s) is computed recursively by V_d(s)=max_{m in legal(s)}[-V_{d-1}(T(s,m))], with a terminal score adapted to the current side-to-move. This is the algorithmic value of the **finite search horizon with leaf evaluator E**, not the mathematical value of an entire unrestricted game.

## Rules and history

FIDE Article 9 distinguishes a draw that can be **claimed** after the 50-move or threefold threshold from an **automatic** draw after 75 moves or fivefold occurrences. A repeated geometry can have a different draw-claim status under different move histories. FEN includes halfmove counters but not the full path history; table entries keyed only by piece placement can be unsound for history-sensitive search.

We intentionally compute a safe exact *tree search* with a copy of the complete board history for reference behavior and limit transposition caching to clearly declared pure finite DAG examples. The safe reference search does not use speculative TT in history-sensitive orthodox chess.

## Bounds and complexity

For uniform branching b and full-width depth d, a tree may have O(b^d) nodes. Real board positions exhibit variable branching, terminal states and move-order effects. Alpha-beta pruning preserves exact minimax **for a fixed finite tree under sound bounds**; the number of nodes differs enormously with move order. No asymptotic claim is derived from a few benchmarks.

The abstract minimax suite uses integer leaf values, legal fixed edges and well-founded finite trees. The binary invariant for negamax is that changing the player to move negates the previous player's value in the stated zero-sum model. In a chess engine the evaluation and history inputs must respect that viewpoint.

## Distribution / rights

Source journal articles are linked, not copied. Original diagrams/code/proofs and benchmark outputs are independently authored. Bibliographic records are identified at the *title/abstract/index* level; there are zero claims of exact page-level primary-text audit until such reading happens.

The books and computational code are new original teaching materials; final publisher licence and scholarly editorial sign-off remain open.

## Verification levels

PROPOSED → SPECIFIED → ANALYZED → SURVIVING → EMPIRICALLY_VALIDATED; PROVED requires a complete direct argument; FORMALLY_VERIFIED requires a real formal checker run without admits. Our CI Python tests can support empirical validation, not formal proof. When a textbook presents a fully stated inductive proof it is **human-checkable**, not machine-certified.
