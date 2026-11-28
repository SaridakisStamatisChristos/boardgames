# Knight Moves Ultra v3.0.2 — second adversarial repair and coverage pass

**Baseline:** exact distributed v3.0.1 ZIP, extracted into a new directory. All 61 baseline tests passed before repairs. No rule, opponent selection, difficulty setting or shipped trained model was removed. The previous report remains `REPAIR-REPORT-v3.0.1.md`.

## Findings and repairs

| Area | Finding | Correction |
|---|---|---|
| MCTS training labels | Reproduced: one simulation returned 18 children with zero total visits. Root-only expansion consumed the entire simulation budget. | Expand root before counted traversals; one actual simulation now assigns a real child visit. A historical all-zero visit target falls back to the played move in the trainer. No fabricated visits in the search output. |
| JavaScript search | Reproduced: malformed repetition keys were accepted by Forge/Classic. | Shared canonical history validation (including sparse arrays, maximum length, key format and reconstructed position). Classic position validation and depth-exact transposition score reuse. |
| Opening book | Reproduced: a non-array entry caused `object is not iterable`. | Skip malformed entry containers and illegal moves without crashing. |
| Research configuration | Reproduced: an unknown agent could be accepted if the game only used random opening moves. | Validate both agents before play, budgets, simulation seed range and puzzle limits. Unknown engine profile no longer silently falls back; CLI numeric inputs reject malformed values. |
| Tournament integrity | The xorshift PRNG uses 32-bit seeds, but unrestricted integer seeds could alias or wrap. | Restrict new Ultra research and league promotion seeds to nonzero 32-bit range and reject overflowing sequences. One preexisting synthetic test fixture used zero; its seed values were shifted to start at one without changing the paired-result assertions. |
| Partial tablebases | Reproduced: a malformed child value was returned as if it were usable data. | Validate root and child values, reject draws in incomplete tables and reject values contradicting terminal positions. This checks local structure, not the authenticity of arbitrary imported tables. |
| Native protocol | Reproduced: `garbage` as the first token of native CLI input exited with status 0. | Distinguish clean EOF from malformed/truncated records; retain explicit per-record rejection for invalid positions. |
| Native boundary checks | Invalid raw history lengths left previous history active; raw evaluation accepted out-of-range graph weights; raw deadline bound differed from adapter. | Clear history on rejection, reject out-of-range graph weights before evaluation, enforce matching deadline bound. |
| Native model generator | Accepted finite model weights could exceed signed 16-bit quantized storage. | Validate shape/range at generation and use 32-bit quantized parameters. Shipped model numerical values are unchanged. |
| Legacy neural training | Malformed feature vectors, nonfinite targets and invalid learning budgets were not consistently rejected. | Validate training arrays and bounds before optimization. |
| Python policy trainer | Empty partitions, invalid board/label shapes, negative visit targets and nonfinite scores could fail late or propagate invalid training data. | Reject malformed datasets and empty completed-position partitions before optimization; require finite checkpoint. Use played move fallback for old zero-visit records. Validation does not constitute a complete independent game replay checker for arbitrary datasets. |
| League resource validation | Invalid upper budgets and seed overflow could be detected after creating the output directory. | Validate before creating output. |
| Browser worker lifecycle | Malformed responses, illegal PVs/moves, synchronous dispatch failures and no-move replies could leave a bad worker available for reuse or cause an uncaught UI error. | Validate response shape, numbers, PV and move; discard faulty worker, expose recoverable pause, allow fresh retry. Normalize legal pass paths for display. |
| Parallel search worker lifecycle | Constructor or synchronous dispatch failure could strand already-started workers; unexpected worker exit or malformed response was insufficiently handled. | Cleanup all allocated workers on failure; track assigned root move, validate reply, reject unexpected exit even with exit code zero; reject instead of publishing bogus score. |

## Measured coverage (actual instrumented execution)

| Scope | Lines/statements | Branches / ranges | Functions / regions |
|---|---:|---:|---:|
| 15 Node JavaScript production modules, including CLI/build/benchmark scripts (V8) | 99.61% lines | 91.58% branches | 97.63% functions |
| Shared native C++ engine source including native CLI (LLVM) | 100% (64/64 lines) | 96.81% (455/470 branches) | 100% functions (50/50); 98.54% regions (606/615) |
| Python training, league and header generator (coverage.py) | 98.95% statements (94/95) | 95.65% (44/46 branches) | 97.87% combined |
| Inline UI across seven Chromium CDP captures | 100% (41/41 nonblank physical lines) | 88.18% observed executed ranges (276/313) | CDP range metric, not a conventional branch metric |

The 95% **line/statement** target is exceeded in each measured component. Native and Python also exceed 95% branch coverage. JavaScript and browser observed ranges **do not** meet a 95% branch/range target. Compact source has many statements per physical line, so line coverage is not equivalent to statement or branch completeness; the browser range calculation records observed V8 ranges, not exhaustive theoretical branches. Test scripts, generated HTML/embedded data, binary models and compiler/library code are not counted as production source. WASM is separately executed in JS and browser tests but not independently instrumented for C++ source coverage. No single misleading blended percentage is claimed.

The `npm run coverage` gate actually ran with a 95% line minimum and excluded test files. The added `verify_release.sh` assembles the independently executed commands into a reproducible verification workflow with gates for Node line coverage, native line/branch coverage, browser line coverage and Python combined coverage. The complete script has not been rerun as a single command in this turn. Use Node 22+, Python with NumPy, coverage.py and Playwright, Chromium, C++23 compiler, clang++ with wasm32 support, llvm-cov and llvm-profdata on Linux for development verification. No dependencies are required to play the built HTML.

## Verification evidence

- 75/75 Node automated tests passed under coverage (61 original + 14 new top-level tests, each potentially multiple cases). Includes prior 8,000 native and 4,000 Forge differential positions, exact search and proof tests, plus 80 interrupted-search/cache comparisons, 14 parallel worker fault cases across two implementations, and real process CLI command checks. Both benchmark entry points were run during instrumented tests; their timings are not performance evidence.
- Native API harness: 320 positions across both geometries, five modes, valid and invalid buffers/options, extreme signed weights, double-terminal rejection, repetition histories, cache profile switching, epoch wrap and interruption. Passed ASan and UBSan with exit 0. The independent sanitized CLI reran all 302 original records; the original maximum-history regression passed again.
- Five browser test scripts passed, including nine opponents × two geometries, real AI replies, restart, pause, replay, hint, undo, book, ponder, import/export, malformed replies, stale callbacks, invalid moves/PV, worker crashes and dispatch/constructor failures, oversize and corrupt imports, post-repetition continuation rejection, and mocked storage corruption/quota failure. Seven CDP captures include the two storage tests.
- Python process tests passed: actual training with internal and external holdout, eight malformed dataset families, empty/small datasets, historical zero-visit labels, invalid and wide model-header values, invalid league budgets, preexisting output directory and one real local league round. No candidate produced in tests replaces the shipped champion.
- Fresh uninstrumented exact-depth comparisons: Ultra WASM/native/Forge scores and depths matched **16/16** positions; legacy/Forge scores matched **12/12** positions. Timings are saved as raw observations; concurrent verification and host variability prevent a controlled speedup claim for this repair release.
- Direct file:// navigation remains blocked by the test environment. Exact HTML was loaded into Chromium offline. Storage restore/quota/corruption was tested using a mocked boundary; physical file navigation and reload persistence on the user's actual browser remain unverified.

## Remaining limits

Full enumeration of every non-happy path is not a finite practical claim for a concurrent search engine and external browser/OS. The exercised failure families are extensive; uncovered JS branches and browser ranges are explicitly retained in the reports. Unexpected resource-exhaustion under actual OS limits, cross-browser real file persistence, and full-size training/tournaments are not comprehensively tested. Historical speed/strength results are not silently re-certified: the MCTS counting behavior and seed contract changed, so new competitive experiments would be needed. No new neural model is promoted. The full game remains unsolved.

## Reproduction

```sh
npm test
npm run coverage
sh verify_release.sh
```

Evidence files begin with `evidence/repair2-` and include the actual Node coverage output, native LLVM summaries, sanitizer outputs, Python coverage JSON, browser CDP captures, five browser transcripts and fresh benchmark JSON. Archived evidence is unchanged. The shipped standalone HTML contains the rebuilt native WASM and existing trained model.
