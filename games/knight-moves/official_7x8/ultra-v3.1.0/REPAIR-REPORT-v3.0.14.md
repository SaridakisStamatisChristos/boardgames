# Knight Moves Ultra v3.0.14 — Repair and assurance report

## Scope and disposition

Baseline: v3.0.13 archive. Applied Trillion Developer++ ACO, adversarial-review and assurance workflows as in-session engineering methods. No external agents or universal correctness claims. Preserve rules, native/WASM search, models, default opponent and standalone browser game. Candidate advances the repair campaign but does not close every backlog item.

## Reproduced defects and repairs

1. Both CLI entrypoints accepted a hybrid raw position with match markers but missing moves as a raw state, silently bypassing saved-match validation. Recognition now checks the match-envelope markers (moves, first, settings, version); raw states must not contain those envelope markers. Regression exercises both CLIs.
2. Empty benchmark trial sets passed vacuously; noninteger expected or child values were insufficiently validated. Benchmark checker now rejects invalid trial sets, depth and noninteger scores, and existing full-depth assertions remain intact.
3. Both parallel coordinator modules accepted fractional worker scores despite exact integer evaluation semantics. Require safe integer scores; fault-injection tests verify worker cleanup, malformed/missing/duplicate responses and valid responses. The engine is unchanged.
4. Verification harness now includes extended coverage suite, an explicit bounded browser subprocess deadline, an additional browser fault suite and preservation of CDP coverage captures. A browser stall is failure, not success. The previous stall was not reproduced in the isolated or subsequent full run.

## Executed evidence

- `evidence/campaign14/full.exit`: 0. Full consolidated verifier completed on the repaired production files with 144/144 Node tests and all eleven existing browser scripts. JavaScript lines 100%, functions 98.72%, branches 96.99%. Native lines 100%, branches 96.30%, regions 98.56%; sanitizer records 302. Python statements 99.08%, branches 95.51%. All 18 opponent/geometry combinations covered by the browser matrix. Full-depth legacy and Ultra benchmarks checked inside Node suite.
- `browser-extra2.exit`: 0. Additional Chromium suite tested immediate terminal scoring, real repetition, undo, review, pondering/hints, malformed metadata, stale callbacks, throwing worker cleanup and failed apply. An initial harness assumption was corrected (repetition intentionally disables pondering). Aggregating the actual CDP captures in `browser/` gives 365/394 observed ranges (92.64%) and 43/43 physical nonblank UI lines. This is not a branch metric. Direct file and real-origin browser navigation remain blocked in the environment.
- `final-node.log`: later concurrent instrumented run: 148/149 tests passed, one failed on a 90-second subprocess timeout during the legacy benchmark. No score discrepancy observed. Coverage on that run: 100% lines, 96.73% branches, 98.72% functions. Native parallel module 97.70%; other remaining coverage gaps: cli.js 92.86%, ultra_cli.js 85.00%, proof_number.js 94.92%. Do not claim a clean final consolidated run. `isolated-final.exit`: 0; isolated rerun of the failed full-depth benchmark plus final CLI and certificate tests passed 3/3. Final test additions and browser-harness wiring were tested separately; the complete revised script was not rerun end-to-end after those additions.
- `last-targeted.log`: 3/3 additional tests, including independently evaluated depth-four transposition-table counterexample, seed overflow/sign-test cases and native deadline fallback. `proof-extra.log`: 1/1 after correcting the certificate fixture field name. Initial failed setup and timeout logs retained.

## Exact matched mutation campaign

The original v3.0.13 automatic sample included 68 surviving mutants out of 136 tested. The 68 exact mutants were mapped to the repaired files with source hashes and original offsets. First run: 44 killed, 21 survived, 3 baseline harness failures. The missing fixture directory was restored in the isolated-copy runner, and all 24 remaining cases were rerun: 6 killed, 18 survived; zero timeout/infrastructure/baseline failures in the second run. Overall: 50/68 previous survivors now detected, 18 still survive. The original 68 previously killed mutants were not rerun in this campaign. No claim of whole-codebase mutation score, equivalence of surviving mutants or 100% test sensitivity.

Counterexample: disabling the Classic TT lower-bound check changes a finite-depth score from +22 to +26 for straight geometry, blocks [[1,4,18,33,45],[10,38,52,53,54]], balls [1,54], turn 0, depth 4. A separate brute-force oracle establishes +22 and checks the value of the selected move. New regression detects that mutant. Existing engine source was correct on this witness; no search code modification was required. The search discovery record includes a second witness involving black goal recognition.

Raw logs and exact source spans: `evidence/campaign14/matched`, `retry`, `matched-plan.json`, `retry-plan.json`, `search-mutant-witnesses.json`. Use `campaign_survivors.js` for replay. Survivors include mate-distance cache arithmetic, ordering heuristics, history validation/cleanup, proof copying, statistical/model evidence, and benchmark terminal branch; not all are necessarily behavior-changing within valid inputs. They require further classification and testing.

## Remaining gates

- 18 of the 68 previously surviving mutants remain. The full 3,357-opportunity JS population, and automated native, Python and browser mutation populations, have not been exhausted.
- Per-module coverage target remains unmet for CLI, ultra CLI and proof number. Aggregate programming-language metrics pass; browser ranges still 92.64%.
- Windows/macOS, Firefox/WebKit, real file persistence, OS-level resource exhaustion, and long-duration soak testing remain unverified. Earlier campaigns (fuzzing, property tests, reduced-board verification, SMT obligations and competition) are retained historical evidence; not repeated here.
- Full implementation formal proof, full game solution, external equivalent-engine comparison and broad competitive superiority remain open. No new tournament or performance claim in this repair.

## Integrity

The archive's original production changes are limited to benchmark_check.js, cli.js, ultra_cli.js, parallel.js, native_parallel.js, package.json and verify_release.sh, plus new test/harness/evidence and README/report. Native kernel and executable, WASM, UI, core search, models, book and standalone HTML are unchanged. Baseline retained for rollback. The standalone HTML SHA-256 is `9d119acb9ba348eec10fb72c0ae744845c3a20a305142ce8a470699e015602b8`.
