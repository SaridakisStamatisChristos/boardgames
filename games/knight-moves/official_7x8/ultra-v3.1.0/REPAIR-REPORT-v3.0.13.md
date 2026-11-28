# Knight Moves Ultra v3.0.13 — verification campaign and repair

## Scope and release disposition

The unchanged v3.0.12 archive is the rollback baseline. This is a bounded first execution of the full verification backlog, not a declaration that all backlog gates are closed. v3.0.13 is a candidate with a benchmark-integrity repair and expanded research tooling. The core engines, UI JavaScript, native executable, WebAssembly, models, opening book and Python training code are identical to the baseline (SHA-256 evidence in `evidence/campaign13/repair/preservation.json`). No playing-strength promotion was made.

## Reproduced defect and correction

Both comparison benchmarks previously checked legal moves and reported root scores, but did not check whether the selected move actually achieved that score. An injected legal sphere pass (3 to 1) with value -3 was accepted alongside a reported optimum +99. The old Ultra benchmark still reported 16/16 matches. The repaired benchmark rejects the same counterexample (15/16 matches; nonzero exit). `benchmark_check.js` evaluates each distinct selected child with the appropriate exact reference search, adjusts the terminal mate distance, rejects incomplete depth and invalid moves, and requires every trial's move value and score to match the reference root result. This checks selected-move consistency with the reported root score; it is not an independent full-depth proof of root optimality. Timings exclude validation search. All 28 deterministic positions and 184 individual trials passed the repaired full depth-five comparisons. Timing runs overlapped other work; no speedup is claimed.

## Evidence ledger

| Campaign | Executed result | Disposition |
|---|---|---|
| Standard regression | Baseline full verifier exit 0; candidate 134/134 standard Node tests, native coverage and sanitizers passed | Candidate consolidated run incomplete |
| Extended JavaScript coverage | 138/138 tests, 100% measured lines, 98.71% functions, 96.79% branches | Aggregate pass; per-module partial |
| Automated mutation testing | First stratified sample 128: 47 killed, 64 survived, 9 timed out, 8 baseline failures. Second sample 136: 68 killed, 68 survived; no timeouts or harness failures | Partial; 3,357 enumerated mutation opportunities across 17 Node modules, not all executed. Equivalent mutants not classified; UI, Python and C++ not in this automatic sample. Tests use selected module-specific scopes, not full suite per mutant. Samples differ; do not aggregate or compare as matched scores. |
| Property testing | 2,400 board cases, 9,548 legal transitions, 4,774 symmetry checks, 9,548 invalid moves rejected, 360 exact comparisons, 60 bounded proof comparisons | Pass for tested corpus |
| Native coverage-guided fuzzing | 100,000 libFuzzer inputs; ASan and UBSan, 418 coverage counters, 1,978 features, final corpus 265 inputs; no detected failure | Pass for budget; not every input reaches a legal board |
| Independent rules/minimax | 2,972 board cases, 321 searches and 40 tactical certificates | Pass on sampled corpus |
| Bounded stress | 20,000 WASM searches, 319,874 nodes, 282 resets, sampled peak RSS 43,847,680 bytes, sampled JS heap ~4.9–5.0 MB | Pass; not a multi-day soak |
| Resource exhaustion | Node old-space flag 64 MB, actual V8 total heap limit 117,440,512 bytes; bounded stress passed | Partial; no actual OS OOM/disk exhaustion or exhaustive failure schedules |
| Browser execution coverage | Baseline full CDP capture: 100% lines, 322/366 ranges (87.98%); candidate partial three capture union 100% lines, 238/301 ranges (79.07%) | Below 95%; different observed denominators, not a regression comparison |
| Browser portability | Chromium offline exact HTML injection; direct file and localhost navigation administratively blocked; no Firefox or WebKit installed | Partial / blocked; real-origin reload and cross-browser unverified |
| Concurrency schedules | 24 real worker restart cycles and 180 deterministic stale callback schedules; no page errors or external requests | Pass bounded campaign; not exhaustive interleaving exploration |
| Reduced-board solving | 44,280 states, 59,308 edges, queue and synchronous attractor solvers agree | Exhaustive for reduced model only |
| Formal invariants | Z3 4.13.3.0, eight abstract obligations UNSAT | Verified abstract obligations; source refinement open |
| Compiler matrix | 107 positions x 4 GCC 14.2 / Clang 17 builds, O0/O2/O3, assertions in two builds; all 428 score/depth comparisons agree | Linux only; Windows/macOS unverified |
| External engine comparison | Public implementation rules inspected; no matching executable opponent identified | Blocked for fair direct comparison |
| Competitive pilot | 36 games at 250 ms, paired colors, independent replay | Partial; modest sample, concurrent workload, no promotion or overall champion claim |

## Extended coverage results

Candidate `npm run coverage:extended` exited 0, 138 tests passed. This includes the standard suite plus four extended CLI, proof, benchmark and reproducible-build tests. Both benchmark modules and the new validation helper reach 100% branch coverage. Four modules remain below 95%: `cli.js` 92.31%; `native_parallel.js` 94.44%; `proof_number.js` 94.87%; `ultra_cli.js` 84.21%. Node's V8 branch ranges can vary by actual execution and observed ranges; line coverage on compact code is not an exhaustive correctness measure. Baseline full run fresh Python 99.08% statements, 95.51% branches; candidate Python source identical, but candidate full run did not reach that stage. Candidate native coverage 100% lines, 100% functions, 98.56% regions, 96.30% branches. Candidate native CLI sanitizer records: 300 valid and 2 invalid expected outcomes.

## Mutations: important negative result

The earlier 27 hand-selected JavaScript mutants are not representative of the generated population. The second sample's observed detection is 68/136 = 50%. All 68 survivors are retained in `repair/mutations/mutation-summary.json`, with source offsets, replacement, original text, and test scope; raw outcomes are in `mutation-results.jsonl`. Some survivors may be equivalent or outside the selected test scope. Do not equate 68 survivors with 68 production defects. No overall mutation-quality release gate is claimed. The initial sample and its failures are preserved separately at the campaign root. Enumerated population: 3,357 syntactic mutation opportunities in the candidate runner; samples generated deterministically by source locations and SHA-256 order.

## Reduced-model results

Model: 3 columns x 4 rows, two blocks per side, one sphere on a friendly block, both sides to move, same basic pass/knight rules, infinite cycles treated as draws. All indexed states included, not necessarily reachable from a particular initial setup. Two algorithms independently solve the same generated graph; this does not independently validate the graph construction or establish the full 7x8 game's value.

| Geometry | States | Edges | Win | Loss | Draw |
|---|---:|---:|---:|---:|---:|
| Straight | 22,140 | 28,002 | 9,198 | 7,684 | 5,258 |
| Queen | 22,140 | 31,306 | 11,178 | 8,620 | 2,342 |

W/L/D are from the side-to-move perspective. Z3 separately discharged four fixed-arity fail-soft max-node obligations (1/2/4/8 children), an induction step, mate-distance adjustment, metadata injectivity and a legal-buffer bound. An initial 16-child unrolling timed out and is recorded; no claim of proving the C++ implementation from these obligations.

## Competitive pilot

Six paired openings per matchup, 12 games per matchup, both passing geometries, 250 ms/move, nominal depth limit 16, maximum 100 plies; executed alongside other verification processes. All records independently replayed. Capped games are unresolved, not wins or draws.

| Candidate vs opponent | Wins | Losses | Draws | Unresolved |
|---|---:|---:|---:|---:|
| Selective vs Tactical | 5 | 6 | 0 | 1 |
| Selective vs Native Exact | 6 | 4 | 1 | 1 |
| Tactical vs Native Exact | 6 | 5 | 0 | 1 |

The pilot does not establish a universal champion; preserve all profiles and the existing default. Not a large-scale tournament or a Master-budget test.

## Release verification limitation

Baseline v3.0.12 consolidated verifier exited 0 in this campaign. Candidate v3.0.13's consolidated verifier passed Node coverage and native sanitizer/coverage stages, then two browser scripts. Its third script stalled for more than 180 seconds and was terminated (exit 143). The precise cause was not established. Separate candidate Chromium stress and extended Node suite passed. Candidate Python stage and full candidate browser suite are not newly green. The partial browser capture is not equivalent to the full baseline capture. No claim of release readiness from inherited evidence alone.

## Reproduction

All commands from the archive root. The `campaign13` evidence root contains the baseline runs; `repair/` contains candidate runs. Many report paths include the original execution directory. Re-running may overwrite output evidence; use a copy of the archive to preserve history.

- `npm run coverage:extended`
- `sh verify_release.sh evidence/new-verification`
- `node campaign_properties.js`
- `node --expose-internals campaign_mutation.js 8 2` (set `KM_MUTATION_OUT` to a new relative directory to preserve previous results; larger first argument increases sample per module)
- `python campaign_reduced.py`
- `python campaign_formal.py` (requires libz3; abstract proof only)
- `python campaign_compilers.py` (GCC and Clang)
- `node --expose-gc --max-old-space-size=64 campaign_stress.js`
- `python campaign_browser.py` (Chromium + Playwright)
- `node campaign_tournament.js` (timed pilot; do not run alongside other CPU-intensive jobs for stronger inference)
- Native fuzz: `clang++ -std=c++23 -O1 -g -fsanitize=fuzzer,address,undefined -fno-sanitize-recover=all native/campaign_fuzz.cpp -o /tmp/km-fuzz`; run `/tmp/km-fuzz -runs=100000 -max_len=64 evidence/campaign13/repair/fuzz-corpus` against a copy of the corpus.
- Independent corpus and verifier scripts: `independent-campaign13/`.

## Open gates

Full generated mutation population and equivalent-mutant triage; every-module branch coverage >=95%; browser ranges >=95%; full candidate consolidated rerun; multi-hour soak with genuine resource failure; Firefox/WebKit and real local-file origin; Windows/macOS; source-level formal refinement; matching external engine; large isolated tournaments at real playing budgets. Full 7x8 game remains mathematically unsolved. This is a verified repair with bounded research results and explicit unresolved gates, not a certification of defect freedom or universal strength.
