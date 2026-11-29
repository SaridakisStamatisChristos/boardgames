# Engine Laboratory 02 — depth-regime adaptive search

## Hypothesis

The shallow baseline observed overhead from enabling all search optimizations simultaneously. Rather than modify the verified game, this experiment uses a separate exact-depth alpha-beta engine derived from Advanced (blob a1ad3bac3b6cd78b918466ffdc019430c4b6b96b).

Each policy activates mechanisms according to remaining search depth d (9 means disabled at supported depths 1..8):

| Policy | TT | D4 symmetry | PVS | Killer/history ordering |
| --- | ---: | ---: | ---: | ---: |
| all | 1 | 1 | 1 | 1 |
| shallow | 1 | 2 | 2 | 2 |
| selective | 2 | 3 | 3 | 2 |
| conservative | 2 | 4 | 4 | 3 |
| none | 9 | 9 | 9 | 9 |

No reductions, selective pruning, heuristic changes or incomplete-depth score promotion are introduced. A node either uses the exact existing TT/PVS semantics or plain alpha-beta. Canonical and noncanonical TT keys are partitioned by a 2^50 offset: B.key combines two 25-bit masks and is below 2^50, so the two namespaces cannot alias, and their union fits exactly in JavaScript's safe integer domain. TT values are reused only at the identical remaining depth; preferred moves from a different depth still respect the key's coordinate system. Skipping the table entirely avoids canonicalization at nodes below the table threshold. Root ordering begins with the same static heuristic as before. Move legality and mate-distance conventions are inherited from the frozen baseline.

## Prespecified protocol

- Eight calibration and eight holdout positions, generated from distinct fixed seeds and checked against each other and the previous 12-position baseline under D4/color equivalence. Both splits contain 8- and 20-ply reachable positions, with replay using the reference array rules.
- Independent unpruned array minimax checks exact score and root optimality at depths 2, 3 and 4: 168 calibration checks, 120 holdout checks. The independent search shares established rules and evaluation; not a new verification of those rules.
- Compare all seven variants on calibration, with five counterbalanced timed repetitions per position after warm-up. Select one of the three mixed policies on median calibration-time ratio to Advanced, never on holdout. Compare selected policy against Advanced, Bitboard and all/none controls on untouched holdout. Shared CI timings are descriptive, not a promotion criterion or controlled benchmark.
- Repeat deterministic node-budget searches for five holdout variants at budgets 128, 2000, 10000 (120 pairs of runs). No illegal moves, invalid node counts or input mutation permitted.
- Edge checks: terminal state, invalid budget/depth/policy, tiny/zero table, D4 and color transforms. All-on/all-off are experimental controls, not aliases for the original engine.
- Archive complete input positions, exact oracle scores and optimal moves, deterministic and timing rows, source fingerprints, runtime and selection outcome. Report losses as well as wins.

Run with Node 22.16.0:

```sh
node Quixo-Ultra/lab/adaptive-experiment.js dist/quixo-engine-lab-02.json
```

This experiment does not establish playing-strength superiority, global correctness or performance on arbitrary workloads. No change to production code, existing tests, mutation baseline or release package. Future work: independent larger held-out equal-time strength trials and deeper searches; only then consider a production promotion.
