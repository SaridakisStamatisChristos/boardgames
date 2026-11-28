# Knight Moves Ultra v3.0.8 — eighth adversarial repair

## Scope and evidence contract

Successor to v3.0.7, using the Trillion Protocol as a deeper verification workflow and the Trillion Developer++ orchestration, adversarial and assurance methodology. These are workflows performed in this session, not independently hosted agents. Baseline archive SHA-256: `75ab6f8bf97ce4cf3b0f7b9e9fdf7c7705cb7291c3a87aa8f75171ddb9a15389`. No new gameplay features, model promotion, evaluation changes or strength claims. v3.0.7 remains available as rollback.

## Five reproduced defect families

| Finding | Baseline witness | Correction |
|---|---|---|
| Training-position leakage into gate opening | Seed 110, queen geometry, first player 0, canonical position `15950572273` occurs at ply five of shipped completed game seed 387 (39 plies, goal). Its fourth-ply canonical position is different (`1386297277`). The old gate selected the contaminated opening. | Both JS reservation and independent Python gate verification exclude all recorded positions, deduplicated and symmetry canonicalized. The repaired reservation selects seed 111 for the witness. |
| Shared replay ignored optional threefold adjudication | An eight-ply legal cycle returns to the initial position for the third time. The old replay function accepts a ninth move even with `drawRule:true`. The UI had a separate check, so the common engine API and non-UI clients were inconsistent. | Centralize adjudication in `engine.replay`; remove duplicated UI check. Final draws are accepted and subsequent moves rejected. Draw-disabled matches remain playable. |
| CLI search ignored draw-enabled match history | The old `cli.js search` produced a legal move on the already adjudicated eight-ply draw. | All legacy CLI search variants supply history. Parallel requests with repetition history use an explicit serial fallback; book lookup is disabled. Proof and tablebase commands retain their no-repetition contract. |
| Destructive output alias | A real temporary-copy `league.js generate` invocation with output equal to input returned success and replaced the input model with self-play data. | Introduce `io_guard.js`. Preflight and recheck output against all relevant input paths and filesystem identities before writing. Cover league generate/compare, legacy train/book/solve/retrograde, Ultra pns/book and puzzle export. |
| Ambiguous timed comparison metadata | A timed duel configured with candidate 25 ms and baseline 1 ms was reported with a single top-level 1 ms limit. | Reject undisclosed asymmetric timed budgets. Explicit opt-in allowed; report effective per-agent controls, shared budget or null, and requested default. No claim of identical actual elapsed time. |

See `evidence/repair8/baseline-witness.txt` for observed reproductions. All changes are scoped to interfaces, adjudication and scientific integrity. The native kernel, WebAssembly binary, native executable, Forge and Ultra search modules, solver modules, trained models and opening book are byte-for-byte unchanged; see `source-manifest.json`. The Classic rules/replay module and UI changed only to centralize match replay adjudication, not to change the move generator or search algorithm.

## Fresh verification

- 112/112 Node tests pass under coverage instrumentation (`node-final-coverage.txt`, exit 0). Five new Node suites and one new Python gate test. The tests exercise 27 CLI alias combinations (nine commands × three alias types) and verify preservation of the actual input bytes; distinct output still succeeds.
- 17/17 targeted non-equivalent semantic mutations killed, zero survived, zero infrastructure errors (`mutations.json`, `mutation-log.txt`). Includes all previous twelve and five new mutants. Each mutant has a passing unmodified control. This is not exhaustive mutation coverage.
- 332,640 isolated directed passing endpoint/blocker cases in the full Node regression suite.
- Fresh independently checked corpus seed 83180123: 2,976 valid boards (reachable walks and arbitrary valid occupancies), both geometries and both turns, no discrepancies in Classic/Forge/Native move sets, outcomes or applicable static scores. On 103 sampled nonterminal positions, 309 searches (all three exact profiles, requested depth 2 or 3) matched a separate Python minimax calculation of score and selected-move value. `independent-repair8/corpus.js`, `oracle.py`, `corpus.json`, `oracle-result.json`.
- Independent certificate checker: all 20 shipped proofs and 20 previously generated shortest-win certificates pass again; the latter comprise 17 three-ply and three five-ply wins, 1,068 certificate entries. Not a new solution of the opening.
- Native ASan/UBSan and adversarial/history harnesses pass; 302 CLI records: 300 valid and two intentionally invalid, with expected nonzero mixed-batch exit. Native source and binaries unchanged.
- Nine browser scripts passed against rebuilt actual HTML, including all 18 opponent/geometry combinations, malformed worker replies, restart, pause/retry, stale messages, storage failures, import and post-draw rejection. Direct file navigation remains blocked by environment policy; document injection and offline network checks passed.
- Python training/independent-record/gate test suites passed, including one real training league round. The independent Python verifier rejects the contaminated seed-110 gate and accepts the corrected gate's replay evidence (not necessarily promotion).
- Full depth-five benchmarks: 12/12 Classic–Forge and 16/16 Forge–Native–WASM score comparisons matched at requested depth. Timings are recorded but are not a strength or new optimization claim.

## Instrumented coverage

| Scope | Lines/statements | Functions | Branches / ranges |
|---|---:|---:|---:|
| JavaScript production modules | 99.70% | 97.64% | 92.89% branches |
| Native C++ engine | 100% | 100% | 96.50% branches; 98.72% regions |
| Python training/validation modules | 98.75% | — | 94.16% branches |
| Inline browser UI | 100% physical lines | — | 87.50% observed execution ranges |

The 95% line/statement requirement passes. JavaScript/Python branch and browser range targets remain below 95%. Native branch coverage exceeds 95%. Browser ranges are CDP observed ranges, not source-level branch coverage; compressed physical lines make line coverage less informative than ranges. Python combined statement/branch coverage 97.26%. Coverage can vary with timing and instrumentation.

## Verification sequencing and limitations

`sh verify_release.sh evidence/repair8/full` exited zero. During that run, the final CLI history and timed metadata fixes were applied after its Node stage; the complete Node suite was subsequently rerun against the final source, and the final full benchmarks/mutations passed. The browser/native source used by their stages did not change after those stages. The Python stage used the updated research code. The consolidated script was not rerun from start to finish on a single frozen final snapshot. This is component-wise final evidence, not a fully locked end-to-end rerun. No external certification, whole-state-space proof, exhaustive mutation analysis, actual historical attestation or competitive superiority is claimed. The training gate guarantees only opening-position exclusion against the supplied corpus; it does not guarantee novel continuation positions. File alias protection is against accidental overwrite, not malicious concurrent filesystem changes. Repetition-aware parallel CLI search falls back to serial by design, as existing parallel workers lack history-aware splitting. No fresh playing-strength tournament was performed.

## Reproduction

Run in the archive root with Node 22+, Python/NumPy, coverage, Playwright/Chromium, C++23 compilers and LLVM tooling as appropriate:

```sh
npm test
npm run coverage
npm run mutation
sh verify_release.sh verification-output
node independent-repair8/corpus.js
python independent-repair8/oracle.py
python independent-repair8/certcheck.py
node benchmark.js
node benchmark_ultra.js
```

The final HTML requires no runtime dependencies beyond a browser with WebAssembly and Web Workers. The prior release is retained as rollback. This release's assurance verdict is PASS within observed test scope; PARTIAL for coverage across every metric; UNESTABLISHED for global competitive superiority and full-game mathematical optimality.
