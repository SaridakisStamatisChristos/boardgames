# Knight Moves Ultra v3.0.15 — Repair report

Baseline v3.0.14; in-session continuation of the evidence-gated adversarial repair workflow. Preserve rules, evaluation, default opponent, neural models, opening book and native kernel. No new strength tournament or global optimality claim.

## Production corrections

- `solve.js`: reject non-safe integer node and graph limits. Both entrypoints accepted 2^53 on a terminal position before repair (`evidence/campaign15/budget-baseline.log`). The terminal fixture avoids triggering resource exhaustion during reproduction. Valid representable budget behavior unchanged.
- `ui.js`: reject fractional or non-safe-integer AI score messages; all shipped engines return integer scores. Baseline Chromium regression fails specifically on the fractional score (`browser-baseline.log`); repaired HTML passes (`browser-targeted.log` and final consolidated browser suite). The test additionally exercises restored match, quota exception, route conflict, invalid import, worker failures and recovery, ponder completion and two-ply undo. Storage test uses injected storage, not real filesystem persistence.

## Mutation and search verification

Exact original 18 survivors rerun on isolated copies, mapped by source SHA-256 and exact span; only the solver offset was remapped after the safe integer patch. 10 killed, 8 survived, no infrastructure failures (`matched-survivors-summary.json`, `matched-survivors.jsonl`). Additional independently executed synthetic sign-test fixture detects another survivor: 1,200 paired openings, one positive and 1,199 negative, correct binary64 tail 1; mutated algorithm underflows to 0 (`statistical-extra.json`, `campaign15_statistical.js`). Thus 11/18 now detected; seven unresolved. Original 136-mutant population was not rerun; historical cumulative survivor reduction 68 to 7, not a new whole-population mutation score. `residual-ledger.md` records all seven and tentative classifications. The statistical fixture is not played games and is separate from the consolidated regression runner.

Two finite-depth mate-distance witnesses: correct +99995 vs mutated +99992 and +99998 respectively; independently evaluated with memoized exhaustive minimax and checked for selected move value. A synthetic valid-key repetition-history witness produces 0 vs -179 when the history cleanup mutation is restored. Original engine correct. Raw discovery log and source in `campaign15_discover.js`; time and node bounds limit the search. No assertion of full game optimality.

## Fresh final verification

`sh verify_release.sh evidence/campaign15/release` exited 0 (`release.exit`); fresh full Node suite 162/162 tests, 100% measured lines, 98.72% functions, 97.56% branches. Proof-number module 97.58%; CLI 92.86%; Ultra CLI 94.44%; all other included modules above 95% branch coverage. Native 100% lines/functions, 96.30% branches and 98.56% regions. Native ASan/UBSan and 302 native CLI records passed. All 13 browser scripts passed, including 18 opponent/geometry cases; observed UI execution ranges 369/398 = 92.71%, 43/43 physical nonblank lines. This is CDP range coverage, not branch coverage; directly opening a local file was not reverified. Python training and league, independent record and gate verification, and separate Python coverage gates passed. Full depth-five benchmark tests including selected move value passed within the Node suite. Initial test failure on signed zero and initial attempted proof fixture exceeding budget were corrected; earlier logs retained, no false passes.

## Scope and residuals

Two individual CLI coverage gaps, browser range gap, seven unresolved original mutants, full 3,357-opportunity JS population, broader C++/Python/browser mutations, other OS/browser engines, OS resource exhaustion, multi-day soak, full implementation formal proof, and new isolated competitive tournaments remain open. No attempt to claim all bugs fixed. No new independent full-position corpus run. No external runtime or agent execution claimed. Core JS search modules, C++ kernel, native binary, WASM, models, book, proof-number solver, CLI and benchmark sources unchanged from v3.0.14; the bounded solver and UI change. Rebuilt standalone HTML included. Baseline preserved.

Python measured statements 99.08%, branches 95.51%.
