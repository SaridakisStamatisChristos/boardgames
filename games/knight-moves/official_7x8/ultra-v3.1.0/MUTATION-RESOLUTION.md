# Knight Moves Ultra v3.0.20 — mutation-resolution campaign

## Decision and scope

Close the **unclassified backlog of the historical 1,212-mutant JavaScript core cohort** rather than endlessly add broad regression suites. The exact starting ledger is `evidence/campaign20/unresolved-mutations.json` (252 rows). Each mutation is replayed against the pinned historical v3.0.18 source in `evidence/campaign19/baseline-core/`, with file SHA-256, source span and original text verified. This is intentionally a test-laboratory supplement to v3.0.20, not a new game-engine release. The entire previous production source, standalone HTML, model files, native executable and WASM are unchanged.

Methods from Algorithm Foundry and Trillion Developer++ adversarial review/assurance were applied in the current execution context. The work did not invoke hosted independent agents. Historical detections from earlier campaigns were not all rerun. No claim is made of exhaustive mutation coverage for the entire current codebase.

## Executed directed campaigns

Four lanes use isolated Node VM contexts. Before any mutation result is accepted, the exact test group must pass on both the unmutated historical module set and the current v3.0.20 module set. The test-only source instrumentation is never embedded in the shipped HTML or modules. All lanes preserve mutation identity and emit one result per attempted mutant, with the failure message. The first lane attempts all 252; subsequent lanes target residuals. The final ledger deduplicates results by exact original index and checks their full source identity again.

| Lane | Attempted | Detected | Survived | Timeout | Purpose |
|---|---:|---:|---:|---:|---|
| `campaign21_directed.js` | 252 | 157 | 89 | 6 | Private arithmetic/rule and cache contracts; move-priority policy; input diagnostics; controlled MCTS leaf contracts |
| `campaign21_precision.js` | 71 | 52 | 19 | 0 | Precisely constructed invalid shapes, history cycles, deadlines, PV reconstruction and structurally bounded loops |
| `campaign21_final.js` | 18 | 18 | 0 | 0 | Execution traces of PVS windows and ply increments, stale-cache fault injection, MCTS terminal precedence, resource policy |
| `campaign21_fallback.js` | 6 | 6 | 0 | 0 | Global binding and clock fallbacks, goal-queue contract, missing-move PV fault injection |
| Unique additional detections | — | **233** | — | — | No earlier detections double-counted |

No infrastructure failures or invalid syntax were observed in the new lanes. All six timed-out mutations in the first lane were detected in the second lane by explicit operation-bound contracts, not by timeout classification. In particular, reversed loop conditions violate a finite upper bound on line-table construction; incorrect pass-route visitation exceeds the five friendly blocks; invalid feature-pair traversal indexes outside those blocks; and the MCTS budget mutation permits a simulation beyond its configured budget. These deterministic contracts expose hangs without relying on wall-clock flakiness.

Some detections establish internal engineering contracts rather than incorrect public game results: e.g. stable knight enumeration ordering, avoiding redundant packing, search priority formulas, PVS window selection, and terminal queue pruning. Stale PV entries and a negative native return code were explicitly fault-injected in disposable test contexts to verify defensive behavior. Those faults were not observed in normal production execution. Compatibility checks simulate missing `globalThis`/`performance` and a strict wrapper; they are not claims of support for an actual legacy browser. All calibration runs for the final test variants pass. During development, one Forge order fixture accidentally retained a previous history bonus and one alleged all-unsafe MCTS fixture had a safe move. Both harness mistakes were corrected before scoring; a genuinely all-unsafe full-board fixture replaced the latter. The logs contain final calibrated observations only.

## Why the final 19 cannot be treated as ordinary surviving defects

`campaign21_classify.py` records the exact identity, observations and scoped argument for every residual mutation. It also executes an exhaustive finite occupancy proof using a coordinate-based knight predicate independent of the JS move generator.

Let S be the four non-carrier blocks on one side. If none of these blocks can move, all knight destinations of every element of S must be occupied by blocks. Hence the occupied-square set must contain the union of S and their knight neighborhoods. There are exactly ten blocks total. Exhaustively enumerate all C(56,4) = 367,290 four-square subsets; the smallest required union has size 11. No valid placement of ten blocks can immobilize all four. This proof includes all square subsets, even ones that cannot arise from actual gameplay, so it is sufficient for all valid nonterminal positions. The proof script records the complete histogram and a minimum witness in `immobility-proof.json`.

| Residual category | Count | Argument |
|---|---:|---|
| Nonterminal empty move list unreachable | 5 | Finite occupancy lemma excludes immobilization after the terminal check. |
| Terminal vs. empty legal list predicate | 2 | For valid states, both predicates coincide. |
| Algebraic equivalence | 2 | Reversing unordered symmetric link counting preserves counts; multiplication vs. division by sign ±1 preserves the neural arithmetic. |
| Unused helper | 6 | The private Ultra `id` helper has one identifier occurrence and no callers or exports in the exact pinned module. |
| Equivalent terminal-safety fallback | 1 | A legal terminal child is a scoring win; with the guard removed, the empty opponent legal list also yields true. |
| Equivalent repetition handling | 3 | Fixed MCTS node path and base history imply a repeated nonterminal node cannot acquire children; early draw backup or the expand guard gives the same zero backup. |
| **Total classified, not killed** | **19** | Each argument is recorded individually in the ledger. |

Equivalences concern the stated valid-state, fixed-budget semantics. Extra operations can change elapsed time or the number of simulations completed by a binding time limit. The induction argument for MCTS assumes fixed history, deterministic simulation count, nonbinding deadline, and pure rule/model evaluation. These are scoped mathematical/semantic arguments, not an automatic general equivalence proof over arbitrary JS programs, hostile memory corruption or clock behavior. Dead code remains in the shipped source to avoid unnecessary production churn; removing it later would change the generated mutation population.

## Historical cohort accounting

- Starting historical population: 1,212 exact v3.0.18 syntactic core-engine mutations.
- Previously detected: 959.
- Newly detected: 233.
- Historical cumulative detected: 1,192.
- Remaining scoped classifications: 19.
- Historical syntax-invalid: 1 (not a kill).
- Unclassified historical mutations after this campaign: **0**.

The raw cumulative detection fraction is 1,192 / 1,212 ≈ 98.35%. Do not relabel the other 20 as kills and do not call this a fresh 100% whole-codebase mutation score. Earlier kills are historical, and additional modules/current source have their own unexplored mutation populations. The ledger contains exact per-module counts and the evidence lineage.

## Reproduction

From the extracted source directory, with Node.js 22+ and Python 3:

```sh
sh run_mutation_resolution.sh
```

The runner creates a new unique evidence directory under `evidence/`. Alternatively pass a new directory path as its only argument. It refuses to reuse an existing explicit path and the append-based lanes refuse existing result files, preventing old and new results from mixing. Each lane calibrates and emits raw evidence, then the classification script revalidates the entire ledger and exits nonzero if any case is still unclassified. The historical ledger and historical sources are required inputs, not regenerated against current code. Use the resulting directory's `resolution-summary.json`, `resolution-ledger.json`, and `immobility-proof.json` for audit. The original recorded run resides in `evidence/campaign21/`.

The current uninstrumented `npm run test:deep` passed, including the 693 board validation and 2,337 move validation cases. The new directed contracts also passed their v3.0.20 calibration. No fresh full browser/native/Python release verifier was required or represented as run in this test-only campaign; the original v3.0.20 release evidence is retained. No new playing-strength or performance-superiority claim is made. Full mutation verification of other modules, cross-platform testing, long-duration testing and formal implementation proofs remain separate objectives.

### Independent rerun of the packaged command

The complete four-lane command was rerun in a separate fresh output directory using the final runner. It exited 0. Both resolution summaries and the finite occupancy proof were byte-identical across the two campaigns. Every one of the 252 ledger statuses and scoped classifications was identical. Raw rerun evidence is preserved in `evidence/campaign21/reproduction/`. The source-identity audit compared all 1,972 files from the original v3.0.20 ZIP against the augmented source tree: no file was missing or modified.
