# Engine Laboratory 04 — exact-score cycle escape

## Motivation and predecessor

[Lab 03 CI 46229683759](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46229683759) passed all active gates. All 48 depth-4/5 comparisons and 792 tactical searches completed. Shallow adaptive reduced median depth-5 elapsed time from 272.61 to 246.69 ms and nodes from 191,384 to 175,771 on eight positions; both Advanced and shallow solved 130/132 Academy puzzles at 10,000 nodes, 132/132 at 45,000. All 64 paired games nevertheless reached the 96-ply cap unresolved. That observation does not establish that all were cycles or draws.

Hypothesis: deterministic tie-breaking may favor repeatedly revisiting a position when another successor has the same exact finite-depth minimax value. Introduce a separate experimental engine, derived from frozen adaptive.js, with root-only history-aware tie-breaking. No change to production rules or engines.

## Semantics

Use exact board identity plus side-to-move, not D4 or color equivalence, for historical recurrence. Two disjoint 25-bit masks are packed into a key below 2^50; doubling it and adding the turn bit remains exact below 2^51. Count prior occurrences of each possible successor. Preserve static-score ordering for the depth-zero fallback and immediate winning roots, using visits only for ties. For each completed iterative-deepening pass, order root successors by nondecreasing visits, then preserve existing ordering within equal visit counts. Keep strict score improvement as the only reason to replace the incumbent.

For the existing exact root search, the first optimal successor in that ordering has minimal prior visits among optimal successors: a strictly higher score must still replace an incumbent; a tied score cannot replace it. A fail-low result cannot hide a strictly superior successor under valid alpha-beta semantics. History changes root exploration order and can change achieved depth under a finite node cap. It does not enter internal evaluation or TT keys/values. Incomplete passes are discarded exactly as before. This argument assumes the existing search bounds are sound; test it against independent root scores rather than assert full-game optimality.

## Verification and experiment

- Two fresh disjoint sets of eight reachable positions, with seeds 0x514c0701/02 and 0x514c0801/02. Check D4/color disjointness against previous fixed corpora and replay openings.
- At depths 2, 3 and 4, compare empty-history output against frozen Shallow Adaptive, including move, exact score, depth, nodes and search stats. Then construct deliberately adverse synthetic visit counts, check exact root optimality and the minimum visit count among all optimal successors against the independent array oracle. The synthetic lists are valid individual positions, not claimed reachable historical paths.
- At node caps 1, 128, 2000, 6000, repeat deterministic searches and verify any completed-depth result, keeping depth-zero fallbacks separate. Check exact state-key identity and malformed history rejection.
- 64 deterministic games: two opponents (Advanced, Shallow), two treatments (Shallow control, Cycle challenger), eight fresh openings, both colors, 6000-node cap per move, requested depth 6, 128-ply cap. Both treatments receive the same opening, and color/treatment order is counterbalanced. Candidate history includes the full replayed opening and every actual position. Replay all games using reference rules and verify reported visits and outcomes.
- Record repeated positions, repeated transitions, unique positions, maximal visit count, and any literal periodic suffix repeated at least three times. Report paired recurrence differences and actual decisive outcomes. No draw adjudication or artificial winner. Keep negative outcomes.

Node counts omit history preprocessing, so this is not an equal-time strength comparison. A lower recurrence fraction or a few wins on eight openings cannot establish general superiority. Equal minimax value at a finite depth is not a full-game outcome guarantee. The experiment is exploratory and does not authorize promotion.

## Reproduce

Node 22.16.0:
```sh
node Quixo-Ultra/lab/cycle-experiment.js dist/quixo-engine-lab-04.json
```

Archive all exact checks, inputs, source fingerprints, match traces, recurrence summaries and paired outcomes. Preserve the verified production engine and all historical mutation gates.
