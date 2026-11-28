# Knight Moves Ultra v3.0.3 — third adversarial repair

**Baseline:** exact v3.0.2 archive, extracted into a new workspace. No rule change, opponent removal, new game feature, learned model promotion or native C++ algorithm change. Both neural model JSON files, quantized native model header and native kernel source were verified byte-for-byte unchanged relative to the baseline.

## Repairs

| Area | Finding / risk | Repair |
|---|---|---|
| Classic search | A one-node budget was ignored (123 nodes at depth 2 on the opening). | Hard node-budget enforcement, legal fallback, explicit invalid-budget rejection. |
| Forge search | The final allowed node was discarded before evaluation; a depth-one opening with exactly 18 available nodes could be incorrectly marked incomplete. | Evaluate the final allowed node; stop before entering an additional node. |
| Rules/import | A supplied string or other malformed pass path was silently replaced by an inferred path. | Reconstruct only when path is omitted; reject malformed explicit routes. |
| Research configuration | Invalid native mode 99 was accepted when the game never left the random opening. Explicit Classic reference profiles also selected Forge. | Validate selected engine parameters before play; route Classic correctly; require full depth for interrupted selective search even with a speculative mate score. |
| Parallel search | Legacy parallel accepted oversized deadlines and did not canonicalize the root before generating moves. | Same maximum deadline as native parallel and validated root. |
| CLI | An unknown Ultra command printed help and returned success. | Explicit help remains successful; unknown commands return nonzero. |
| MCTS | Deadline interruption was not explicitly reported in the normal result. | Expose `stopped` when fewer requested simulations completed. Never fabricate visit counts. |
| Browser worker lifecycle | A worker that never replied could stall the game; failure of a cached idle worker was ignored. | Request-scoped watchdog, cached-worker eviction and retry; handle message decoding failures. |
| Browser AI protocol | Individually legal PV and selected move could disagree. | Reject variation not starting with the chosen move identity. Ignore stale watchdog after cancellation. |
| Training data | Winner, result, legal trajectory and policy endpoints were not independently replayed before training. | Independent Python rules validator checks starting board, every transition, policy move, terminal priority, repetition and final result. |
| Holdout and output integrity | Identical trajectories could appear in separate partitions; input or report could be overwritten by conflicting output paths. | Deduplicate exact trajectories before split, reject identical external-holdout trajectories, require distinct paths. |
| League setup | Malformed base data or seeds overlapping existing replay could be discovered after output directory creation. | Validate base and campaign seed ranges before filesystem mutation. |
| Benchmark integrity | Equal scores at an incomplete depth could count as matched; full benchmarks under V8 instrumentation exceeded CLI subprocess deadline. | Require actual requested depth and native record count/return codes; explicit depth-three smoke test for instrumented CLI; keep full depth-five runs separate. |

## Verification

- 82/82 Node automated tests passed under V8 coverage, including 7 added top-level targeted tests. One initial instrumented run failed because the full legacy benchmark exceeded its 45-second subprocess timeout; the final run used the explicit smoke mode and passed. The uninstrumented full depth-five comparisons were run separately and matched 16/16 Ultra and 12/12 legacy positions, including requested depths. Raw timing observations are not a controlled performance-superiority claim.
- Native C++ adversarial harness and ASan/UBSan checks passed, including 302 batch records and the existing 320-position/five-mode harness. Native source and shipped neural models were unchanged. Fresh LLVM results: 100% line and function coverage, 98.70% region coverage, 97.02% branch coverage.
- All six browser suites passed, including all 18 opponent/geometry combinations, prior storage/worker tests and new silent worker timeout, retry, cached-worker failure, message decoding failure, inconsistent PV and stale timeout callback. Zero HTTP(S) requests in the full opponent integration test. CDP measured 42/42 physical UI lines and 288/325 observed ranges (88.62%).
- The independent Python record tests validated every game in `combined-games.json` (524), `ultra-games.json` (128), `games.json` (384), `mcts-games.json` (12) and `policy-holdout.json` (32); these archives overlap, so the counts are not added as unique games. Four new direct test groups and process-level positive/negative training/league tests exercise corrupted trajectories, illegal moves/visits, false winners, duplicate targets, duplicate trajectories, holdout overlap, output path collision, invalid base and overlapping seeds. Existing trained champion files were not replaced.

## Instrumented coverage

| Scope | Lines / statements | Branches / ranges | Functions / regions |
|---|---:|---:|---:|
| 15 Node production modules | 99.64% | 91.45% | 97.67% functions |
| Native C++ shared source | 100% | 97.02% | 100% functions; 98.70% regions |
| Four Python production modules | 99.10% (219/221) | 97.27% (107/110) | 98.49% combined |
| Inline UI (eight Chromium CDP captures) | 100% (42/42) | 88.62% (observed CDP ranges) | Not a conventional branch metric |

Line/statement target of 95% passes for every measured component. JS branch and UI observed-range targets of 95% are not met; JS branch coverage is slightly lower than the previous aggregate because the stricter benchmark and additional validation branches were added. No claim of complete non-happy-path coverage is made. Compact physical lines are not equivalent to statements. WASM executed in Node and the browser, but its source coverage is measured in native C++, not independently in WASM. Test files and generated HTML/model data are excluded from production coverage. New Python record module itself measured 99.15% statements and 98.61% branches.

## Residual limitations and decisions

Direct `file://` navigation still fails with the container administrator restriction; exact built HTML was exercised offline in Chromium instead. Physical-file reload and cross-browser persistence remain unverified. The silent-worker watchdog uses a five-second grace after the configured search time; under severe CPU pressure it can deliberately pause and allow retry. The full verification script initially timed out in coverage; after the benchmark-smoke repair all constituent verification steps passed independently, but the consolidated command was not rerun end to end. Historical strength tournaments were not repeated. The game remains mathematically unsolved, and the shipped neural models were not retrained. The record validator assumes standard initial positions and threefold repetition for self-play data, as used by the shipped research harness; it does not claim statistical independence of mirrored or otherwise related games. Exact duplicate trajectories are deduplicated (first record retained), not merged. Actual OS-level resource exhaustion is not exhaustively tested.

## Reproduction

```sh
npm test
npm run coverage
sh verify_release.sh
node benchmark_ultra.js
node benchmark.js
```

Full benchmark defaults remain depth five. `--smoke` is explicitly labeled depth three. Raw reports are in `evidence/repair3-verification/`. The prior failed coverage attempt is retained as `node-coverage-initial-timeout.txt`, and the final passing coverage is `node-coverage.txt`. Node 22+, Python/NumPy/coverage/Playwright, Chromium, C++23/LLVM with wasm32 support are development verification dependencies only. The standalone HTML game requires none of them.
