# Knight Moves Ultra v3.0.18 — release-closing repair and assurance report

## Scope and baseline

The starting point is the supplied v3.0.17 ZIP. The intended product is a local/offline 7×8 strategy game plus a research laboratory. No game rules, search profiles, heuristic weights, trained models or opening book were intentionally changed. Framework workflows were applied in-session: Trillion Developer++ (orchestration, adversarial review, assurance and edge cases), Instant Reasoning Amplifier MAX+, OmO Controller's native fallback, Algorithm Foundry and SOTA Codebase Auditor. No external OmO RPC runtime or independent model-agent execution was available. This is a bounded engineering release campaign, not a proof of universal correctness or competitive supremacy.

## Production repair

The previous `native/build.sh` directly overwrote the two shipped outputs. A fake compiler that fails after writing a partial second output demonstrated that the first output was already replaced and the second corrupted. The new script compiles both in a private same-filesystem staging directory, checks nonempty regular outputs and destination types, publishes only once both succeed, and attempts to restore the prior executable if the second publication fails. It keeps recovery material if that rollback itself fails. `test_campaign18_build.py` exercises first/second compiler failures, empty/missing output, successful publication, unsafe destination types and publication rollback. Four test groups passed. The baseline and repaired reproductions and hash checks are in `evidence/campaign18/`. A real rebuild reproduced the original native executable, WASM and HTML SHA-256 values exactly. This is handled-failure protection, not an atomic two-file transaction across concurrent writers, power loss or hard termination. A maliciously successful compiler generating nonempty invalid binaries is outside the build-script guarantee; the release tests independently exercise actual compiler outputs.

## Verification additions

- Eight new Node behavioral tests in `test_campaign18.js`: canonical board and move contracts, recorded independent board/search corpus, neural arithmetic, policy and native adapters, deterministic MCTS fixture, mathematical proof/certificate handling, laboratory and tournament controls, atomic flush and file identity, and CLI inputs/outputs. The independent corpus originated in campaign 17; this is a fresh replay, not an entirely fresh independently generated corpus. The MCTS fixture is a deterministic baseline behavior contract, not an optimality oracle.
- Browser regression exercises allocation failure, stale cached callbacks, empty and malformed variation handling, clearing selections, history navigation/isolation and automatic-mode undo. Unmodified HTML passes the targeted regression. Temporary instrumented HTML is used for coverage only.
- The UI condition instrumentation (`campaign18_ui_conditions.js`, `campaign18_browser_conditions.py`) records both outcomes of 195 explicit condition sites: if/ternary/loop tests and left operands of logical expressions. It preserves value semantics and uses the actual browser integration suite. It excludes optional-chain internals, exception edges, implicit iterator exits and worker code in strings. The first run exposed a missing copied match fixture in the test harness; the corrected run passed all 16 scripts with 389/390 outcomes. A further historical-navigation fixture targets the last missing nullish-coalescing outcome. The consolidated verifier gates this metric separately at 95%, without replacing either the original raw-range report or the normalized CDP execution metric.
- Existing release gates for all 17 measured Node modules, native and Python language coverage, sanitizers and browser integration remain active. `verify_release.sh` also runs the new build fault test and condition gate.

## Expanded mutation experiments (fresh)

### New 192-case sample

A deterministic 12-per-module attempt at offset 12 produced 192 actual mutations across the production JS population (some modules exhausted at that offset). Initial counts: 85 killed, 106 survived, 1 infrastructure failure. The matched replay of all 107 non-killed cases with expanded module-specific behavioral tests returned 73 killed, 32 survived and 2 timed out. Combined cumulative counts: 158 killed (82.29% of 192), 32 survived, 2 timed out, no remaining infrastructure failure in that set. Original 85 kills were not rerun with the replay suite. No mutation was classified as killed merely due to a timeout. Test selection is bounded and not exhaustive; equivalence is not assumed. Raw results, source hashes and logs are retained in `evidence/campaign18/mutation-sample` and `replay`.

### Complete generated three-core-module population

The new direct-contract VM harness attempted the entire generated population for `engine.js`, `advanced.js`, `ultra.js` (within the operator generator's grammar, not all possible semantic mutations). Independent previously recorded board/search outputs, a deterministic MCTS fixture and validation contracts were used. All three original unmutated sources passed the harness under the 2s baseline deadline. Individual mutants used a much shorter 250ms deadline, while several processes were active; therefore a timeout is ambiguous and not a kill or proven nontermination. No equivalent-mutant exclusions or numerator inflation were applied.

| Module | Attempted | Killed | Survived | Timeout | Syntax-invalid |
|---|---:|---:|---:|---:|---:|
| engine.js | 516 | 267 | 239 | 10 | 0 |
| advanced.js | 370 | 147 | 184 | 38 | 1 |
| ultra.js | 326 | 127 | 42 | 157 | 0 |
| Total | 1212 | 541 | 465 | 205 | 1 |

These are raw outcomes, not a full-suite mutation score. A surviving mutation may be equivalent, affect performance only, or expose a real test blind spot; 465 have not all been classified. The high timeout rate for Ultra particularly requires a calibrated rerun. These trials overlap the broader sample and must not be added as distinct coverage. The remainder of the 3399 generated JS population has not been exhaustively evaluated, and prior C++/Python/browser mutation evidence remains sampled. See `core-engine`, `core-forge`, `core-ultra` for exact source spans, source digests, outcomes and diagnostics.

## Limitations

Linux and Chromium are the execution environment. Direct local-file and real-origin browser navigation are administratively blocked, and Firefox/WebKit executables are not installed; browser tests use the exact HTML via `page.set_content`. Windows/macOS execution and real-origin persistence remain unverified. No new isolated strength tournament or complete mathematical implementation proof was executed. No new SMT claim is made; prior formal obligations remain evidence scoped to their original assumptions. Full-game optimality and universal software correctness remain unproved. Prior long-duration stress experiments and native fuzzing evidence are retained, not counted as new executions. Release acceptance concerns the documented local-use scope and regression gates, not exhaustion of every conceivable research task.

## Final isolated consolidated verification

`sh verify_release.sh evidence/campaign18/final-release` completed with exit code 0 on the candidate. The final regression suite passed 187/187 Node tests, all 17 individual JS branch gates (aggregate 100% lines, 97.93% branches, 99.23% functions), native coverage (100% lines, 96.30% branches), sanitizer harnesses and 302 expected CLI sanitizer records, all 16 ordinary browser scripts, all 16 separately instrumented browser scripts and Python training, record, promotion and resource tests. Browser conditions: 390/390 explicit outcomes (100%, scoped as above); normalized CDP execution ranges 544/544, historical raw ranges 387/420 (92.14%). The final historical navigation fixture closed the last observed explicit condition gap. The source identity ledger confirms that the only altered original non-documentation/non-test-configuration production file is `native/build.sh`; existing engine source, binary and HTML files match the baseline exactly. No known reproduced production defect from this campaign remains open. See the final-release directory and exit record for raw evidence.
Python measured statement coverage: 99.15%; branch coverage: 95.62%. Both gates passed.
