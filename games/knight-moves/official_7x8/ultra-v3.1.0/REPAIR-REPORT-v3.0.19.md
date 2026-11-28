# Knight Moves Ultra v3.0.19 — repair and expanded assurance

## Scope and reproducibility

This is a successor to the exact supplied v3.0.18 archive. The objective was to close demonstrated engineering defects and strengthen the weak mutation oracle, without silently changing game rules, heuristics, neural models or experimental profiles. Trillion Developer++ adversarial review, edge handling and evidence-gated assurance were applied in-session. No independent externally hosted agents or additional model compute were claimed. The previous archive is the rollback baseline.

## Production repairs

1. **Progress telemetry aliasing.** In v3.0.18, a callback that writes `r.move.to=99` and clears `r.pv` can crash Classic and Forge (`KN[a] is not iterable`, preserved in `evidence/campaign19/baseline-callback.txt`). Native and MCTS previously returned their result object directly to the callback, exposing returned moves and visit objects to mutation. `engine.js` now supplies a detached progress snapshot, cloning moves and their path arrays and the PV; Forge and Native reuse the snapshot helper. MCTS also detaches visit records and their nested moves/paths. The callback remains synchronous and an exception still propagates. This does not sandbox arbitrary callback code or protect against modifications of the caller's own options through closures. Four new regression groups passed; the four isolated mutants reversing the snapshot fixes all failed the tests. The UI bundle was rebuilt from the corrected sources.
2. **Native publication interruption and concurrent builds.** Three independent tests failed against the exact old script: a caught termination signal after the first rename left a mixed binary pair; a second rename that succeeded then returned failure left a new WASM beside an old executable; a second writer was allowed to publish while the first build was in progress. `native/build.sh` now acquires an exclusive directory lock for cooperating writers, stages both compiler outputs, preserves both previous outputs before publication, and rolls back either renamed output on a handled error or signal. It retains the lock and remaining recovery material if rollback fails. The five new publication test groups (including termination after both renames and failed rollback preservation) passed, as did the four prior build fault groups. Both rebuilt native outputs matched their prior SHA-256 values exactly. This is not a two-file atomic transaction for readers, abrupt process death, power loss or non-cooperating writers. A hard kill or failed rollback may require manual recovery; instructions are in README. The lock is intentionally fail-closed rather than automatically removed.

## Fresh independent test corpus

`campaign19_oracle.py` independently generates 80 valid full-size board configurations with a frozen seed, with expected state keys, endpoint sets, evaluation, all twelve Forge features, passing edges, transitions and selected minimax values. It uses Python game-record rule primitives and a separate unpruned memoized minimax implementation. `test_campaign19.js` compares all three exact engines with those expectations, checks 1,216 transitions (reference and Forge packed state), 4,000 ordered same-side passing-edge checks, 33 searches across 11 positions, and checks selected-move value at the requested depth. All passed. This is a finite arbitrary-valid-position sample, not a proof of all reachable states.

`campaign19_validation_oracle.py` separately produced 693 board-input cases and 2,337 move-input cases (16 accepted board cases; 834 accepted move cases), including malformed values, dimensions, duplicates, occupancy, ownership, terminal states and invalid pass paths. The original Classic acceptance semantics matched every independent expectation on the repaired source. `npm run test:deep` additionally exercises real repetition cycles in both history conventions, child draws, depth-four cache-bound and mate-distance witnesses previously independently checked, cache capacity, hard node limits, progress callback propagation, native cache invalidation, MCTS terminal/tactical/history behavior and policy model shapes. This separate suite passed.

## Source-pinned mutation campaign

The previous campaign's entire generated core JS population had 1,212 syntactic mutations: 541 killed, 465 survived, 205 timed out and one syntax-invalid. This campaign replays exact v3.0.18 source spans, with SHA-256 checks and original source text preserved under `evidence/campaign19/baseline-core/`. The prior 541 kills were not all rerun. These are cumulative historical mutation results, not a newly generated whole-codebase v3.0.19 mutation score.

- First matched replay of all 670 survivors/timeouts: 151 killed, 508 survived, 11 timed out. Three unmutated baseline calibration runs per module, with a deadline at least 500 ms and five times the measured maximum. The harness combines the prior oracle sample and the new independent corpus, transition checks, policy arithmetic and node controls.
- Deep matched replay of all 519 unresolved cases from that first replay: 195 killed, 317 survived, 7 timed out. The stronger contracts exercise actual legal cycles, root and child adjudication, cache bounds and mate normalization, real terminal cases, model validation and native cache semantics. Module-specific baseline calibration again preceded replay. The broad and deep lanes are complementary; a timeout in either remains inconclusive unless a test detects that exact mutant.
- Browser-global VM loading: 9 matched historical wrapper mutations, 6 killed, 3 survived. This complements CommonJS loading, not actual DOM/browser integration coverage.
- Independent malformed-input oracle: 48 matched historical mutations, 9 killed, 39 survived.
- Fresh production repair reversal: 4/4 callback mutants detected against the actual v3.0.19 candidate.

The first four historical lanes overlap. `campaign19_evidence_summary.py` merges by (file, source hash, span, replacement), never adds overlapping detections, and never counts a timeout as a kill. The final union is:

| Module | Original population | Cumulative detected | Survived | Inconclusive timeout | Syntax-invalid |
|---|---:|---:|---:|---:|---:|
| Classic | 516 | 402 | 110 | 4 | 0 |
| Forge | 370 | 246 | 118 | 5 | 1 |
| Ultra | 326 | 254 | 71 | 1 | 0 |
| Total | 1212 | 902 | 299 | 10 | 1 |

361 additional exact mutants have evidence of detection. 299 survivors still need classification and stronger tests; they are not automatically equivalent. Some may affect only performance or redundant guards. Ten timeouts remain inconclusive. The full historical generated population outside the three core JS modules, plus exhaustive C++/Python/browser mutations, remains open. See `mutation-summary.json` and `unresolved-mutations.json` for the exact ledger and individual lane logs. A high line/branch coverage metric does not establish mutation completeness.

## Fresh consolidated verification and benchmarks

`sh verify_release.sh evidence/campaign19/final-release` exited 0 on the repaired production files. Its extended Node suite passed 191/191 tests. All 17 measured individual JavaScript branch gates passed, aggregate line coverage 100%, branch coverage 97.94%, function coverage 99.23%. Native coverage 100% lines/functions, 96.30% branches, 98.56% regions. Sanitizer test executables and 302 CLI records passed their expected outcome checks. All 16 ordinary browser scripts and all 16 disposable instrumented browser scripts passed. Browser UI lines 100%; normalized ranges 544/544; explicit condition outcomes 390/390; historical raw CDP ranges 387/420 (92.14%). These are distinct metrics, not exhaustive browser branch coverage. Python statement coverage 99.15%, branch coverage 95.625%; training, promotion, data and resource tests passed. The two final native-publication test additions and supplementary deep/validation contracts were rerun separately after their respective stages of the consolidated verifier; no production code changed after that verification. README and optional package-script additions are documentation/reproduction changes only.

Fresh full-depth `node benchmark.js` and `node benchmark_ultra.js` both exited 0: 12/12 and 16/16 positions, all 184 trials checked for requested depth, score, legal chosen move and selected-move value. Timings overlapped a low-priority historical mutant replay; no new performance-superiority claim is made. No new playing-strength tournament was run. Native kernel and binaries, models, opening book, UI source and mathematical solvers are byte-identical to the previous release; Classic/Forge/Ultra JS were changed only for progress-snapshot isolation.

## Remaining limitations

Linux/Chromium only. Existing browser harness uses the exact HTML via `page.set_content`; actual local-file/real-origin persistence, Firefox/WebKit and Windows/macOS remain unverified. Full mathematical implementation proof and perfect-play solution remain open. No multi-day soak or full cross-platform resource-exhaustion campaign was run in this pass. The raw mutation ledger remains explicitly incomplete as assurance of all possible defects. The result is a passing engineering release under the documented local-use scope, not a claim that the game is solved, unbeatable, or universally correct.
