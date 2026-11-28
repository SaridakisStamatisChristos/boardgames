# Knight Moves Ultra v3.0.20 — twentieth repair pass

## Scope

Successor of the exact v3.0.19 archive. Applied Trillion Developer++ adversarial review, edge handling and evidence-gated assurance within the conversation. Preserve game rules, default heuristic weights, native kernel and neural models. v3.0.19 is the rollback baseline. No hosted independent agent runtime was invoked.

## Reproduced defects and repairs

1. Public board ownership: `apply` returned a new outer block array but shared inner block arrays with its parent. A pass allowed mutation of the parent by writing to the child. `replay` stored similarly shared arrays, allowing modification of a later position to change an earlier historical position. Both were reproduced on the initial board with a legal pass. `detachedTransition` makes the public transition and replay snapshots own both block arrays. Low-level `fastApply`, Forge `pack` and `step` retain structural sharing for search performance and must be treated as immutable. All four initial geometry/first-player combinations were tested for pass, knight moves, sibling and multi-ply history isolation.
2. Forge evaluator configuration: modifying the caller's weight array at the depth-one progress callback changed a completed depth-three evaluation from +99 to 0; modifying the caller's model output vector changed a separate neural evaluation from +201 to 0. Both reproduced on the original release. The search snapshots weights and neural arrays and scalar bias at entry, and captures the PVS option. The exported `WEIGHTS`/`SCALES` arrays are detached from internal constants. Mutating these exports no longer changes implicit engine defaults. Custom weights should be passed through explicit search options. This is not a sandbox for arbitrary callback code or hostile monkeypatching of the JS runtime. A supplied default model can still be intentionally replaced/modified by callers before a later search.

Three new regression groups passed. Six isolated reversal mutations on the exact candidate (public apply, replay, weight snapshot, model snapshot, PVS option capture, exported defaults) all caused a failing behavioral regression. No synthetic source-identity assertions count as kills. Logs: `evidence/campaign20/baseline-witnesses.txt`, `ownership-tests.txt`, `new-repair-mutations.json`.

## Independent verification and new contract family

The new Python corpus uses the existing independently implemented Python rule and transition primitives, plus unpruned minimax, with a new seed 20261127020. It contains 120 arbitrary valid full-size board configurations, 1,771 legal transitions, 6,000 ordered same-side passing-edge checks and 16 sampled search positions (48 comparisons across Classic, Forge and Native). All passed, including move values at completed requested depths and all twelve Forge features. This is fresh finite-case testing using the existing independent Python oracle family, not a fully independent proof of implementation correctness.

The complementary contracts exercise coordinate labels, ownership of passes, terminal route truncation, noncanonical histories, size boundaries, independent synthetic neural and policy arithmetic, model-shape and budget rejection, PVS/non-PVS custom-evaluator minimax and MCTS safety fallback. All passed. These tests are separate from the candidate repair reversals and can run on historical sources.

## Source-pinned historical mutation replay

Replay of all 309 unresolved exact v3.0.18 core-engine mutations from the v3.0.19 ledger, using `campaign20_replay.js` and `test_campaign20_contracts.js`. Source SHA-256, original span and replacement are checked. Each module has three successful unmutated calibration runs; timeouts are not counted as detections.

| Module | Replayed | Detected | Survived this lane | Timeout this lane |
|---|---:|---:|---:|---:|
| Classic | 114 | 16 | 97 | 1 |
| Forge | 123 | 29 | 90 | 4 |
| Ultra | 72 | 12 | 59 | 1 |
| Total | 309 | 57 | 246 | 6 |

Prior cumulative detections: 902; now 959 distinct historical mutants detected out of 1,212. One historical syntax-invalid mutant remains separately excluded from the unresolved population; 252 remain unresolved. Prior timeouts in other lanes are retained even if the latest lane completed. Earlier kills were not all rerun. This is not a fresh score for all v3.0.20 source or the entire repository. No unclassified survivor is declared equivalent. Detailed source-pinned results and exact unresolved ledger under `evidence/campaign20/`.

## Fresh release gates

`sh verify_release.sh evidence/campaign20/final-release` exited 0 on the repaired source. All 196 instrumented Node tests passed. 100% measured JavaScript line coverage, 97.99% branch coverage, 99.24% function coverage; all 17 individual JS modules above 95% branch coverage. Native C++ coverage: 100% lines/functions, 96.30% branches, 98.56% regions. All sanitizer harnesses passed, including the 302 CLI records with expected 300 success and two rejected input records. Both depth-five benchmark programs passed the assertions in the instrumented regression suite, including per-trial score, requested depth and selected-move value checks. No separate timing/strength experiment was performed.

All 16 ordinary and 16 instrumented browser scripts passed. Chromium UI line coverage 100%; normalized ranges 544/544; raw historical CDP identity counts 387/420 (92.14%); explicit condition outcomes 390/390. The explicit condition instrumenter excludes optional-chain internals, exception edges and implicit iteration exits. These measurements do not establish exhaustive browser branch coverage. Direct file navigation remains administratively blocked, and the tests use the exact HTML via `page.set_content`.

Python statement coverage 99.1525%, branch coverage 95.625%; training, promotion, resource tests and independent data validation passed. Full verifier status and logs preserved. README changes after verification are documentation only. No production source changed after the consolidated run.

## Scope of unchanged artifacts and remaining limitations

Native executable, WASM, native kernel, UI source, trained models, opening book, proof and tablebase solvers are byte-identical to the original archive. Only `engine.js` and `advanced.js` production modules were changed; the HTML bundle was rebuilt. No new playing-strength tournament, exhaustive mutation campaign across the other modules, full mathematical implementation proof, OS/browser portability matrix, true local-file persistence test, or multi-day resource soak was conducted. The release is verified within its documented local-use scope, not declared unbeatable or universally defect-free. The remaining 252 historical mutations are a test-sensitivity backlog, not 252 established defects in production code.
