# Engine Laboratory 06 — restrained cycle escape

Lab 05 confirmed recurrence reduction on 12 fresh openings but did not replicate a positive net decisive-outcome contrast: -0.08333 against each opponent, with exploratory opening-cluster bootstrap intervals [-0.25, 0.08333]. The result is retained; no production promotion.

## Candidate policies

Freeze Cycle Escape and Shallow Adaptive. Derive a separate engine from Cycle (blob 420c3b25485e1b1715b73aaf2645a4680815c101), preserving all minimax, TT, budget and terminal semantics.

* Cycle control: prioritize fewer successor visits among equal optimal roots.
* Threshold: treat zero and one previous visit equally; penalty max(0, visits - 1).
* Guarded: use Threshold only if the previous completed iteration had a strictly positive minimax score; otherwise no repetition penalty. At depth zero and the first search iteration the guard is inactive.
* Shallow control: no history preference.

The guard is an earlier-horizon heuristic, not a certificate of tactical or full-game safety. Root ordering changes can affect achieved depth within a node budget. It is not a draw adjudicator, does not alter internal evaluation, and never deliberately trades away a completed-depth minimax score. Each completed iteration records the prior score/depth, selected move, visits and penalty. Incomplete iterations cannot publish a replacement move.

## Prespecified experiment

Generate eight verification openings (10 and 22 plies, seeds 0x514c0c01/02) and eight match openings (12 and 24 plies, seeds 0x514c0d01/02). Reject canonical overlap across all prior fixed Lab 01–05 corpora and the new splits; replay every opening independently.

At depths 1–4, verify every completed iteration of all three experimental modes on empty, real opening and synthetic histories using independent full-window root minimax. Verify exact optimal score, selected optimal move and minimum applicable penalty across all optimal roots. Check exact empty-history compatibility with Shallow and cycle-mode compatibility with frozen Cycle; test 64 bounded deterministic repeat pairs (budgets 1, 128, 2000, 6000), explicit sign and visit-count boundaries, and both active and inactive guard branches. Synthetic histories are lists of valid positions, not claimed reachable paths.

Play 128 paired games: eight fresh openings, both colors, two opponents (Advanced, Cycle), and four treatments (Shallow, Cycle, Threshold, Guarded). Fixed depth 6, 6000-node cap, 128-ply cap; counterbalance order. Independently replay every game and verify outcome, historical visits and recurrence. Compare per-game recurrence and signed decisive outcomes (+1/-1/0 for unresolved only as a descriptive contrast) against both controls using opening-cluster resampling. Report all wins, losses, unresolved results, and negative contrasts. Eight opening clusters per opponent are exploratory; equal node budgets are not equal elapsed time. No automatic selection or promotion.

## Reproduce

Node 22.16.0:
```sh
node Quixo-Ultra/lab/guarded-experiment.js dist/quixo-engine-lab-06.json
```

Archive all input positions, fingerprints, iteration records, matches and contrasts. Production game and historical verification remain unchanged.
