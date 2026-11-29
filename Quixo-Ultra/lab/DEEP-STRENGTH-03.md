# Engine Laboratory 03 — deeper search and playing-strength trial

## Verified predecessor and motivation

Lab 02 (PR #39, merged at `24bc63eda1d3bfdbe8dd0d79bffda5a5aa1e2617`) passed all active checks in [CI run 46194940716](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46194940716). Shallow adaptive was selected on calibration and then achieved a holdout median time ratio of 0.9134448661 to Advanced at depth 4, with 24,947 versus 28,287 searched nodes. At a 10,000-node cap its mean completed depth was 4.0 versus Advanced's 4.125. The smaller depth-4 runtime does not establish a stronger engine.

Freeze the shallow policy; no further tuning on these outcomes. Keep Advanced and Bitboard as controls and leave the production implementation and all historical verification gates unchanged.

## Prespecified experiment

1. **Deep exact search.** Eight fresh reachable positions, four each at 12 and 24 plies, selected using seeds 0x514c0501 and 0x514c0502. Reject canonical overlap with either prior experiment or the new match set. An independent array alpha-beta oracle (full window separately for every root, no TT, PVS, deduplication, symmetry or iterative deepening) is cross-checked against the earlier unpruned minimax at depth 3 on every position, then calculates exact root scores at depths 4 and 5. All 48 engine/position/depth combinations are checked. If a requested depth does not complete at the one-million-node cap, record it as incomplete and verify the completed shallower result; never count it as a requested-depth success. Five counterbalanced timing repetitions at depth 5 retain all cases and flag unequal achieved depths.
2. **Deeper node budgets.** Repeat 72 configurations (8 positions × 3 engines × 3 budgets), at requested depth 6 and caps of 10,000, 45,000 and 150,000 nodes. All non-time outputs must match between repeats.
3. **Known tactics.** Evaluate the entire 132-puzzle Academy catalog at 10,000 and 45,000 nodes for each engine (792 searches expected). Report exact published solution agreement by horizon; all one-ply cases must produce an actual immediate win. This is a regression/diagnostic workload, not held-out strength evidence.
4. **Paired playing strength.** Eight new shared openings (12 and 20 plies, seeds 0x514c0601 and 0x514c0602), both colors for each matchup and budget mode. Shallow faces Advanced and Bitboard at a 6,000-node cap and a separate 20-ms soft target. Thus 64 games, maximum 96 plies each. Replay every move with the independent array rules and validate the final board, winner, turn and outcome. Record repeated positions and unresolved results; no invented draw rule or winner at the move limit.

The soft-time controller runs identical restart-ladder logic for all engines, charges **all** attempts against a cumulative 45,000-node ceiling, measures total wall time, and retains the deepest completed result. Synchronous searches cannot be interrupted. Overruns are reported and not silently discounted; this is not a strict equal-time contest.

## Reproduce

Node 22.16.0:
```sh
node Quixo-Ultra/lab/deep-strength.js dist/quixo-engine-lab-03.json
```

The report contains reference source fingerprints, exact root-optimal moves, every timing row, budget result, puzzle result and complete match trace. Shared CI timings remain exploratory. Eight paired openings per comparison cannot justify general playing-strength superiority; the known tactical catalog is not independent test data. No production promotion follows automatically from this experiment.
