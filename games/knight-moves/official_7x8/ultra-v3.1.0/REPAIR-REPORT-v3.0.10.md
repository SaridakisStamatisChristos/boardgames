# Knight Moves Ultra v3.0.10 — Tenth adversarial repair pass

Baseline: v3.0.9, preserved unchanged. Scope: search-budget contracts, experiment-control integrity, asynchronous import ordering, and regression assurance. Trillion Developer++, OmO Controller native fallback and Cognitive Expansion Operator v2.0 were used as in-session workflows. No external OmO runtime or independently hosted agents were available; no standalone answer_operator tool was exposed.

## Reproduced defects and repairs

1. **MCTS ignored the hard node cap.** The baseline returned ten simulations for `{nodes:1,simulations:10,ms:10000}`. The repaired engine validates an optional positive safe-integer node limit and runs at most `min(simulations,nodes)` simulations. The deterministic experiment runner now tests completion against that same effective target. MCTS's node counter denotes completed simulations, not allocated tree nodes. Invalid limits fail before searching.
2. **Fractional native deadlines distorted comparisons.** The native ABI truncates milliseconds. A native 1.9 ms request actually supplies 1 ms while MCTS accepts 1.9 ms. The previous report falsely labeled them equal. The runner now normalizes native milliseconds before checking equality, rejects unequal timed budgets unless explicitly permitted, and reports the actual configured budgets. This is not a hard wall-clock guarantee; clock polling and overhead still matter. The common MCTS depth field is an experiment parameter, not a traversal-depth cap.
3. **Delayed match imports could roll back newer preferences.** A browser regression reproduced a file read replacing a later Casual selection. Changes to live difficulty, opponent, opening book, pondering and orientation now invalidate pending imports. Ordinary imports with no intervening change still succeed. Staged new-match setup controls were not changed.

## Tests and verification

- Three new Node tests: both passing geometries and starting players, small and oversized caps, eight invalid cap values, deterministic capped self-play, fractional-time comparisons, and explicit unequal-time opt-in.
- Browser regression reproduces the old race, then checks five live preferences and a successful normal import.
- Independent Python gate tests confirm a scoring pass cannot relay beyond the goal and a terminal board has no moves.
- 24 selected JavaScript mutations and 3 Python mutations detected; not a whole-codebase mutation score. The initial mutation run classified the old undefined-profile mutant as an infrastructure error because a new semantic guard rejected the invalid experiment with a specific unequal-time error. The final mutation runner recognizes that particular expected domain rejection, without treating arbitrary process failures as success. Initial and final logs are preserved.
- Fresh independent Python rules/search oracle: 2,975 positions, 321 finite-depth comparisons across the three exact engines, no mismatches. Rechecked 40 certificates, including 20 shortest forced-win certificates. No new proof of the opening position.
- Full-depth benchmarks: 16/16 Ultra comparisons and 12/12 legacy comparisons matched scores at depth five. Native and WASM were about 17.19x and 19.08x faster than Forge in this run. Timing overlapped other tests, so these are observational, not new speedup claims.
- Native source, executable and WASM; reference and Forge search source; trained neural models; opening book; and mathematical solvers are byte-identical to the baseline. Only the MCTS adapter, research control logic, UI, tests, release tooling and documentation changed. See source-manifest.json.

## Limitations

File navigation and even intercepted synthetic-origin navigation were blocked by Chromium administrative policy; the HTML itself was exercised offline using injected document content. Direct file opening and actual browser-origin reload persistence were not established. No competitive-strength tournament or full-game solving was attempted. Coverage is scoped to the instrumented production modules and inline UI, not all possible behavior; compact source can inflate line coverage. Selected mutation detection is not exhaustive. No absolute correctness, security, or playing-strength claim is made.

## Reproduction

`npm run coverage`, `npm run mutation`, `npm run mutation:python`, `sh verify_release.sh`. Fresh evidence under `evidence/repair10/`, independent oracle/certificates under `independent-repair10/`. The prior release is the rollback baseline.

## Final release gate (fresh run)

| Metric | Result |
|---|---:|
| Consolidated verifier | Exit 0 |
| Node regression tests | 119/119 |
| JavaScript line/function/branch coverage | 99.71% / 97.67% / 92.79% |
| Native C++ line/function/region/branch coverage | 100% / 100% / 98.56% / 96.30% |
| Python statement/branch coverage | 99.08% / 95.51% |
| Browser inline UI line/range coverage | 100.00% / 87.50% |
| Native sanitizer records | 302/302 expected outcomes |
| Browser scripts / opponent-ruleset matrix | 10/10 / 18/18 |
| Selected mutation detection | 27/27 |

All measured line/statement metrics pass the 95% target. Native and Python branch coverage also pass; JavaScript branches and browser observed ranges remain partial. The final consolidated verifier was rerun after the new tests and release-label change.
