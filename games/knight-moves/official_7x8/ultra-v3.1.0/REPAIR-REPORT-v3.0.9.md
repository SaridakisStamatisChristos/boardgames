# Knight Moves Ultra v3.0.9 — ninth adversarial repair

## Scope and framework execution

Baseline: `KnightMoves-Ultra-v3.0.8.zip`, SHA-256 `7f60ec872b4073e9f6bf06efabe16f3de18aff3366118be00aae7b7aa340d8a4`. No modification of that archive. The three requested plugin skills were read and applied: Trillion Developer++ (ACO, adversarial review, assurance); OmO Controller (reconstruction, dependency-aware work packets, selective falsification and independent verification); Cognitive Expansion Operator v2.0 (question/assert/refine, alternate hypotheses and contradiction reduction). No actual OmO RPC runtime or external answer_operator tool was exposed. Execution used the local container and bounded native cognitive passes, not independent hosted agents. Scope: repairs and verification, not new AI strategy or competitive performance promotion.

## Reproduced defects and fixes

| ID | Original v3.0.8 counterexample | Repair | Regression |
|---|---|---|---|
| R9-01 | A profile with explicit undefined depth and ms overrides was reported as depth 1, but a candidate actually completed depth 5. | Resolve effective defaults before validation and execution in both research drivers. Preserve rejection of null/invalid overrides. | `test_repair9.js` actual paired game and intercepted options in both drivers. |
| R9-02 | The shipped opening book returned a legal initial move but missed the same position with the two block arrays reversed. | Canonicalize board state before key lookup without mutating caller data. | Both geometries and both starting players; invalid board rejection. |
| R9-03 | A duplicate completed base record carrying a reserved campaign seed was discarded by trajectory deduplication before the seed-overlap check. The original CLI completed a new round and returned status 0. | Audit all original records and enforce seed reservations before dropping duplicate trajectories. | Real process-level duplicate seed experiment; no output directory created on rejection. |
| R9-04 | Independent Python record verification accepted a gate claiming depth 32, ms 1, timed true. JS decision replay and Python verifier also did not bind supplied per-engine control metadata. | Validate deterministic gate configuration in Python, and reject contradictory supplied per-engine metadata in both verifiers. Historical archives lacking all three later metadata fields remain supported. | Independent fixture and fresh per-engine metadata corruption tests. |
| R9-05 | Ultra CLI failed to accept a valid match export containing an eight-ply threefold repetition, while the legacy CLI correctly returned a draw. | Recognize match exports and replay history. Search respects repetition; history-aware parallel command uses explicit native serial fallback and preserves exact-mode restrictions. Proof and indexing remain board-only. | Both geometries, all eight research CLI profiles, three exact parallel modes, post-draw rejection, live match fallback and no-draw compatibility. |

Baseline witness output is recorded in `evidence/repair9/baseline-witness.txt`. No engine evaluation weights, model weights, search algorithm or graphical JavaScript changed. Only visible HTML release labels changed. SHA-256 equality for the core, native executables, models and solvers is recorded in `evidence/repair9/source-manifest.json`.

## Observed verification

- 116 Node tests passed with 99.71% line, 97.67% function and 92.72% branch coverage (Node v22.16.0). Coverage excludes test files. Compact physical lines are not evidence of full branch coverage.
- 21 selected JS semantic mutants detected; three selected Python semantic mutants detected. No surviving or infrastructure-error mutants in this selected campaign. Controls were run on isolated copies, including the real miniature league reproducer for duplicate-seed contamination. `npm run mutation` and `npm run mutation:python` reproduce the separate campaigns. This is not a whole-codebase mutation score.
- Fresh independently checked corpus, deterministic seed 94190357: 2,977 legal/terminal board states, 321 finite-depth search comparisons (107 positions across Classic, Forge and Native), no mismatches. Includes randomly generated reachable and arbitrary valid occupancies. Python oracle separately implements rules and brute-force minimax; it is not a formal proof for all states.
- All 40 shipped/research tactical certificates independently replayed; 20 of these were previously established shortest forced wins (17 in three plies, three in five), with 1,068 entries checked for those 20. No new solution of the opening.
- Exhaustive isolated passing regression checks 332,640 endpoint/blocker cases within Node suite; this is not exhaustive full-game enumeration.
- Native C++ instrumented coverage: 100% lines (76/76), 100% functions (50/50), 98.56% regions (614/623), 96.30% branches (468/486). AddressSanitizer and UndefinedBehaviorSanitizer harnesses passed; 302 CLI input records gave exactly 300 valid and two intentionally rejected records.
- Nine browser scripts passed against rebuilt HTML. All nine opponents in both geometries (18 configurations), worker fault injection and recovery, storage and malformed import paths, cache reuse, hint, undo, restart and cancellation. Browser UI coverage: 43/43 physical nonblank lines, 301/344 observed ranges (87.50%). Direct file navigation was blocked by the browser administrator policy; the exact HTML was tested through document injection, including offline play.
- Depth-five comparisons: 16/16 Ultra (JS, WASM and native) and 12/12 legacy cases matched evaluation score and requested depth. Measured speedups vs Forge on this run: WASM 19.83x, native 18.66x. Timed runs overlapped with browser tests; these numbers are descriptive, not isolated performance claims or repair-induced improvements.

- Python production instrumentation: 323/327 statements (98.78%), 147/156 branches (94.23%), combined 97.31%. Nine independent gate tests and five record-validation tests passed, as did the instrumented process-level training and real one-round league suite.
- The complete `sh verify_release.sh evidence/repair9/full` invocation exited **0** on this release. JavaScript branches, Python branches and browser observed ranges remain below 95%; no all-path claim.

## Residual limitations

Universal software correctness, global playing strength and mathematical optimality remain unestablished. No fresh competition to measure playing strength. No complete mutation or state-space coverage. Independent metadata replay is reproducibility evidence, not cryptographic historical attestation; legacy evidence without optional later metadata fields is accepted for backwards compatibility. Browser direct local-file persistence was not reverified because navigation is administratively blocked. The unchanged native engine is still the reference default; no model promotion or weights changes made. All new code runs locally without external services.
