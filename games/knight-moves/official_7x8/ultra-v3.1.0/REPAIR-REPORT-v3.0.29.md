# KnightMoves Ultra v3.0.29 — Certified endgame tablebase laboratory

## Scope and model

Preserved the v3.0.28 engines, game rules, model and all historical research. This release adds a separate research/CLI module, not a change to the default gameplay search. Knight Moves does not lose pieces by capture, so ordinary chess-style material-reduced endgames are not a closed subgame. The generator instead samples bounded multi-root reachable graphs. Both straight and queen passing geometries are supported. A proof is relative to the supplied valid position and history; the custom start need not be reachable from the standard opening.

## Implemented

- `tablebase29.js`: bounded breadth-first graph discovery; backward terminal attractor expansion; sparse ranked proof export; independently recertified lookup; explicit live history validation and conservative safe strategy lifting; bounded exact-history AND/OR proof generation with portable proof DAGs.
- `campaign29.js`, `extend_tablebase29.js`: reproducible experiments, source-game selection and a legal repetition counterexample.
- `audit_tablebase29.py`: independent rules replay using the Python rules implementation, independent rank checks, exact history-aware proof verification, and unpruned bounded minimax.
- `test_tablebase29.js`: malformed certificates, false closure, budget cutoff, source ownership, history transitions, real repetition, CLI and differential tests.

### Exactness contract

Board-only semantics: unlimited play, goal/no-move terminal, infinite play draw. Retrograde W/L induction starts at genuine terminals with rank 0. A nonterminal win requires a losing child of strictly smaller rank; a nonterminal loss requires every legal child to be a winning child of strictly smaller rank. This is a finite strategy proof and cannot be self-supporting through a cycle. Unknown outgoing edges prevent loss proofs; draws are emitted only on a fully closed graph. A closed draw node must have a drawing successor and no losing successor. This proves both players can avoid defeat. Rank is an upper bound on the number of plies under the certified forcing strategy, **not an exact global DTM**, and missing states may offer faster strategies.

Live semantics: goal/no-moves adjudication takes precedence over threefold repetition. The complete supplied canonical history is replay-validated. For W/L rank proofs, the winning strategy ensures strictly decreasing rank at every move, so no position repeats within that proof trajectory. A past position already seen twice can cause a draw on its next visit. The live lookup conservatively refuses W/L reuse when such a position has lower rank in the certified table. Higher/equal ranks and positions outside that proof table cannot be visited along the decreasing-rank strategy. For a board draw, both sides can independently avoid loss; adding repetition draws preserves both guarantees. A terminal live draw overrides a board-only label. If rank lifting is refused or no board proof exists, exact-history proof search can be invoked. History-aware proof memoization is exact within a query: fixed base history plus the sorted multiset of additional path visits and remaining depth. Only the path delta is stored in the key, bounding key length by the depth rather than the historical match length.

The live proof algorithm is sound but incomplete at its finite horizon/node budget: it certifies a win with one losing child, a loss with all children winning, and a draw with every child classified, no losing child and at least one drawing child. It never uses heuristic evaluation as proof. Board table hints affect move ordering only. Unknown is not a claim of game-theoretic draw or loss. No global proof of standard opening WDL is claimed.

## Executed campaigns

Fixed sample: first eight qualifying distinct goal-ending self-play games per geometry from the existing 1,000-game archive; four positions per game (1–4 plies before actual end). Source games independently replayed. Endgame-enriched, not a representative opening distribution or independent neural-training holdout.

| Campaign | Distinct discovered states | Legal outgoing edges scanned | Edges missing from enumerated graph | W | L | D | Unknown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Depth 2, limit 60,000 | 27,664 | 565,528 | 502,455 | 795 | 487 | 0 | 26,382 |
| Depth 3, limit 160,000 | 160,000 | 3,239,286 | 2,933,330 | 3,440 | 3,100 | 0 | 153,460 |

Both graphs were open. The deep graph reached its state budget. Counts describe enumerated board states, not all reachable or legal positions. Win/loss counts include genuine terminal positions: deep table contains 3,039 rank-zero loss positions and 3,501 nonterminal classified positions. These are not two disjoint sets of proofs; do not sum the two campaigns as unique positions. Deep rank distribution: 3,183 win rank 1, 60 loss rank 2, 253 win rank 3, 1 loss rank 4, 4 win rank 5. All 6,540 exported deep entries were independently checked, including 69,780 outgoing edges from nonterminal certified positions. The shallow table had 1,282 certified entries and 16,609 checked edges.

Live bounded proofs, depth 4 / 5,000 nodes per query: 30 wins, 16 losses, 18 unknown; 89,661 visited search nodes, 1,368 exported proof nodes and 1,322 proof edges. All 46 known results independently verified. Safe rank lifting on the deep table returned the same 30 W /16 L /18 unknown across the same 64 queries. The repeated history counterexample below explicitly exercises the rejected-lift path. A second search at depth 5 /20,000 nodes for each of the 18 unresolved queries visited 360,000 nodes and proved no additional outcomes. This negative result is retained; the 18 remain unknown.

### Concrete rule counterexample

Position: queen geometry, black to move, white blocks `[2,11,12,46,53]`, black blocks `[6,9,18,39,54]`, balls `[46,18]`. Fresh history yields a certified black loss in two plies. A legal reversible four-ply block cycle gives the same position a history in which black can move 6→19 to trigger the third occurrence of a previously visited state. With that history, the exact minimax outcome is draw (all other options are independently checked). The board-only loss label is unsafe in that context. The live rank lookup declines reuse and the history proof certifies draw. See `evidence/tablebase29/repetition-counterexample.json`, including both full certificates.

## Verification

- Nine new Node test groups passed, including 192 bounded minimax comparisons over the 64 real query histories at depths 0,1,2. New module coverage: 100% lines, 95.76% branches, 95.12% functions (Node v22.16.0).
- Independent Python verification: 1,282 shallow entries, 6,540 deep entries, 64 history queries (46 certificates, 18 unresolved), 192 unpruned independent minimax checks, 16 original source games, all extended-query records, both repetition-counterexample certificates. The independent Python audit does not independently reproduce the graph exploration counts; it verifies the exported proof claims.
- 35 selected existing engine/solver tests passed (`test_engine.js`, `test_forge.js`, `test_campaign16.js`). Existing Chromium animation test passed, including rapid input, indirect paths, cancellation, AI handoff following animation failure, reduced motion and zero page errors.
- No fresh full historical mutation campaign or full project-wide coverage run. No browser tablebase integration or strength tournament. No full-game solution; no dense index, compressed on-disk lookup or parallel/distributed generation yet. Genuine closed nonterminal draw regions were not encountered in these bounded graphs; proof draw behavior was tested using real threefold history. Global reachability and exact minimal DTM are not asserted.

## Reproduction

Node 22+ and Python 3 (standard library). From project root:

```
npm run tablebase:campaign
npm run test:tablebase
npm run tablebase:audit
npm run build
```

The evidence is bundled. Campaign commands overwrite their own evidence outputs only. The standalone HTML changes the displayed version, not the engines. For normal play the v3.0.28 engine remains unchanged.
