# Quixo Engine Laboratory 01 — frozen baseline

The product search engine is unchanged. Existing Advanced already implements D4/color canonicalization, bounded transposition table, PVS, killer/history ordering and iterative deepening. The paired tournament harness already supports disabling each mechanism separately. Do not duplicate them.

## Experimental contract

- Fixed source blobs from consolidated commit `34224f474668bcf723eab2c9258fb63c2d0d6720`; exact source hashes in the JSON report.
- Twelve deterministic random reachable openings (four each at 8, 16, 24 plies), no immediate winner for either side; canonical deduplication and array-rule replay. This is a fixed exploratory corpus, not representative proof of playing strength.
- Seven variants: array, bitboard, Advanced and its four existing ablations.
- At depths 2 and 3, independent unpruned minimax (same reference rules and evaluation, no production search) checks all 168 engine/position/depth results for exact score and root optimality. Ties may select different legal moves.
- At budgets 128, 600, 2000, repeat all 252 searches and compare deterministic results except wall clock; record achieved depth and work counters. Node counters need not represent equal real work.
- Five Advanced-vs-opponent experiments with four shared opening pairs each, 40 total games, cap 48 plies, depth 4, node cap 600. Every game is replayed with independent array rules and its report counts checked. Unresolved move-limit results are not proven draws.
- Elapsed timings on shared CI runners are exploratory, not a statistically controlled speed comparison. Four pairs per opponent cannot support a firm strength ranking. Keep negative outcomes; do not promote experimental changes on these data alone.

## Reproduce

```sh
node Quixo-Ultra/lab/baseline.js dist/quixo-engine-lab-01.json
```

Node 22.16.0. The independent CI workflow archives full positions, seed and configuration, scores, root moves, depth, nodes, timing, complete game move traces and environment. CI must actually execute before reporting results.

## Candidate frontier after baseline

First investigate whether canonicalization overhead outweighs transposition savings in specific depth/position regimes. Then consider a compact typed-array transposition table or incremental canonicalization in a separate experimental engine. A selective extension or new evaluator would be a different search contract, requiring equal-time and held-out paired comparisons, plus tactical regressions. Preserve the verified production engine and its existing source-bound CI gates.
