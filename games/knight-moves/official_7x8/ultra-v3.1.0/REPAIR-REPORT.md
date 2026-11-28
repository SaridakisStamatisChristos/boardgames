# Knight Moves Ultra v3.0.5 — fifth adversarial repair

## Scope and disposition

Repair-only release based on the exact v3.0.4 archive. No new opponent, evaluation weights, opening book, native kernel, WASM binary, or trained model was introduced. The nine opponents, two passing variants and five difficulty settings are preserved. This release is not a claim of optimal play, general superiority, or exhaustive verification.

## Five defect families

1. **Unsubstantiated tablebase outcomes (high, research correctness).** The v3.0.4 probe accepted an opening position labeled `win` and a single nonterminal child labeled `loss`, without any terminal witness. It returned the pass 3 -> 1 as a purported winning move. Local consistency is not sufficient to establish a least-fixed-point winning attractor. The repaired probe independently reconstructs the terminal-seeded attractor on the imported graph; omitted children remain unresolved. Draws require actual graph closure as well as a declared closed table. A claim that cannot be established is reported as `value: "unknown"`, `verified: false`, `move: null`; `claimedValue` preserves the supplied label for diagnosis. Derived contradictory labels are rejected. No tablebase label is certified merely because it supports another label. A genuine terminal winning witness and an exported partial retrograde table both pass the regression.

2. **Opening pseudoreplication in model promotion (high, experimental integrity).** Different seed values can produce the same opening, including symmetry-equivalent positions. In a reproducible 1,000-seed experiment (seeds 1 through 1,000, alternating geometries and initial turns), 83 openings duplicated an earlier canonical position. Seeds 1 and 29 with queen geometry and first player 0 are an explicit collision. The old gate accepted a fabricated 12-pair result including the collision. New duel records carry `first` and `opening`; the promotion gate checks the opening against the deterministic four-ply replay, checks agreement across the paired games, and rejects duplicate symmetry-canonical opening positions. Existing old-format promotion records must be regenerated to pass this stricter gate. Distinct openings do not establish statistical independence or competitive superiority.

3. **Symmetry leakage across training and holdout sets (medium, experimental integrity).** Exact trajectory deduplication previously missed horizontal reflections and 180-degree rotations with color swaps, even though the Python trainer uses reflection augmentation. The Python game-record validator and legacy JavaScript training/mining partitioner now deduplicate trajectories under the four rule-preserving symmetries before partitioning. The explicit Python holdout rejects symmetry-equivalent training trajectories. The exact-position opening book retains its existing semantics. All shipped datasets pass the independent rules audit; the combined 524-game dataset contains 524 distinct symmetry classes. This does not eliminate every form of statistical dependence, e.g. shared opening prefixes or transposed intermediate positions.

4. **Canonicalization lost after replay validation (medium, research reliability).** Legacy record validation previously accepted unsorted piece arrays but returned the original arrays. As a result, a valid imported record with reversed block order generated an opening book that could not be queried using the canonical starting position. The repaired validator returns canonical replayed states and normalized legal moves. Book generation from reordered records now matches the canonical source exactly. The baseline reproducer is preserved.

5. **Stale replies from reused browser worker (medium, gameplay reliability).** A callback generation counter protects obsolete handlers, but a reused worker's new handler previously could not distinguish a delayed message from an earlier request. Each request and reply now includes an explicit request identity. Old replies, even with currently legal moves, are ignored. Missing/invalid identity causes a recoverable pause. A mocked reused worker test sends stale completion and error messages to the current handler, then verifies that the genuine current reply is accepted. All nine real browser opponent profiles were tested afterward.

## Falsification campaign

- 500 deterministic random raw board samples, seed 157413; 397 valid nonterminal positions. Both rulesets, both players, synthetic repetition histories and native persistent-cache reuse. Classic, Forge and Ultra Native Exact returned equal scores on all 397 positions. These are valid raw positions, not a proof of reachability from the opening.
- 34 of those positions also checked against a separately implemented, non-pruning minimax recursion using the reference rules and evaluation, including the returned native move's value. All matched. Scores of JavaScript negative zero and positive zero were treated as the same mathematical value.
- Original nine opponents × two geometries: 18/18 browser configurations; eight browser test scripts passed (ten coverage captures including storage recovery cases). No unexpected network requests in offline integration.
- 93/93 Node tests passed under coverage instrumentation. Full depth-five comparison: 16/16 Ultra positions and 12/12 legacy positions, matching scores and requested depths. Native C++ source, native executable, WASM binary, three core JS engine modules, trained models, opening book all byte-identical to v3.0.4 (SHA-256 evidence included).
- Native AddressSanitizer and UndefinedBehaviorSanitizer: 302/302 input records and adversarial harness passed. The native kernel was not modified.
- Python independent game-record validation: five tests passed, including validation of the shipped game datasets and symmetric trajectory deduplication. Reflected holdout rejected before training; real one-epoch training succeeded; real one-round league completed, candidate correctly rejected for insufficient paired evidence, and an existing-output directory was rejected. The complete instrumented Python process-level harness timed out before finishing, so its constituent completed coverage data was combined with separate targeted tests; do not treat this as a full green end-to-end harness result.

## Coverage (fresh measured)

| Scope | Lines/statements | Functions | Branches / ranges |
|---|---:|---:|---:|
| JavaScript production modules | 99.67% | 97.78% | 92.32% branches |
| Native C++ kernel | 100% (64 physical lines) | 100% | 96.81% branches; 98.54% regions |
| Python production tools, combined partial process run + targeted tests | 99.10% | — | 97.27% branches |
| Browser inline UI script | 100% (42 physical nonblank lines) | — | 88.30% observed ranges |

JavaScript branches and browser execution ranges are below 95%. Compact source lines make line coverage less informative than branch coverage. No exhaustive non-happy-path guarantee is asserted. Fresh benchmarking of the unchanged exact engine: WASM 19.92x and native 17.38x relative to Forge JS on the 16-position corpus; these are environment-dependent timings, not improvements caused by the repair.

## Reproduction and limits

`npm run coverage`, `node --test test_repair5.js`, `python test_game_records.py`, `python test_repair5_browser.py`, `node benchmark_ultra.js`, `node benchmark.js`. `verify_release.sh` includes the new browser test, but the consolidated script has not been rerun end to end. Direct `file://` navigation remains blocked by the test environment; the exact HTML content was tested offline in Chromium. No new playing-strength tournament, exhaustive state-space solve, proof of general optimality or external engine comparison was conducted. The mathematical verification scope is finite imported tables under the no-repetition rule. A partial unresolved table is not a proof. Large tablebase resource limits were not stress-tested.

See `evidence/repair5-*` for fresh logs and previous evidence for historical measurements. Preserve version 3.0.4 as a reproducible baseline; use 3.0.5 for future validation and fresh research tournaments.
