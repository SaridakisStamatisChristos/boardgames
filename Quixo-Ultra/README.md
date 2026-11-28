# Quixo Ultra — Offline game and verified engines

## Current verification baseline (v1.0.5 lineage)

Open `Quixo-Ultra.html` in a browser to play offline. The project includes local play, an AI opponent, 132 verified Academy puzzles, position analysis Studio, and Tournament Lab. The standalone HTML is generated from the source with `python build.py`; verify exact reconstruction using `python build.py --check`.

The current production bundle retains its existing version identifier. This documentation refresh does not create a new tag or change production source.

### Verified evidence

The complete [CI run 46175861581](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46175861581), at head `d6efac98309658cc188d51f6f6cb12a5ae31967e`, passed all 13 jobs.

| Gate | Verified result |
| --- | --- |
| Core Node tests | 124/124 on Linux and Windows |
| Core coverage | 100% lines/functions; 98.30% branches |
| Integrated browser protocol | 99/99 scenarios |
| Curated UI mutants | 32/32 detected |
| Strict UI AST sample | 12/12 detected |
| Double-fault tests | 2/2 detected |
| Full fixed UI AST inventory | 835/844 detected (98.93% raw), nine survivors, zero other outcomes |
| Prior-detection regression | Zero lost detections |
| Finite equivalence-support lemmas | 262,303 checks passed |
| Native browser matrix | Chromium, Firefox and WebKit passed |
| Memory checks | Renderer heap and Linux process-tree PSS bounded checks passed |

The nine surviving UI mutations are individually documented analytical equivalence candidates in [the round-5 review](repair-ui-verification-round5.md), not automatically excluded or machine-certified whole-program equivalences. The raw mutation score includes all 844 candidates. The verified historical status ledger `evidence/ui-inventory-round5-baseline.json` retains all 844 IDs and all nine survivors. The full-campaign regression gate protects the 835 detected IDs against regression on the identical source, bundle and mutation generator.

The original 838-candidate core mutation campaign is separate: 811 detected, 27 historically analytically classified equivalent. `verify_inherited_mutation.py` validates that archived evidence and the unchanged measured current core modules; it is not a new execution of the 838 mutants on the current UI bundle. Bounded memory and browser tests do not establish unlimited leak freedom or universal correctness.

### Final survivor audit (verified on merged PR #33)

The complete [recovery run 46180433755](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46180433755) at `64ad2cffd15e25e81a5f06afbf7cad5a28f6cd07` repeated all 844 UI AST candidates, passed all 13 jobs, and preserved all 835 detected IDs with no gains or losses. The [formal follow-up run 46185241943](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46185241943) at `6064169b0c6ffb3d6af894508f4f37052928f8e9` passed all four active jobs, including the new source-bound model and exact-mutant Chromium replay; the opt-in full inventory was skipped on that follow-up.

| Survivor | Disposition |
| --- | --- |
| app-54 | Legal-column endpoint predicate proof |
| app-70 | Normal synchronous initialization dataflow proof; 3 matching browser observations |
| app-78 | Positive odd post-defender horizon invariant; 22 matching browser observations |
| studio-ui-10 | Final navigation equivalence; 9 matching browser observations; two actual DOM mutation-record counterexamples |
| studio-ui-181, studio-ui-253 | Valid-board terminal/no-legal-moves predicate proof |
| studio-ui-209 | Edit/selection invariant; 9 matching browser observations; no cost-equivalence claim |
| tournament-ui-76 | Validated integer parity proof |
| tournament-ui-124 | Validated progress range implication proof |

The checker explored 106 reachable abstract state pairs, 3,094 transitions, and nine navigation combinations. All 43 selected event-boundary browser observations matched. Native Chromium distinguished Studio-to-Game and Studio-to-Tournament intermediate hidden-attribute records; the stronger all-observations claim is refuted. No adjusted mutation score is asserted. Eight scoped proofs are not unconditional whole-program equivalences; all nine survivors remain in the raw denominator. See [the full survivor review](repair-ui-survivor-model.md) for proof premises and correspondence limits.

The source-bound checker deliberately rejects source drift. Review the proof obligations before rebinding it after a production change; never replace the hashes simply to obtain a green check. These checks complement rather than replace the source-bound mutation regression gate.

### Verification commands

Use Node 22.16.0, TypeScript 5.8.3, Python 3.13 and Playwright 1.57.0. Install the required browser executables on a supported platform. Browser CI uses Ubuntu 24.04; core CI also runs Windows.

```sh
python build.py --check
python verify_release.py --mutations
python verify_inherited_mutation.py
python bounded_process_test.py
python browser_regression.py
python ui_edge_context_test.py
python ui_protocol_test.py --output evidence/ui-protocol-final.json
python ui_double_fault.py
python ui_mutation.py
python ui_ast_snapshot_test.py
python ui_ast_regression_test.py
node ui_equivalence_lemmas.js
node ui_survivor_model.js
python ui_survivor_browser.py
python ui_ast_mutation.py --per-file 4 --strict
python browser_heap_test.py
python browser_process_test.py
```

The full UI AST campaign is opt-in via the `quixo-full-ui-ast` pull request label or workflow dispatch input `full_ui_ast=true`. Each of eight shards can also be executed with `python ui_ast_mutation.py --all --shard 0/8 --output evidence/ui-inventory-0.json` (replace the shard index for shards 1–7). CI reconciles every ID and compares it against the source-bound baseline. The native browser matrix can be enforced with `QUIXO_REQUIRE_ALL_BROWSERS=1` when running `python browser_matrix_test.py`.

Read [round 4](repair-ui-verification-round4.md) and [round 5](repair-ui-verification-round5.md) for the latest detailed test and evidence scopes. The verified baseline above is tied to the cited CI head; any successor commit needs its own checks.

## Historical development notes (v1.0.5 before extended UI verification)

The following original release notes are preserved as historical evidence, not current gate status.


Five regression-reproduced defects were repaired in the Studio and Tournament controllers: false proof metadata, wrong color-pair progress order, silent-worker indefinite pending, inconsistent timing metrics, and an empty final game list when the worker emitted a valid result without progress. Additional validation rejects over-budget tactical results. The tournament watchdog now cancels after five minutes without a completed-game progress event (including a tactics run with no intermediate events); it renews on valid progress and is cleared on cancellation/completion. Long legitimate searches may need smaller batches. The final tournament game list is rebuilt from the validated report. All eight computational/visual modules and the puzzle dataset are unchanged.

### Historical evidence
- 124/124 core Node tests passed; all eight individual branch coverage gates passed; aggregate 98.30% branch, 100% line/function coverage. `evidence/v105-core.log` contains the first invocation, whose historical mutation gate then failed correctly on changed controller hashes.
- 12/12 deterministic browser protocol scenarios passed on the final build (`evidence/ui-protocol-final.json`). All nine prior Chromium suites passed before the final list repair (`evidence/v105-browser.log`); four relevant suites were rerun successfully after the repair (`evidence/v105-final-targeted-browser.log`).
- 27/30 curated controller mutants detected by explicit assertions; three survive, all involving overlapping closed/epoch guards. Both separate double-guard fault injections were detected. This demonstrates redundancy in the exercised scenarios, not a proof of equivalence or complete controller mutation coverage.
- Prior 838-candidate historical evidence was validated in an isolated snapshot using the original pinned controller inputs (`verify_inherited_mutation.py`). The original gate and hashes were not edited. This does not constitute a fresh 838-mutant execution on the revised application.
- Linux process tree test passed; Windows execution unavailable. Chromium gameplay smoke passed; actual file/HTTP navigation remains blocked by administrator policy. Firefox/WebKit executables unavailable. Matrix evidence: `evidence/v105-matrix.log` (before final UI repair). Native storage and cross-browser certification remain open.

### Historical verification commands
`python verify_v105.py --browser --ui-mutations` runs current core, historical provenance, protocol, double-fault and browser checks. `python browser_matrix_test.py` reports individual platform statuses; use `QUIXO_REQUIRE_ALL_BROWSERS=1` to enforce strict matrix success. Install Playwright browsers on a supported local machine first. The historical `--expanded-closure` flag by itself is expected to reject the changed current controllers; use `verify_inherited_mutation.py` for that historical evidence.

## Historical development notes (v1.0.4 and earlier)

# Quixo Ultra v1.0.3 — Fixed mutation campaign closure

Open `Quixo-Ultra.html` for offline play. The game logic, eight production modules, UI JavaScript, and 132 verified puzzles are unchanged from v1.0.2. The HTML footer identifies this test-hardening release.

## Mutation closure

- Original 128 AST mutants retained, out of 838 eligible candidates: 119 killed (92.96875% raw), nine analytically equivalent under documented valid-input invariants, zero unresolved in this fixed campaign. Equivalence-adjusted detection is 119/119 (100%).
- Fresh full replay: 113 killed, nine survived, six outer-runner timeouts. All six timed-out mutations subsequently failed isolated assertion tests. A bounded VM module-initialization test treats an actual nonterminating startup as a contract violation; outer-runner timeouts are never counted as kills.
- All 15 previously non-equivalent survivors are newly detected by regression assertions, including the forced-loss bitboard witness; no search, rules, or evaluation semantics changed. The deterministic work-count tests are algorithm-policy regression contracts, not timings or claims of optimal play.
- 22/22 curated mutations rerun successfully. The frozen equivalence review and result evidence are tied to the exact original selection, production source, verification input hashes and captured evidence hashes. `python mutation_closure_gate.py` validates this specific dossier; `python verify_release.py --closed-mutations` also runs the current core release checks. `--strict-mutations` still demands raw kills for every selected mutant and does not exempt equivalents.
- New test files: `mutation-closure.test.js`, `mutation-startup.test.js`, `mutation-small-search.test.js`. The generic AST runner was hardened after the full replay to include bounded initialization probes and increased timeout margins; the complete closure evidence uses the actual full replay plus isolated retries, not a claim that the updated runner completed a second full campaign.

See `evidence/mutation-closure-report.md`, `mutation_equivalence.md`, and `evidence/closure-gate-results.json`. This closure covers the selected 128 mutants, not the entire space of 838 AST candidates, arbitrary higher-order mutants, or all possible faults. The equivalence arguments are manual domain proofs scoped to the frozen source, not a machine-checked proof system or independent external certification. Browser and native persistence limitations from v1.0.2 remain unchanged; no new cross-browser or heap certification is claimed.

To regenerate the fixed selection on Linux/macOS, run `QUIXO_MUTATION_MANIFEST=evidence/closure-fixed-manifest.json python automated_mutation.py` from this directory. On PowerShell, set `$env:QUIXO_MUTATION_MANIFEST="evidence/closure-fixed-manifest.json"` first. New run evidence goes to `evidence/automated-mutations.json`; frozen closure evidence is retained separately. The runner requires Node 22+ and Python 3; TypeScript parser is required only for generating new selections. Fresh results need their own equivalence/timeout adjudication if the source changes.

---

Historical v1.0.2 documentation follows (not current mutation status).

# Quixo Ultra v1.0.2 — six-pass verification release

Open `Quixo-Ultra.html` directly for offline play. The game, 132 puzzles and analysis/tournament functions are preserved. Tournament move metrics are now validated before aggregation. This is a verified local candidate, not full cross-browser certification.

## Verification summary

- 79/79 Node test groups; 9/9 Chromium regression suites; 22/22 curated mutations.
- 100% line/function and 98.13% aggregate branch coverage across eight named modules; every module exceeds 95% branches. UI controllers are outside the coverage scope.
- AST campaign: 104/128 killed, 24 survivors (14 of those distinguishable by separate behavior probe). Raw score 81.25%, no blanket equivalence exemption.
- CDP post-GC renderer heap: +41,036 bytes over 180 real-worker cancellation cycles, no outstanding object URLs, unchanged DOM and listener counts.
- Firefox/WebKit unavailable in the execution environment; actual file/HTTP navigation blocked by policy, so native-storage verification remains open.

Full evidence and exact limitations: `evidence/verification-report.md`. Historical v0.9–v1.0.1 documentation below is preserved as historical, not current gate status.

## Run the gates locally (Windows or Linux)

Node 22+, Python 3. For the browser and AST lanes install test-only dependencies:

```text
python -m pip install playwright
python -m playwright install chromium firefox webkit
npm install --no-save typescript
```

```text
python verify_release.py
python verify_release.py --mutations --browser --heap
python browser_matrix_test.py
python automated_mutation.py
python survivor_probe.py
```

To require all browsers AND real storage on both file/HTTP origins including persistent-profile restart, run `python verify_release.py --matrix`. To demand all sampled AST mutants be killed, add `--strict-mutations` (currently expected to fail on survivors; no false certification). `--automated-mutations` reports outcomes without treating surviving candidates as equivalent. Full browser regression on alternate engines: PowerShell `$env:QUIXO_BROWSER="firefox"; python browser_regression.py`, or bash `QUIXO_BROWSER=webkit python browser_regression.py`. For native storage tests, use a browser profile where ordinary file and loopback HTTP navigation is permitted. Browser file-origin localStorage support may vary by browser.

---

## Historical documentation

# Quixo Ultra v0.9.0

An independent offline browser implementation of the classic two-player 5×5 Quixo game. Not affiliated with Gigamic. No assets, accounts, API keys, package installation or server required to play.

## Play
Open `Quixo-Ultra.html` in Chrome, Edge or Firefox. Alternatively, keep `index.html`, `style.css`, `engine.js`, `bitboard.js`, `advanced.js`, `tactical.js`, `puzzles.js`, `academy.js`, `visual.js`, `app.js`, `studio.js`, `studio-ui.js`, `tournament.js` and `tournament-ui.js` in the same folder and open `index.html`.

Choose a blank or friendly outer cube, then one of the highlighted insertion arrows. The engine moves the affected row/column segment and advances the turn automatically. The opponent wins if their line is formed by your move, including simultaneous lines. Choose local two-player or computer mode, and difficulty. Undo returns to the previous human decision against AI; in local mode it reverses one ply.

## Source
- `engine.js`: independent deterministic rules and bounded iterative-deepening negamax/alpha-beta AI with move ordering and duplicate successor elimination.
- `app.js`: interaction, state, move history, undo, hints and opponent settings.
- `index.html`, `style.css`: responsive interface.
- `build.py`: rebuilds the portable single HTML file (`python build.py`).
- `engine.test.js`: Node built-in test runner, including independent reference implementation and seeded differential checks.
- `browser_test.py`: Chromium Playwright integration smoke test of bundled page, requires Python Playwright and Chromium (adjust binary path for your system).

## Verification
`node --test engine.test.js` — nine passing test groups, including 100 simulated games with every legal transition compared to an independent implementation. `python browser_test.py` — passing in headless Chromium with bundled markup loaded via set_content (sandbox policy blocks file URLs). No claims about exhaustive 5×5 state-space verification or perfect AI play. The AI uses a finite search and may miss tactics. AI and hint calculations normally run in cancellable Web Workers; browsers blocking Blob workers fall back to synchronous search. No four-player teams or game save/resume. Animated slides were added in v0.7.0. Repetition is not assigned an artificial draw rule.

Rules reference: https://en.gigamic.com/modern-classics/105-quixo.html and https://ultraboardgames.com/quixo/game-rules.php

## Repair pass v0.1.1
- Reproduced keyboard focus loss after selection (`document.activeElement` became BODY); now keyboard selection focuses an eligible insertion arrow and committed moves focus an eligible cube.
- Reproduced synchronous AI computation blocking the main thread (approximately 124 ms for one sampled hard-mode position in Chromium). AI and hints now use the same engine in a cancellable worker; reset, undo, mode/side switches and AI difficulty changes invalidate old work. Workers, timers and object URLs are disposed.
- Hints identify the precise insertion arrow, including corner orientation.
- Added `browser_adversarial_test.py` covering real worker completion, injected stale results, failure fallback, keyboard interaction and hints. Added a depth-1/2 unpruned minimax oracle (16 seeded positions) and worker engine parity test.
- First adversarial test run failed due to Playwright treating an assigned class as a callable; fixed the test harness and reran. No exhaustive 5×5 solution or cross-browser certification is claimed.


## v0.2.0 — Tactical engine and Puzzle Academy
Choose **Puzzle Academy** in the opponent selector. Twelve reachable, symmetry-deduplicated positions are included: six wins in one ply, six forced wins in three plies (your move, opponent response, your final move). Both X and O appear as attackers. Each starting position has exactly one winning first legal action within its horizon; different actions leading to the same board are counted separately for uniqueness. Every possible defense is covered by the proof. A failed attempt can be undone or retried; the defense plays a refuting move if one exists within the horizon, otherwise chooses a longest-delay move. Hints are exact in puzzle mode; normal play still uses the heuristic AI.

### New source and reproducibility
- `tactical.js`: fixed-attacker AND/OR search; attacker minimizes worst-case win distance, defender maximizes it or refutes. Duplicate successor elimination and exact-depth memoization preserve the bounded result. `analyze(board, turn, attacker, {plies, budget})` returns `proven`, `disproven` (within the specified horizon only), or `unknown` (budget exhausted). Budget counts newly visited recursive states, not every edge or root move. API accepts horizons 0–9; bundled puzzles use 1 and 3. No claim of unbounded game solving. Terminal simultaneous lines are interpreted using the previous mover, inferred as the opposite of the supplied side to move.
- `generate-puzzles.js`: deterministic legal random playouts (seed 20261128), exact uniqueness filtering, eight board symmetries and color normalization. Run `node generate-puzzles.js` to rebuild `puzzles.js` (12 puzzles from 93 games). Each record includes a full legal trace from the empty board.
- `tactical.test.js`: independent splice-based move generator, terminal oracle and exhaustive unpruned proof search; checks all first actions of every puzzle, 192 symmetry/color transformations, all legal defenses of the six three-ply puzzles, 160 sampled position/attacker comparisons at depths 1–3, budget and invalid-input handling.
- `browser_puzzle_test.py`: correct/incorrect attempts, every puzzle, exact hints, automatic defense, undo, reset, navigation and mode switching.

### Run all checks
```sh
node generate-puzzles.js
python build.py
node --test engine.test.js tactical.test.js
python browser_test.py
python browser_adversarial_test.py
python browser_puzzle_test.py
```
All 14 Node test groups and all three Chromium suites passed. Direct file URL navigation was blocked by the test environment's administrator policy, so the bundled HTML was loaded via Playwright `set_content`. Firefox, Edge and real mobile-device testing are still outstanding. Puzzle search runs synchronously for the small bundled horizons; larger interactive horizons should use cancellable workers. No external dependencies for gameplay, no GitHub modifications. No persistent progress or puzzle editor yet.


## v0.3.0 — Bitboard search backend
The interactive board keeps the original array rules engine for public state transitions. Both heuristic AI (including its worker and synchronous fallback) and tactical search now use `bitboard.js`. `engine.js` and `tactical-reference.js` retain the v0.2.0 array implementations as reference oracles. No gameplay, search-depth, node-budget, puzzle, tie-breaking or evaluation-weight changes were intended.

- Two disjoint unsigned 25-bit masks represent X and O. A neutral cube is implicit. Each of the 44 geometric pushes has precomputed source, preservation and insertion masks plus signed shift distance. The kernel shifts both masks and inserts the mover's symbol. No 25-cell arrays are allocated inside the search; temporary pairs and child records still allocate.
- Win checks use 12 masks with opponent priority. Popcount evaluates open lines. State key `x + o * 2^25` is injective for masks in `[0, 2^25)` and exactly representable in JavaScript (less than 2^50). Tactical memo tables partition by player and remaining horizon. No new AI transposition table yet.
- `bitboard.test.js`: 9,825 reachable states from 200 games, 275,607 complete legal transition comparisons, 2,000 additional arbitrary ternary boards checked for both players, 30,000 sampled key checks, 192 complete AI result comparisons, 360 tactical result comparisons including budgets and both attacker roles, invalid input and worker parity. First strict parity run found signed negative zero for O evaluations on balanced boards; normalized zero and reran all checks. No change to underlying numeric ordering.
- Existing independent splice-based rules and exhaustive tactical tests still run. All 21 Node test groups and three Chromium suites passed. Regenerating the 12-puzzle catalog gave byte-identical SHA-256. Chromium tests use `set_content` as previously, not direct file URL navigation.

### Benchmark
`node benchmark.js` compares identical positions, depths, budgets, evaluation, node counts and complete outputs before and during timing. Five alternating timed rounds after warmup, median wall-clock milliseconds, Node v22.16.0 in the current container. No external engine comparisons. `benchmark-results.jsonl` contains every sample. These timings are workload- and machine-specific, not a general speed guarantee.

| Workload | Positions | Nodes | Array median | Bitboard median | Speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| AI depth 4, 12,000 nodes max | 32 | 107,445 | 703.10 ms | 165.11 ms | 4.26x |
| Tactical horizon 4, 30,000 nodes max | 12 | 13,208 | 33.19 ms | 3.40 ms | 9.77x |

### Current verification commands
```sh
node generate-puzzles.js
python build.py
node --test engine.test.js tactical.test.js bitboard.test.js
node benchmark.js
python browser_test.py
python browser_adversarial_test.py
python browser_puzzle_test.py
```

Limits: bounded solver, not a complete solution of the game; no AI strength or SOTA claim; no full state-space enumeration; no cross-browser certification. The bitboard raw kernels assume validated masks and precomputed move records. GitHub unchanged. Next: bound-aware AI transposition table, search enhancements and independent strength tests.

## v0.4.0 — Advanced AI search
`advanced.js` is now the default computer and hint search backend, including the cancellable worker and fallback. The prior bitboard AI is retained unchanged for comparisons. The tactical engine and existing 12 puzzles are unchanged.

- Bounded transposition table (default 32,768 entries, maximum configurable 262,144; FIFO capacity eviction and depth-preferred replacement). Exact, lower and upper bounds are distinguished; score reuse requires the same remaining depth, while other entries may guide move ordering. Mate scores are normalized relative to the stored position and decoded for the current root ply. Cache ownership is per search job, never shared across games.
- D4 canonicalization uses eight rotations/reflections and exact side-to-move-relative 50-bit keys; stored move coordinates are transformed back to the current orientation. No probabilistic hash collisions. Symmetry can be disabled independently.
- Principal variation search (null-window search with full-window re-search when required), killer moves and bounded history ordering. Iterative deepening retains only fully completed root iterations (or legal heuristic fallback when no iteration finishes). Node counts include cache probes; terminal children are evaluated directly as in the previous engine. No selective tactical extensions or new evaluation weights, and no principal-variation display yet.
- `advanced.test.js`: 72 independent unpruned minimax comparisons (score and selected action), 216 v0.3 depth/score comparisons across cache, PVS, symmetry and ordering ablations, 1,920 canonical-key invariants, budget/input/terminal/determinism checks, worker code parity. All 26 engine test groups and all three Chromium suites passed. Direct file navigation remains unverified in this sandbox; tests use bundled HTML via `set_content`.
- `benchmark-advanced.js`: five alternating timed rounds, 32 identical seeded positions, same evaluation and completed depth; 1,000,000 node limit. Baseline signed negative zero exposed by depth-5 benchmark was normalized only in score comparison, not changed in the preserved baseline. Depth 4: 107,445 vs 111,656 nodes, 159.93 vs 159.96 ms (essentially tied). Depth 5: 753,204 vs 547,899 nodes (27.3% fewer), 748.74 vs 640.14 ms (1.17x). These are local workload-specific results.
- Exploratory paired equal-node tournament: eight openings, both color assignments, 2,500 nodes and maximum depth six per turn, 80-ply cap. Four wins each and eight capped games (not rules-defined draws). Six of the sixteen games were immediate wins; no demonstrated playing-strength advantage, and the sample is too small to estimate Elo. A larger held-out, nontrivial opening set and matched wall-time comparison remain necessary. No SOTA claim.

```sh
python build.py
node --test engine.test.js tactical.test.js bitboard.test.js advanced.test.js
node benchmark-advanced.js
python browser_test.py
python browser_adversarial_test.py
python browser_puzzle_test.py
```
See `test-results.txt`, `browser-results.txt`, and `advanced-benchmark-results.jsonl`. The benchmark-results.jsonl file is historical v0.3 evidence. Next roadmap milestone: scalable puzzle generation and difficulty classification. GitHub unchanged.

## v0.5.0 — QuixoForge and Puzzle Academy expansion
The original rules, bitboard, heuristic AI, advanced AI and tactical proof engines are byte-identical to v0.4.0. The historical 12-puzzle fixture is retained in `puzzles-legacy.js` for unchanged benchmark/test inputs; the game uses the expanded `puzzles.js`. Original IDs and positions are retained. The standalone build is still entirely offline.

- 132 unique, reachable tactical puzzles: 60 Foundation (win in one move / 1 ply), 60 Intermediate (win in two moves / 3 plies), 12 Advanced (win in three moves / 5 plies). Difficulty tiers are based on exact shortest forced-win horizon, not empirical human difficulty. Every puzzle has exactly one winning first action within its horizon; subsequent winning actions need not be unique. Every legal first action is checked, and the legal trace from an empty board is included.
- `generate-puzzles.js`: deterministic xorshift32 stream (seed 20261128), 569 legal random games, 13,888 proof calls during generation, no budget-exhausted candidates in this run. D4 board symmetry plus side-to-move color normalization avoids duplicates. Targets are explicit constants at the top of the generator; generation fails rather than publishing an incomplete catalog. Output is written via temporary file and rename. Repeated generation produced an identical SHA-256 (`catalog.sha256`, `reproducibility.txt`). This is a sampled catalog, not a census.
- `academy.js`: stable content-based puzzle keys, versioned JSON progress, idempotent solved marking, tolerant parsing, merge of previously stored keys on save, and session-only fallback on storage denial or write failure. No personal data, server, or external dependencies. Completion counts solved positions even when hints were used; undo/retry does not erase earned completion. No concurrent-tab transactional guarantee. Browser localStorage persistence depends on browser/origin/file policy; moving the standalone file may change its storage origin.
- UI: three difficulty filters, solved checkmarks, aggregate progress meter, next puzzle and next unsolved within the selected filter. Original puzzle IDs remain stable, and the All view uses generation order. Five-ply proof search remains synchronous, capped at 150,000 visited recursive states per call. This run's maximum root proof was 55,528 nodes; maximum first-defense proof was 24,770 nodes. No general latency guarantee on slower devices.
- `academy.test.js`: every catalog entry replayed and compared against the retained array solver (all first-move distances); shortest horizon, uniqueness, preserved IDs, 2,112 symmetry/color invariants, 1,429 legal responses to winning first moves, all nonterminal first-action defense proofs, malformed/oversize storage, duplicate completion, sequential writer merge, and storage failure. Existing 26 test groups are retained with historical fixtures.

### Run current checks
```sh
node generate-puzzles.js
sha256sum -c catalog.sha256
python build.py
node --test engine.test.js tactical.test.js bitboard.test.js advanced.test.js academy.test.js
python browser_test.py
python browser_adversarial_test.py
python browser_puzzle_test.py
```
Browser sandbox policy rejects both file and HTTP(S) navigation, even intercepted localhost requests. Browser tests therefore use `set_content`; the Academy suite exercises serialized progress re-open using an injected localStorage-compatible stub, and separately tests the actual opaque-origin storage-denial fallback. Real durable localStorage behavior on a normal file or HTTP origin, Firefox/Edge and real mobile devices still require manual verification. Historical benchmark JSONL files are preserved as v0.3/v0.4 evidence, not remeasured performance claims. No GitHub modifications. Next milestone: v0.6.0 position editor and Analysis Studio.

Final run: 32/32 Node test groups passed; three Chromium suites passed (32 interactive puzzle scenarios including all 12 advanced and all 12 original challenges). The initial HTTP navigation failure is retained in `browser-initial-navigation-block.txt`; the passing suite uses the explicitly described storage stub. All 1,962 nonterminal first-action defense searches returned conclusive results within the normal UI budget. See `test-results.txt`, `browser-results.txt`, `generation-results.jsonl`, and `reproducibility.txt`.

## v0.6.0 — Analysis Studio
Select **Analysis Studio** above the game. Paint any of the 25 cells with X, O or blank and choose the side to move. Load a snapshot of the current game without altering it. Export/import text `QX1:<turn>:<25 ternary digits>` (turn 1=X, 2=O). Select Explore moves for legal insertion arrows, or click a ranked action to play it. Back restores the previous variation position. Edit operations establish a new variation root. Switching workspaces preserves the boards but cancels Studio analysis; the independent game may finish an in-flight computer move while hidden.

- `studio.js`: common-depth ranking, all legal root actions (including duplicate successors), exact finite-depth minimax scores under the existing heuristic evaluation and mate-distance convention, legal principal variation for each action. Alpha-beta pruning and duplicate successor elimination below the root. Iterative deepening commits an entire ranking or none; an incomplete deeper iteration never contaminates the previous completed ranking. UI search depth 1–5, 120,000 recursive node budget. Scores are in heuristic units, not probabilities or exact unbounded game values.
- Custom puzzle verification uses the existing exact bounded AND/OR engine at horizons 1, 3, 5, 7 or 9 plies with 150,000-node UI budget. Requires a unique winning first action at the shortest forced-win horizon, counts action identity rather than successor identity, refuses ambiguous/shorter/nonwinning/unknown/terminal positions. Exports `quixo-custom-v1` JSON through the text area. Import ignores supplied solution and reachability metadata; proof must be rerun. Edited positions are hypothetical; no legal-history certificate is fabricated. Custom puzzles are not automatically inserted into the built-in Academy or persisted. Existing 132-puzzle catalog and its reachability certificates are unchanged.
- Terminal positions use the opposite of the specified side to move as last mover, including simultaneous wins. Arbitrary positions need not be reachable. Ranking/proof calculations run in cancellable workers with generation guards and cleanup; blocked workers use bounded synchronous fallback. Fallback can briefly block interaction and cannot be interrupted once synchronous calculation starts.
- `studio-ui.js`: independent UI and state; the only game bridge returns a copy of the current board and side to move. Workspace switching does not reset the game. `tactical.js` only adds a named installer and worker-source export; proof algorithm unchanged. Rules, bitboard, advanced AI and catalog bytes unchanged from v0.5.0.
- `studio.test.js`: 1,023 root action score/PV checks against independent unpruned array minimax over 13 positions and depths 1–3, strict position codec, budget exhaustion and uniform-depth rollback, terminal handling, all 132 puzzle proof checks, forged metadata rejection, worker-source parity. 37 total Node test groups passed. Four Chromium suites passed. First studio browser run hit a Playwright evaluate harness error (class result invoked as function); wrapped assignments in an explicit function and reran all suites. Browser tests use set_content because navigation is restricted. Native storage and cross-browser certification remain open. No repository changes.

Reproduce: `python build.py`, `node --test *.test.js`, then `python browser_test.py`, `python browser_adversarial_test.py`, `python browser_puzzle_test.py`, `python browser_studio_test.py`.


## v0.7.0 — Visual Engine
- Main game and Academy: validated engine paths drive cube removal, insertion and physical segment slides through Web Animations. Logical move commits once before presentation; all board input is locked until the presentation finishes, and the next AI or puzzle-defense move waits for it. Undo/reset/mode changes cancel animation and pending continuations. Speed changes and resize settle the current animation; reduced-motion settings and unsupported animation APIs use immediate transitions. Winning puzzle progress is committed with the winning move, not delayed until animation completion.
- Optional hover/focus previews show the exact resulting changed segment without modifying game state. Wood-grain styling uses CSS only. Optional synthetic cube sound uses Web Audio, disabled by default; audio availability depends on browser policies.
- Analysis Studio retains immediate move transitions. No 3D rendering, recorded sounds or persistent visual settings.
- `visual.js` separates motion geometry and presentation lifecycle from rules. `visual.test.js` checks all 44 geometric push paths. `browser_visual_test.py` exercises real animations, preview, locks, interruption, AI scheduling, puzzle defense and committed progress, hidden workspace, reduced motion and sound toggle. First run had a test selector error (counted overlay rather than individual ghosts); corrected. Audio audibility not independently measured.
- 39/39 Node tests and five Chromium suites passed (the final combined browser command timed out after the four regression suites reported passing; the visual suite passed on a separate final run). Prior engine and catalog files verified byte-for-byte unchanged; see `preserved-engines.sha256`. Browser navigation/storage and cross-browser limitations from previous release still apply.

Reproduce: `python build.py`, `node --test *.test.js`, and run each of the five `browser_*test.py` files individually. Next milestone: v0.8.0 AI tournament and benchmarking laboratory.

## v0.8.0 — Tournament Laboratory

Open the Tournament Lab tab in either the standalone HTML or the modular site. Compete array, bitboard, advanced, or advanced with one of table/symmetry/PVS/ordering disabled. Run paired seeded games with swapped engine colors, fixed depth (one-million-node safety cap), fixed per-move node cap, or soft wall-clock targets. The time driver repeats searches with increasing node caps, uses a measured-cost forecast before launching another attempt, and records the sum of attempted nodes, elapsed time and overshoot. It is not a hard deadline or a strictly matched-time protocol; caps in this mode apply per attempt. Browser tournament workers are cancellable; when workers are unavailable the lab reports the failure rather than blocking the interface. Complete reports include opening move histories, every played action, scores, depths, nodes, timings, termination reason and final board. Unresolved move-limit or no-legal-move games are not official draws; half-point scoring is a reporting convention only. Elo is descriptive from this convention, omitted for all-unresolved or extreme scores. Paired bootstrap resamples whole opening pairs and is descriptive, not calibrated evidence with small samples. No claim of engine superiority.

CLI (Node 22):

```sh
node tournament-cli.js match '{"pairs":12,"budget":2500,"depth":5,"maxPlies":100}' report.json
node tournament-cli.js match '{"pairs":6,"mode":"time","ms":5,"budget":8192,"depth":5,"maxPlies":60}' time.json
node tournament-cli.js ablation '{"pairs":12,"depth":4}' ablation.json
node tournament-cli.js tactics '{"a":"advanced","budget":2500,"depth":5}' tactics.json
node --test *.test.js
python browser_tournament_test.py
```

Evidence: 47/47 engine tests; five Chromium suites passed (four prior and tournament); the visual suite did not complete before timeout and is not certified for this release. The first tournament browser test encountered a harness class-evaluation error, fixed before passing. Ten previous game/analysis/visual scripts and the puzzle catalog are byte-identical to v0.7.0. Fixed-node trial: 3 advanced wins, 4 bitboard wins, 17 unresolved. Soft-time exploratory trial: 4 advanced wins, 2 bitboard wins, 6 unresolved; actual elapsed time differed across lanes. Depth-4 ablation: 72 score/depth comparisons matched the array reference, one timing run per lane; no ordering was fastest in this sample but no production defaults were changed. Academy diagnostic: 125/132 correct unique first actions; the catalog is not held out. Benchmark reports are included as JSON, with separate summaries. Existing AI remains unchanged; no GitHub modifications.


## v0.9.0 — Adversarial verification and recovery

Three reproduced worker-protocol defects were repaired without modifying the computational engines: an illegal AI response stranded the game, malformed analysis results caused a page exception, and a null tournament message left controls disabled. Game and Studio now reject malformed responses, guard fallback against late replies, and use a 10-second watchdog to recover from silent workers. The synchronous fallback retains the existing bounded search options. Tournament rejects malformed progress or report messages and fails visibly without publishing a partial report. Tournament has no fixed watchdog because full matches may legitimately take much longer; cancellation remains available. The response checks are defensive consistency checks, not a proof of arbitrary worker-provided scores or a security boundary.

### New evidence and rerun commands

- `node --test *.test.js` — 53 passing test groups, including the complete prior suite. `audit.test.js` adds 4,096 arbitrary ternary positions, 109,236 independently computed transitions, 13,640 geometric symmetry transitions, 240 cache-configuration comparisons, and 1,772 exact tactical root-action comparisons using an independent unpruned coordinate oracle. Arbitrary boards test geometry, not game reachability.
- `node --test --experimental-test-coverage --test-coverage-include=engine.js --test-coverage-include=bitboard.js --test-coverage-include=advanced.js --test-coverage-include=tactical.js --test-coverage-include=studio.js --test-coverage-include=academy.js --test-coverage-include=tournament.js *.test.js` — seven-module scoped V8 coverage: 100.00% lines, 93.05% branches, 97.95% functions. Sources use compact formatting, so line coverage is weak evidence alone. Generated data, tests, reference-only code, DOM controllers, and the renderer are excluded from this metric. The 95% branch target is not met; no whole-application coverage claim.
- `python mutation-audit.py` — 22 curated single-edit source mutations, initially 21 killed and one survived (Academy version check). The old test used an empty solved list for the invalid version; it now verifies rejection of nonempty payloads with invalid versions. All 22 killed on rerun. Initial and final JSON evidence is included. This is a targeted mutation suite, not a full automated mutation score for the entire codebase.
- `node heldout.js` — fixed-seed, quota-bound protocol in `heldout-plan.md`; 252 games, 2,083 candidate positions, 40 canonical-distinct reachable puzzles not in Academy, 20 each at 1 and 3 plies, zero exhausted proofs. Every selected action/distance agreed with the independent array solver. Bitboard and advanced AI each solved 40/40 at depth cap 5 and 2,500 nodes. The benchmark is a fresh bounded diagnostic, not a strength superiority claim. No tuning on this set.
- `python browser_repair_test.py` — injected illegal/null/malformed responses, silent workers, tournament rejection, and 50 rapid-reset resource cycles; each worker and object URL released. These are lifecycle counters, not a heap-leak certification. The 10-second watchdog is shortened only in the injected test.
- `browser-final-results.txt` — independent bounded invocations of all seven Chromium suites. The previously timed-out visual suite was rerun independently and passed. Chromium's sandbox continues to block actual URL navigation (`ERR_BLOCKED_BY_ADMINISTRATOR`, including an intercepted synthetic HTTP origin), so real-origin storage persistence and file navigation remain unverified. Storage-stub, denied-storage, and loaded-HTML integration tests passed. Firefox/Safari/Edge are not certified.
- `preserved-engines.sha256` — historical hashes for the preserved rules, bitboard, advanced, tactical, Studio, Academy and puzzle data; verified in this release. Tournament and visual engines also remain byte-identical to v0.8.0. All historical benchmark reports remain evidence from their original milestones, not new performance measurements.

Remaining before stable-release certification: coverage gaps in branches and DOM UI, cross-browser and real-origin storage verification, full heap/long-session profiling, more extensive mutation operators, and larger playing-strength studies. The exact solver is bounded and does not solve all 5×5 Quixo. No repository was modified. `Quixo-Ultra.html` is rebuilt from the modular source using `python build.py`.

## v1.0.0 — Offline release, final integration and release gates

Gameplay, all 132 Academy puzzles, all search engines, the visual engine and DOM controllers are byte-for-byte unchanged from v0.9.0 (see `v1-preserved-source.sha256`). The release work adds stricter distribution checks, portable browser test launch and new verification, not a new game-rule or AI algorithm.

### Quick start
1. Extract the source archive anywhere, or use the standalone `Quixo-Ultra.html` directly.
2. Open `Quixo-Ultra.html` in a modern browser. No Node, Python, internet or server is needed to play.
3. For development, edit the modular sources and run `python build.py`. The `--check` option fails if the standalone file is stale. The builder rejects missing/duplicate/reordered scripts, unsafe inline closing tags and unexpected external script/stylesheet references.

### Verify locally
Requires Node.js 22+ and Python 3. Browser checks additionally need Python Playwright and a Chromium installation. On Windows use `py` in place of `python` if necessary.

```sh
python verify_release.py
python -m pip install playwright
python -m playwright install chromium
python verify_release.py --browser --mutations
```

The launcher uses Playwright's browser installation or a discoverable system Chromium. Set `QUIXO_CHROMIUM` to a custom executable if needed. Screenshots go in the local `screenshots` folder (override `QUIXO_SCREENSHOT_DIR`). The sandbox-disabled flag is opt-in via `QUIXO_NO_SANDBOX=1`; normal users should leave it unset. Every verification command fails on a nonzero subprocess exit or timeout; coverage thresholds apply to the seven listed core modules, and all 22 curated mutations must be killed when requested.

### Evidence and scope
- 59 Node test groups passed on the final enforced release gate; scoped V8 coverage 100% lines, 95.69% branches, 100% functions. Studio (94.00% branch) and Tournament (93.16%) remain below 95% individually. The earlier 57-test runs measured 95.12% and 94.99% branch coverage; the latter failed the enforced gate. Two additional deterministic test groups cover terminal child scoring, time-control stops, option boundaries and opening-space exhaustion. The final gate passed without lowering thresholds. This is aggregate seven-module coverage, not coverage of the entire application, renderer, or DOM controllers. Compact formatting also weakens interpretation of line coverage.
- 22/22 curated mutations killed on rerun. This is not exhaustive mutation analysis.
- Additional test cases exercise invalid options, exact tactical attacker/defender choices, terminal search, seeded opening generation, deterministic soft-time stop forecasting and tournament worker export parity. An initial fake-clock assertion expected one search when the supplied ticks legitimately permitted two; corrected the test clock and reran, without altering search behavior.
- `packaging_test.py`: exact bundle parity and five rejected malformed distribution variants.
- `browser_release_test.py`: 250 cancelled jobs in each of the three controllers (750 total), with exact resource ownership counters; ten real AI jobs then completed. These are lifecycle tests, not a full heap profile.
- `browser-final-results.txt` records all eight passing release browser invocations. `release-gate-results.txt` records the final passing 59-test coverage gate; `release-gate-initial-results.txt` preserves the earlier threshold failure. `native-navigation-results.txt` records the blocked direct navigation. Cross-browser and actual origin persistence remain uncertified; loaded HTML tests are not evidence of native localStorage reload. The AI remains heuristic outside exact bounded tactical proofs; no perfect-play, SOTA, or general strength superiority claim.

This is the v1.0.0 offline distribution, with documented verification scope; it is not a blanket production certification. Historical benchmark and puzzle reports are preserved, not reinterpreted as new measurements. GitHub has not been modified.

## v1.0.1 — Three post-release repair passes

1. **Engine and tournament contracts:** baseline reproductions in `repair-pass1-baseline.txt` show three failures: terminal starting positions were classified as unresolved; duplicate engine colors, invalid outcomes and incomplete game metadata could enter paired statistics; unsafe integer node budgets were accepted. The tournament now adjudicates terminal openings using the previous mover, requires valid color/outcome metadata, rejects duplicate colors, and calculates the paired interval only when a completed pair contains a resolved result. All three public AI backends reject unsafe integer budgets. Existing synthetic tournament fixtures now include explicit color and expect correct terminal outcomes. Normal legal move/search semantics are unchanged.
2. **Worker report integrity:** the first browser baseline reproduced acceptance of a plausible summary with null games. Tournament final reports now require matching configuration, replayable opening and game histories, consistent final boards, winners, reasons, lane assignments, node caps and recomputed summary; tactical reports are checked against the Academy catalog. Invalid progress reasons are refused before rendering. Studio rejects misordered rankings and nonterminal truncated principal variations. These checks do not prove worker-supplied heuristic scores or timing measurements. The targeted injection suite covers null records, corrupted final boards, malformed progress, valid reports, and misordered/truncated variations.
3. **Distribution and portability:** the baseline builder accepted an extra inline script, remote image and external CSS import. These cases are now rejected, alongside the five existing malformed distribution cases. The curated mutation runner explicitly uses UTF-8 rather than the system locale. The release verifier includes the ninth browser suite. The stricter bundler intentionally rejects embedded media and CSS URL references for this dependency-free distribution; any future asset feature requires an explicit builder extension.

### Final evidence
- `repair-engine-results.txt`: 62/62 Node test groups, 100% line and function coverage and 95.65% branch coverage across the same seven core modules, with all thresholds enforced. Individual Studio (94.00%) and Tournament (93.28%) branch coverage remain below 95%.
- `repair-mutation-results.txt` and `mutation-results.json`: 22/22 curated mutants killed. No new mutation operators were introduced.
- `repair-browser-part1.txt`, `repair-browser-part2.txt`, `repair-browser-part3.txt`: all nine Chromium suites passed with exit status zero, including 750 injected cancellations and ten subsequent real AI searches. Loaded HTML only; native file/HTTP navigation and localStorage persistence remain uncertified. Chromium was launched with the environment-specific no-sandbox option.
- `repair-pass3-results.txt`: deterministic bundle and eight malformed-source cases passed. The combined verification command timed out; its partial log is `repair-release-gate.txt`. The constituent checks were completed separately rather than treating the interrupted command as a pass.
- `repair-source-manifest.json`: prior/current hashes; tactical solver, Studio computational engine, Academy, puzzle catalog, visual engine and game UI unchanged. Original release and historical benchmarks remain preserved. No GitHub changes, no cross-browser or heap-leak certification, and no playing-strength claim. This is a local maintenance build, not independent certification.

## v1.0.4 — Full AST inventory closure

All 838 candidates from the existing eight-module generator were exercised: the original 128 fixed mutants and the 710 remaining candidates. 811 detected, 27 source-reviewed equivalent, zero unresolved within the declared campaign. Raw 96.78%, adjusted 100% conditional on equivalence arguments. Two bitwise equivalences checked across all 33,554,432 masks. The production JavaScript modules and 132 Academy puzzles remain unchanged. The new tests and timeout-process-tree cleanup are verification tooling only. The standalone footer identifies this release.

- `python verify_release.py --expanded-closure --mutations` — run core coverage, curated mutations, process cleanup regression and full recorded evidence gate.
- `python expanded_closure_gate.py` — validate evidence alone; not a new mutation campaign.
- `node expanded_equivalence_check.js` — finite popcount/geometry checks.
- `evidence/expanded-verification-report.md` — detailed methodology, results, replay commands and limitations.
- `expanded-equivalence.md` — 18 new equivalence arguments; prior nine in `mutation_equivalence.md`.

The initial expanded lane is baseline characterization, not independent mathematical proof. Browser controllers are outside the AST scope; native storage and cross-browser certification remain open. Original source-pinned evidence is preserved, including initial failures and runner revisions. Windows process-tree cleanup branch is implemented but not tested here.

Final controlled release run: 124/124 Node test groups passed; 100% line and function coverage, 98.30% aggregate branch coverage, every measured module above 95%; 22/22 curated mutations detected; both process cleanup tests passed; expanded evidence gate passed. See `evidence/expanded-final-release.txt`. Browser suites were not rerun in this verification-only release.
