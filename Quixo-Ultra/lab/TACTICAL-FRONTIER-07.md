# Engine Laboratory 07 — tactical frontier

## Evidence and decision
Lab 06 ([run 46242777181](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46242777181), merged at fe43615802693624a3731f03bbd7115ac58e11f5) passed 420 completed-iteration oracle checks, 180 policy checks and 64 deterministic repeats. The matched 128 games produced shallow 2W/5L/25 unresolved, cycle 9W/7L/16 unresolved, threshold 7W/7L/18 unresolved and guarded 4W/5L/23 unresolved. The eight opening clusters per opponent are exploratory. Neither restrained policy established superiority. Freeze the existing candidates and shift the research effort to the tactical horizon.

## New search contract
Separate experimental engine derived from frozen adaptive.js (blob 1f75a1679096a360cf1f4a0fdf1d8fb29d828cc8). Three modes: static (exact control), win (prove immediate win at the leaf), threat (also prove a forced loss within two plies when the opponent has an immediate threat). No production change.

At nonterminal depth-zero nodes, a legal move winning for the side to move is a one-ply certificate. For the threat mode, if the side to move has no immediate win and the opponent has a hypothetical immediate win, enumerate every legal defense. A forced loss is certified only if each defense either loses immediately or permits an immediate opposing win. A longer loss is preferred by the defender. Any surviving defense causes static fallback; static fallback never certifies safety. The hypothetical threat check is a selective gate, not a complete detector of two-ply forced losses. An immediate winning move requires at least four existing marks of the mover, since a move can add at most one mark. The kernel uses this necessary condition to skip impossible scans. Mate scores preserve the existing distance convention and TT normalization. Fixed modes are isolated within each search.

Every inspected tactical successor is charged one work unit to the same budget as regular search nodes; the budget stop discards an incomplete iterative-deepening pass. Record probe counts and proof outcomes. Work units are not equivalent CPU costs: baseline ordinary child generation remains uncharged, so do not equate node counts or claim equal-time comparisons.

## Prespecified gates
- Six fresh reachable positions (10 and 22 plies, seeds 0x514c0f01/02), disjoint under D4/color equivalence from all prior fixed Lab 01–06 corpora.
- Independent array rules, full legal-move scans and full-window root oracle for each distinct frontier contract. Check leaf behavior at ply offsets 0 and 5, including the full Academy catalog and the nonterminal positions following each published solution. Cross-check every mate claim with exhaustive one-/two-ply root scores. Require win, loss and static dispositions in the fixed corpus.
- 54 requested-depth oracle comparisons (depths 1–3, three modes, six openings), static control comparison with frozen shallow search, plus 48 deterministic bounded-repeat pairs (budgets 1, 128, 2000, 6000). Check all completed depths, input immutability, budget and probe accounting, terminal handling and invalid mode rejection.
- 792 tactical searches on the known 132-puzzle catalog at 10,000 and 45,000 work units, comparing shallow, win and threat modes. Record exact published-solution agreement, actual immediate-win legality, achieved depth, work units, probe/proof counts and elapsed time. No claim of held-out strength or automatic promotion.

Run with Node 22.16.0:
```sh
node Quixo-Ultra/lab/frontier-experiment.js dist/quixo-engine-lab-07.json
```
Archive all source fingerprints, positions, individual checks, and catalog results. This is a changed horizon contract and not a proof of equivalence to static-depth minimax. Negative budget or tactical results are retained. The verified production game and existing CI thresholds are untouched.
