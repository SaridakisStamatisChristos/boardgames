# Knight Moves Ultra v3.0.12 — Twelfth repair pass

## Scope
Baseline v3.0.11. Targeted adversarial repair of browser lifecycle and benchmark/release evidence integrity. No change to rules, engine strategy, evaluation weights, model or opening book. The previous release is retained. Trillion Developer++ review and assurance instructions were used as in-session workflows, not independently hosted agents.

## Findings and repairs
1. **Browser import race.** Reproduced on the original release: a delayed file read reset newer next-match choices (geometry, first player, human side, game mode, and draw rule). A second witness showed a two-step in-progress pass disappearing and the stale imported match replacing the board. New staging changes, live selections, cancel/escape, hint and pause invalidate pending imports. Staged controls still take effect only at New match; valid unsuperseded imports still succeed. See `evidence/repair12/baseline-witness.txt` and `repaired-witness.txt`.
2. **Benchmark validation only inspected median-time trials.** Injected a wrong WASM score into the slowest trial of the first position; the original benchmark still reported 16/16 matched. Both benchmark entry points now require every recorded trial to finish at the requested depth, agree on score, and not be stopped. Median timings remain for performance reporting; all trials are retained. Score/depth mismatches return exit 1. Corpus counts are pinned; malformed telemetry and invalid native result shapes, move encodings and inconsistent PV starts are rejected. The baseline mutation witness is in `baseline-benchmark-mutant.json`; new tests exercise both benchmarks with a wrong score and incomplete depth excluded by the median, and five corrupted native record scenarios.
3. **Release gate strength.** Python's combined coverage threshold alone did not guarantee separate statement and branch thresholds. The consolidated script now independently enforces both at 95% without altering the measured production scope. The new browser suite is permanently included in the verifier.

## Fresh verification
- Consolidated `bash verify_release.sh evidence/repair12/full` exited 0 after rebuilding native and HTML outputs. 130/130 Node tests, native ASan/UBSan harnesses and 302 expected-status sanitizer records, eleven browser scripts (including 18 engine/rules combinations), Python training, game-record and gate checks all passed.
- Full-depth legacy benchmark: 12/12 positions, 72 individual checked trials. Ultra benchmark: 16/16 positions, 112 individual checked trials (including 16 native records). Total 184 trials at requested depth five. Benchmarks overlapped other verification; no timing superiority claim is made.
- Existing JavaScript mutation campaign rerun: 27/27 detected, zero survivors, zero infrastructure errors. New direct benchmark fault-injection tests are separate from that campaign. Browser fault injection exercised stale imports, keyboard pass, chooser cancellation, invalid telemetry and stale callbacks. No whole-codebase mutation score was established; Python mutation suite was not rerun.
- SHA-256 comparison of eleven preserved files: engine.js, advanced.js, ultra.js, native/engine.cpp, native/knight.wasm, native/knight-native, model.json, policy-model.json, opening-book.json, solve.js, proof_number.js all identical to the v3.0.11 archive.

## Fresh instrumented coverage
| Scope | Lines/statements | Branches / ranges |
|---|---:|---:|
| JavaScript Node production modules | 100.00% | 96.00% branches |
| Native engine.cpp | 100.00% | 96.30% branches |
| Python measured modules | 99.08% | 95.51% branches |
| Browser inline UI | 100.00% physical nonblank lines | 87.98% observed execution ranges (322/366) |

JavaScript functions 98.71%; native functions 100%, regions 98.56%. Aggregate JS branches remain above 95% despite adding validation branches (previous 96.29%). The browser range metric is CDP-observed ranges, not source-level branch coverage; it is not gated and its denominator can change with new tests and code. Six JS modules remain below 95% in this run: benchmark_ultra.js (73.33%), benchmark.js (77.27%), ultra_cli.js (88.89%), cli.js (92.31%), proof_number.js (93.91%), native_parallel.js (94.44%). Full reports under `evidence/repair12/full`.

## Remaining work in priority order
1. Systematic mutation testing across production modules with explicit handling of equivalent mutants, timeouts and infrastructure errors. Per-module branch thresholds and browser range analysis should be enforced only against meaningful, reproducible scope; add tests rather than exclusions. Browser worker code coverage is not measured by the inline UI range metric.
2. Real file:// and persistence/reload testing in supported browsers, including Windows Edge/Chrome, Firefox, Safari and Android; the current environment administratively blocks local navigation. Actual standalone content tested via injected Chromium document, offline, zero external requests. Include mobile UX, keyboard accessibility and sustained worker/resource stress.
3. Fresh paired and symmetry-distinct strength competition at representative budgets (250 ms through 6.5 s, and 15 s analysis), separate deterministic fixed-work and timed regimes, with enough independent openings, confidence intervals, equal controls and replay validation. Compare Native Exact, Tactical and Selective in particular, then all nine as appropriate. No new strength competition run here.
4. Independent oracle and differential fuzzing over broader reachable positions and histories, reduced-board exhaustive verification, search invariants, continuous compiler/runtime sanitizers and memory/resource fault tests. Existing certificates and historical independent oracle campaigns are not universal proofs; no fresh independent full-position oracle campaign was run in this pass.
5. Improve playing strength only with held-out competitions: threat-aware selective/exact hybrid, evaluation tuning, better neural training and candidate promotion. Full-game solving remains a separate long-term research problem, not a release prerequisite.

## Reproduction
`npm run coverage`, `bash verify_release.sh`, `npm run mutation`, `node benchmark.js`, `node benchmark_ultra.js`. Use `python test_repair12_browser.py` for focused UI fault/race tests. All release claims here are scoped empirical evidence, not universal software correctness, optimality or world-best status.
