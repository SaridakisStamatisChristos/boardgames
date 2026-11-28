# Quixo Ultra v1.0.4 — full generated AST mutation inventory

## Scope and evidence

Baseline v1.0.3, preserving all twelve bundled JavaScript modules and all original tests. The standalone footer is updated to v1.0.4. The previous 128 candidates are retained with their source-pinned closure evidence. The 710 additional candidates are exactly the set difference of the full 838-candidate AST inventory and the earlier fixed manifest, checked by source offsets, operator text and replacement. This is exhaustive for the generator's implemented operator classes and eight targeted modules, not every possible program mutation and not all UI controllers.

| Stage | Additional detections | Cumulative detections (710 new) |
|---|---:|---:|
| Frozen baseline behavior contracts | 528 | 528 |
| Targeted assertion replay | 104 | 632 |
| Internal invariant and bounded failure contracts | 50 | 682 |
| Final concrete tournament witnesses | 10 | 692 |

Initial outcomes: 528 changed a recorded behavior, 111 survived, 43 runtime errors and 28 timeouts. Runtime errors and outer timeouts were not credited as kills. Subsequent isolated assertions supplied evidence for distinguishable cases. A VM startup/termination contract with an explicit, baseline-tested bound is an assertion, distinct from an outer test-runner timeout. No unresolved case is silently dropped. The 18 remaining cases have individual equivalence arguments in `expanded-equivalence.md`. The previous nine remain in `mutation_equivalence.md`. Raw score is 811/838, 96.78%; adjusted score is 811/(838−27), 100%, conditional on the declared equivalences. The scope and exact evidence files are hash-pinned by the expanded gate.

The first lane is a **characterization** test, comparing deterministic results against a frozen unmodified baseline. It detects behavioral changes (including work counters and tie-breaking), not necessarily errors in mathematical correctness. Later assertions use independent reference engines, explicit numerical formulas, legal replay, direct invariant observations, validated fixtures and finite bounds. Test-only white-box instrumentation adds observation hooks without modifying bundled sources. Some contracts intentionally preserve deterministic algorithm policy rather than optimal performance.

The finite popcount test compared both left-shift mutants against the original on all 2^25 masks, 67,108,864 comparisons. It also checked the 44 opening geometries, 352 transformed move codes and solution existence for all 132 bundled puzzles. Its first VM-global-loop version exceeded its wall-clock cap; the final pure-function loop completed successfully. Other equivalences remain analytical, not machine-certified in general.

The concrete opening witness uses seed 27 and 32 opening plies: the terminal-flag mutant returns lengths [25,32] instead of [32,32]. This is now a regression test with full independent legal history replay.

## Runner recovery

Three orphaned Node descendants were observed after outer test-runner timeouts, in deleted campaign-owned temporary directories. They were terminated. A new process-tree-aware `bounded_process.py` is used by the expanded campaign runners. Its POSIX regression verifies that a child heartbeat stops after a timeout; Windows uses a taskkill tree branch but is not executed in this environment. Original executed runner files are retained in the evidence directory, separately from the hardened successor scripts. The first core rerun failed two characterization tests under CPU contention; that failed run is retained. The final rerun limits Node concurrency to two and separates clean-baseline wall-time allowance from mutant timeouts. No mutation outcome was credited for the earlier outer timeouts or this baseline harness failure.

## Reproduction

- `python build.py --check` checks the deterministic offline artifact.
- `python expanded_closure_gate.py` validates the complete recorded inventory, staged identities, exact evidence, and equivalence arguments. This is an evidence gate, not a fresh 838-mutant execution.
- `node expanded_equivalence_check.js` replays the finite arithmetic checks.
- `python verify_release.py --expanded-closure --mutations` runs the core coverage gate, the curated campaign, the new process cleanup test and the expanded evidence gate.
- To generate a fresh campaign, operate in a disposable copy because these commands regenerate evidence files: `python expanded_mutation.py`, `python expanded_replay.py`, `python expanded_stage2.py`, `python expanded_stage3.py`. To reproduce the first targeted replay exactly, copy the stage-one test snapshots from `evidence/expanded-targets-stage1.js.txt`, `expanded-visual-stage1.js.txt`, and `expanded-contract-stage1.js.txt` back to their corresponding JS test filenames before that stage. Later stages use the final source-pinned tests. Preserve the original output instead of replacing its evidence gate with a fresh run's results. No guarantee that the same timing classifications recur under different CPU load.

## Framework application and residual risks

Trillion Developer++ ACO and assurance discipline: immutable predecessor evidence, explicit campaign scope, no unsupported gate promotion. OmO native fallback: dependency-ordered iterative challenge and recovery; no external runtime was available. Full IT Company: QA, reliability and release lenses. AGI Godmode Coding Stam: exhaustive analysis of the available candidate inventory. AGI Glyph: declarative scope and evidence ledger in `expanded-verification.glyph.md`, not a separate execution engine.

Remaining limits: cross-browser certification and native storage persistence were not newly run in this mutation-focused release; browser controllers are outside the eight-module AST scope. Whole-application correctness, arbitrary mutation classes and formal certification of every analytical equivalence are not claimed. Source-pinned results are invalidated by changes to the underlying source or declared domain.

Final controlled release run: 124/124 Node test groups passed; 100% line and function coverage, 98.30% aggregate branch coverage, every measured module above 95%; 22/22 curated mutations detected; both process cleanup tests passed; expanded evidence gate passed. See `evidence/expanded-final-release.txt`. Browser suites were not rerun in this verification-only release.
