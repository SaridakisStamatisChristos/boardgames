# Knight Moves Ultra v3.0.4 — fourth repair pass

## Scope and disposition

Targeted adversarial repair of v3.0.3, preserving both rulesets, nine opponents, difficulty levels, native search strategy, and shipped models. No feature expansion or new model promotion. This is a verified incremental repair, not a proof of absence of defects.

## Findings and repairs

| Finding | Repair |
|---|---|
| Legacy random seed coercion aliases distinct inputs (0 and 1, for example). | Require integral seeds in the 1..2^32-1 range; reject overflowing generation and tournament ranges. |
| Legacy self-play silently accepts invalid search budgets and opponent profiles when the random opening consumes the entire game. | Validate both agents and experiment budgets before the first move. |
| Legacy training, pattern mining and opening-book generation trust unverified trajectories and outcomes; duplicated games can cross training/test partitions. | Replay full records, check canonical state, legal moves, terminal outcomes and repetition; deduplicate before splitting and consuming records. Puzzle extraction also uses the audited records. |
| Tuning seed schedules overlap when there are more than 100 pairs per round, or sufficiently many rounds. | Compute a nonoverlapping stride and independent holdout range; reject overflow. Applied to legacy and native graph tuning. |
| Tablebase probing can return a root loss despite a child labeled loss (a winning option), or other locally contradictory values. | Reject locally impossible root/child combinations. Missing entries remain unknown. This is not a global tablebase certificate verifier. |
| Combinatorial unrank coerces booleans, blank strings and other unintended inputs to integers. | Accept only bigint, safe integer number or canonical unsigned decimal strings. |
| Parallel workers can return malformed explicit routes while matching the assigned move's endpoints. | Normalize the worker move, reject invalid routes, clean up workers, and retain the original assigned canonical move. |
| Worker messages with malformed backend metadata or uncoercible error objects can throw in UI rendering. | Check metadata types, guard error text, enforce depth bounds appropriate to classical and MCTS profiles, retain recoverable error state. |
| Research API accepts nonboolean policy and timing flags. | Reject invalid flags at entry. |

## Verification executed for this release

- 88/88 Node tests passed with coverage instrumentation, including six new targeted suites. 99.64% line coverage, 92.19% branch coverage, 97.72% function coverage across the 15 measured production modules. Tests are excluded from these numbers.
- Seven browser suites passed on the final HTML source; 18/18 opponent/ruleset configurations passed. Nine CDP captures: 42/42 nonblank physical UI lines executed (100%), 295/334 observed execution ranges (88.32%). The compact source means line coverage is not equivalent to exhaustive statement/branch coverage. Worker-script execution is not included in the UI capture metric.
- New browser regressions: invalid metadata, invalid depth, malformed error payload, valid MCTS depth 95 and invalid depth 96, retry to legal AI response.
- Fresh native ASan/UBSan adversarial harness and 302-record batch passed. Fresh native instrumented coverage: 100% line and function coverage, 98.54% region coverage, 96.81% branch coverage. Timing-dependent branches may differ slightly from the prior run.
- Fresh independent Python record validation: four unit tests passed. The Python production modules are unchanged; their prior v3.0.3 coverage evidence (99.10% statements, 97.27% branches) is retained, not presented as newly measured coverage.
- All five shipped game datasets audited by the JavaScript replay validator: 384, 128, 524, 12 and 32 records respectively. These datasets overlap; these counts are not a claim about unique games across datasets.
- Fresh full-depth benchmarks: 16/16 Ultra positions and 12/12 legacy positions agree at depth five. On the test machine the observed Ultra WASM/Forge time ratio is 22.60x and native/Forge is 20.23x; these are small-corpus measurements, not a new speedup attributable to this repair.
- SHA-256 comparison confirmed byte identity with v3.0.3 for all three core JS search modules, native source/binaries, model header, models, opening book and Python training/record/league modules. See evidence/repair4-preserved-files.txt.

## Reproduction

Run `npm run coverage`, `python test_repair4_browser.py`, `python test_game_records.py`, `node benchmark_ultra.js` and `node benchmark.js` in the project directory. `sh verify_release.sh` includes the new browser suite. Fresh evidence is named `evidence/repair4-*`; earlier results are retained. Browser tests require Playwright and Chromium; native coverage requires Clang/LLVM tools; Python training requires NumPy and coverage.py for instrumentation.

## Remaining limitations

JavaScript branch and browser execution-range coverage remain below 95%. Native/Python coverage metrics are distinct, and the previous Python coverage is inherited. The combined browser command hit the execution limit, so browser suites were completed individually; the consolidated release script was not rerun end to end. Direct local-file navigation is blocked by the test environment (ERR_BLOCKED_BY_ADMINISTRATOR), while offline testing of the exact HTML content passes. No new strength tournament, full game solution, or global verification of arbitrary tablebases is claimed. Non-happy-path testing is extensive but not exhaustive.
