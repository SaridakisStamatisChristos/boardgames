# Knight Moves Ultra v3.0.29 — standalone strategy game and research laboratory

**Play immediately:** open `KnightMoves.html` in a modern desktop browser (Chrome, Edge, Firefox or another browser supporting WebAssembly and Web Workers). No server, npm installation, API, model download, GPU or network is required for play. This single HTML includes the actual compiled WebAssembly and trained policy/value model. The rules remain those of Forge v2.0: 7 columns × 8 rows, five blocks and a sphere per side, knight moves for unoccupied blocks, straight-only or straight + exact 45° passing, opposing blockers, multi-pass routes with no repeated receiver, immediate victory on the far rank. Optional threefold repetition and no-legal-move loss are digital adjudication rules. No arbitrary-angle passing.

## Game controls

Choose game mode, player, difficulty, engine and pass geometry, then click **New match**. The rule geometry is fixed for that match; New match resets the board, history, active and idle workers, and selections. Click a block then its highlighted knight destination. Click the sphere and then any highlighted reachable friendly destination to commit the entire pass and hand over immediately. The game uses a shortest legal route, including indirect multi-pass routes. The shortest route is animated automatically, with no route modes or confirmation. The position and turn commit immediately; AI search is scheduled once the short animation completes. Reduced-motion preferences skip animation. A winning pass ends immediately. Committing a human move resumes normal turn handoff, even after import, review, or pause. Hints, pause/resume, board rotation, undo, historical replay and JSON import/export remain available. Match files from earlier compatible versions can still be imported. Existing saved engine selections are preserved; new installations default to Ultra Native Exact. Optional opening book is empirical, not a proof of best play. Optional pondering searches the current human position for up to 1.2 s, without moving the human pieces; if it finishes, the same native worker can reuse its search table on the next turn. Starting a new match or interrupting a worker safely discards its cache. Nonselective native repetition-aware searches reuse TT scores only when the complete ordered history prefix and exact search depth match. Turn history and automatic local storage are browser dependent; export important matches.

### Nine opponent profiles

| UI profile | Implementation | Recommendation |
|---|---|---|
| Ultra native exact | C++23/WASM; 64-bit masks, PVS, exact full-state TT, original evaluation | **Default**; best validated speed/strength improvement |
| Ultra tactical | Graph features, bounded immediate-threat extensions, aspiration windows | Competitive alternative; mixed comparative results |
| Ultra graph evaluation | Graph features, exact fixed-depth search, aspiration windows | Research comparison |
| Ultra incremental neural | Quantized sparse-board accumulator and graph heuristic, exact fixed-depth search | Experimental; not promoted |
| Ultra selective LMR | Tactical search plus late-move reductions and fail-high re-search | Experimental; selective scores are not proofs |
| Ultra policy/value MCTS | 48-hidden-unit policy/value network, PUCT, tactical one-turn shield | Experimental; values are estimates, not alpha-beta scores |
| Forge optimized | v2.0 JavaScript search with stricter input validation | Reference baseline |
| Forge neural hybrid | v2.0 12-feature hybrid | Reference experimental model |
| Classic v1.3 | Original JavaScript rules/search | Historical baseline |

Five original difficulty budgets (0.25, 0.8, 2.5, 6.5, 15 seconds) preserved. MCTS has a separate simulation ceiling per difficulty. Time budgets are checked cooperatively, not hard realtime guarantees. Native search returns the last completed depth (or a legal fallback) when interrupted; MCTS returns the most visited available move. Native exact scores at a specified depth use the original evaluation and legal immediate-win frontier. Tactical search uses a different horizon and evaluation; its reported depth is the nominal depth before extensions. Mate scores found by selective LMR or estimated by MCTS must not be interpreted as mathematical certificates. Search depth is individual turns.

## What's new in the native kernel

`native/engine.cpp` is a shared C++23 translation unit for a native Linux executable and freestanding WebAssembly. One 64-bit mask per side, precomputed knight masks and exact pass-interior masks, graph reachability via bit operations, small position copies, PVS with full-window re-search, iterative deepening, killer/history move ordering, packed transposition entries with complete state comparison, mate-distance normalization, optional aspiration windows, optional bounded threat extensions and LMR, and history-aware threefold adjudication. The TT has 262,144 slots, no false hits from hash collisions, and exact-depth score reuse. Cache epochs are invalidated on mode, graph weights, history-enabled/disabled transitions and context-pool exhaustion. History-aware native score reuse verifies the exact ordered history prefix and full board identity; identical boards with different histories cannot alias. A retained epoch is not a guarantee of a cache hit.

Graph evaluation adds route redundancy, lost connectivity on receiver removal, approximate empty-board knight distance to the far rank, forward receivers and potential interception squares. These are heuristic features, not exact minimum turns to victory. The neural mode uses a 225-input, 48-hidden-unit clipped-ReLU accumulator, quantized at scale 1024, updated/reverted for both perspectives on every native child transition; the output is blended with graph evaluation. The MCTS model uses the same trained hidden layer but factorized from/to/type policy logits and a floating-point value head; the final move distribution is normalized over legal candidates. This is NNUE-inspired and AlphaZero-inspired, not a claim of implementing the full Stockfish or AlphaZero architectures.

## Rebuild and run

- To play, no dependencies are required. Included native binary is Linux x86-64 only; the HTML is the portable deliverable.
- To run research scripts: Node.js 22+ (no npm dependencies). For training: Python 3 and NumPy. Browser integration test additionally requires Python Playwright and Chromium.
- To rebuild the native and WebAssembly binaries: GNU C++ or compatible Clang with C++23 support, and Clang with wasm32 target and wasm-ld. On Windows use WSL or a compatible Clang toolchain. The WASM kernel needs no WASI sysroot, Emscripten or runtime library.

```sh
npm test
node build.js
# Rebuild from source and current board model:
python native/model_header.py
sh native/build.sh
node build.js
# Benchmarks and browser tests:
node benchmark_ultra.js
python test_ultra_browser.py
python test_repair_browser.py
python test_v3021_browser.py
```

The native executable consumes whitespace-separated batches: five white positions, five black positions, white sphere, black sphere, turn (0/1), geometry (0 straight / 1 queen), depth, milliseconds, node cap, mode (0 exact, 1 graph, 2 tactical, 3 selective, 4 neural). Each line outputs a JSON array with return code, move encoding, score, depth, nodes, hits, cutoffs, stopped, extensions, re-searches, PV length, PV move encodings and elapsed ms. Move encoding `from*64+to+(4096 if pass)`. Pass paths are reconstructed and verified by the reference rules in the WASM adapter. Direct native batch CLI does not expose history/cache setup; the WASM API does.

## Research commands

```sh
# Search with any of native, strategic, tactical, selective, nnue, mcts, forge, hybrid
node ultra_cli.js search native 12 6500
node ultra_cli.js search tactical 8 2500 evidence/tactical-position.json
# Independent exact root splitting (native modes 0,1,4), returns incomplete if timed out
node ultra_cli.js parallel 6 30000 8
# Fixed-depth paired tournaments and equal-time matches
node research.js duel 40 4 2000000 comparison.json tactical native
node ultra_cli.js timed-duel native forge 20 100 2100000 timed.json
# Generate strong classical training games, deterministic opening seeds
node research.js generate 1000 4 2200000 new-games.json native tactical
# Graph heuristic tuning with held-out comparison (does not change defaults)
node ultra_cli.js tune-graph 10 24 3 tuned.json
# Train a sparse board policy/value network with per-game splits and validation selection
python train_policy.py new-games.json 20 --output candidate.json --report training.json
# Generate MCTS visit targets with an arbitrary trained model and compare against another
node league.js generate policy-model.json 100 256 2300000 mcts-games.json
node league.js compare candidate.json policy-model.json 40 256 2400000 gate.json
# Run iterative local self-play and candidate promotion in a NEW output directory
python run_league.py --rounds 3 --games 128 --pairs 40 --simulations 256 --epochs 20 --out my-league
# Explicitly rebuild an accepted model, after checking evidence (distributed model is not auto-overwritten):
# cp my-league/champion.json policy-model.json
# python native/model_header.py && sh native/build.sh && node build.js
# Generate opening book or immediate tactical puzzles
node ultra_cli.js book new-games.json 2 book.json
node research.js puzzles new-games.json 250 puzzles.json
# Proof-number solving and certificate verification
node ultra_cli.js pns 7 100000 evidence/tactical-position.json proof.json
node ultra_cli.js verify proof.json
# Reversible raw combinatorial indexing and canonical symmetry key
node ultra_cli.js index
node ultra_cli.js unrank 123456789
# Existing v2.0 lab/retrograde/partial tablebase tools are retained:
node cli.js help
```

`research.js` keeps paired opening seeds and per-agent depth settings. Search deadlines in deterministic fixed-depth/simulation experiments are treated as errors unless a decisive mate score has already been found. Time-limited matches explicitly use completed-depth results. Threefold repetition adjudication prevents endless cycles. From v3.0.2 onward, all research searches receive the actual match history, matching adjudication; archived v3.0 tournaments did not use history in lookahead. Those historical performance and strength results must not be presented as fresh v3.0.2 measurements. MCTS-generated training games include policy visit counts. `train_policy.py` trains on outcome targets and optionally sparse depth-four teacher scores, using reflection augmentation and factorized policy targets from visits where supplied; whole games are separated before training and validation. `run_league.py` accumulates replay, trains candidate networks, competes against the current champion on disjoint opening seeds, and promotes within the run directory only if the paired gate passes. It uses no external services and never changes the shipped files automatically. A tiny end-to-end campaign has been executed; no full-scale league or continuous background service is implied.

## Verification and evidence

All archived v2.0 evidence is preserved. New evidence is in `evidence/`:

| File | Meaning |
|---|---|
| `ultra-benchmark.json` | 16 reachable positions, fixed depth 5, exact scores matched JS/WASM/native; median of 3 JS/WASM runs, one native batch |
| `ultra-timed-duels.json` | Paired 25 ms per move matches; depth and elapsed times logged |
| `ultra-duels-initial.json`, `ultra-duels-final.json` | Fixed-depth profile competitions, including negative neural outcomes |
| `ultra-master.json` | Native Master opening searches, both rule variants |
| `ultra-all-tests.txt`, `ultra-browser.txt`, `native-sanitizer.txt` | 55 automated suites; offline browser integration; ASan/UBSan batch |
| `ultra-games.json`, `mcts-games.json`, `combined-games.json`, `policy-holdout.json` | New games, MCTS visit targets, combined replay with teacher labels, disjoint held-out games |
| `policy-training.json`, `policy-training-log.txt` | Full-board model and game-level validation checkpoint/test evidence |
| `policy-league-compare.json`, `league-smoke*.{txt,json}` | New versus initial MCTS model and executed promotion workflow |
| `graph-tuning.json` | Candidate graph weights and held-out rejection evidence |
| `ultra-puzzles.json`, `ultra-puzzle-proofs.json`, `ultra-opening-pns.json` | 250 verified immediate tactical puzzles, 20 proof certificates, bounded opening result unknown |

### Archived v3.0 measured results (not fresh v3.0.2 measurements)

- Fixed-depth equal-evaluation corpus: Forge JS 1515.38 ms; WASM 80.81 ms; native batch 77.44 ms, respectively 18.75× and 19.57× relative to v2.0. All 16 scores and completed depths matched. Native timings are one batch, not three-run medians.
- Equal 25 ms per move: Ultra exact versus Forge v2.0: 19 wins, 3 losses, 2 draws; average completed depth 5.32 vs 3.66, 12 paired openings and both variants. Actual mean engine elapsed times 19.23 vs 21.38 ms. Small sample and machine-specific timing; not a human rating or universal Elo claim.
- Tactical vs exact: depth 4 19W/20L/9D; depth 5 14W/2L/8D; equal-time 9W/7L/8D. Not established as universally stronger. Graph weight tuning holdout 18W/21L/9D; original weights retained.
- Revised full-board NNUE hybrid vs native exact at depth 3: 12W/19L/9D; MCTS vs depth-two exact 10W/10L/4D. Revised MCTS model versus initial MCTS model: 13W/9L/10D, failed predeclared promotion gate (paired one-sided sign p≈0.50). Neural profiles remain optional; the released model is a research candidate, not an accepted champion.
- Master opening, 6.5 s: queen depth 10, 20,704,768 nodes; straight depth 10, 20,085,248 nodes. Exact-node definitions can differ between implementations; wall time and complete-depth score comparisons are the stronger performance evidence.
- No network requests or page errors in Chromium when loaded as exact HTML content. Direct `file://` navigation was blocked by the test environment's administrator policy, so direct file opening and reload persistence were not independently verified. Prior-compatible HTML UI, both rule sets and all nine profiles passed browser tests, including pondering and cache reuse.

## Mathematical scope and limits

The raw combinatorial space is 448,648,848,648,000 configurations per passing variant (includes unreachable/invalid/terminal configurations; not a count of playable states). Both variants together give 897,297,697,296,000 raw indices. The reversible index rejects double-terminal invalid positions on decoding. Reflection and 180° rotation plus color swap give a canonical symmetry key. The bounded proof-number solver issues certificates verified by the separate reference engine; unknown is never treated as draw or loss. The opening remained unknown after a 50,000-node budget. Existing retrograde analysis and partial tablebase support are retained. The whole game has not been solved.

This release deliberately does **not** claim shared-memory parallel TT (root splitting uses independent workers), singular extensions, countermove tables, full-scale distributed training, GPU training, a full-game tablebase, competitive human rating, or a formally verified implementation. The browser search runs in one worker; multi-worker research search is available through Node. No promotion of unvalidated heuristics was made. The speed/strength results are empirical and bounded. The previous stable versions are preserved separately.

## v3.0.2 repair

See `REPAIR-REPORT.md` for defects, regression evidence, and limitations. All engine profiles, game rules, models and archived evidence remain available.

### Second-pass quality gate

Run `npm run coverage` (Node 22+) or `sh verify_release.sh` with the development dependencies listed in `REPAIR-REPORT.md`. The 95% line/statement target is measured per component; see `REPAIR-REPORT-v3.0.2.md` for the previous release coverage and residual limits. The Classic and Forge reference profiles retain their evaluation and rules, with stricter history validation and depth-exact Classic cache reuse. New Ultra research campaigns use nonzero 32-bit seeds (1..4294967295). MCTS root expansion is no longer counted as a child simulation; old training records with all-zero visit totals fall back to the played move. Historical tournament data is preserved, not revalidated as fresh playing-strength evidence.


## v3.0.3 third adversarial repair

- Classic and Forge enforce hard node caps and reject invalid explicit search budgets instead of silently coercing them. Classic supports depths 1–16 and a 60-second limit; Forge supports depths 1–32 and a 600-second limit. A completed iteration exactly at the node cap is valid.
- An omitted pass path still reconstructs a legal path; a supplied malformed path is rejected. Existing valid exports remain compatible.
- The browser adds a search watchdog (requested time budget plus five seconds of grace), rejects inconsistent PV replies, handles `messageerror`, and discards a cached worker that subsequently fails. Resume retries with a fresh worker. All nine AI profiles and both passing rules remain available.
- Research profiles are validated before random openings; explicit Classic reference selection now selects Classic. Incomplete selective searches cannot use speculative mate scores to bypass the deterministic depth gate.
- Python training independently replays the standard initial-position game trajectories, including every policy move, terminal result and repetition. Exact duplicate trajectories are deduplicated before splitting (first record retained); an external holdout containing an identical trajectory is rejected. This is not a guarantee of statistical independence between related or mirrored games. Teacher scores must be finite and in the supported evaluation range. Training input, holdout and output paths must be distinct. A league rejects malformed or seed-overlapping base data before creating its output directory.
- `node benchmark.js` and `node benchmark_ultra.js` retain the full depth-five default. `--smoke` runs a clearly labeled depth-three integration check to keep instrumented tests bounded. Matching results now require the requested depth, not merely equal incomplete scores. Native batch record counts and return codes are checked.
- `npm run coverage` uses Node 22+; the consolidated verification script also exercises the new independent Python validator and browser fault tests. See `REPAIR-REPORT.md` and `evidence/repair3-verification/` for the new measurements and limitations.

## v3.0.4 fourth adversarial repair

Legacy research inputs and complete game trajectories are now validated before training or analysis; duplicates are removed before the legacy training/test split. Seed ranges for tuning and held-out comparisons cannot overlap. Tablebase probes reject local outcome contradictions, combinatorial indices reject unintended coercion, and parallel-worker routes and browser metadata are validated. The native kernel, core search engines and distributed models are unchanged. See `REPAIR-REPORT.md` and `evidence/repair4-*` for fresh test evidence and the remaining limitations.

## v3.0.5 fifth adversarial repair

Tablebase probes now reconstruct terminal-seeded win/loss attractors and verify closure before certifying draws; unsupported claims are reported as unknown. The promotion gate requires distinct symmetry-canonical opening positions and matching replayed opening metadata. Both the Python and legacy JavaScript training splits deduplicate symmetry-equivalent trajectories. Legacy research consumers use canonical replayed board records. Browser workers echo request IDs so late messages from a reused worker cannot affect a later request. No core search kernel or model weights were modified.

## v3.0.6 sixth repair

Tournament promotion requires complete legal trajectories and a reserved, distinct opening plan disjoint from replay data. The local Python league independently replays the gate and checks the exact model-file digests and statistical decision before promotion. Old summary-only records remain useful for statistics, not promotion. Native batch commands preserve diagnostic output for invalid records but exit nonzero. Browser cleanup cannot be interrupted by a failing worker termination.

Repetition history is ordered. If the final entry is the current position, the history is inclusive; otherwise the current position is counted once in addition to the prior history. The native API counts an exclusive root separately, never appending beyond its 10,001-entry input buffer. Terminal goals and no-move losses take precedence over a repetition draw.

## v3.0.7 seventh repair — evidence and boundary hardening

Ordinary and legacy paired tournaments reserve symmetry-distinct opening positions by default. Tuning trials and their final holdout reserve disjoint opening identities and seed ranges; capped games cannot authorize weight promotion. The local neural league independently checks the game records and model digests, then reruns the deterministic MCTS decisions against those exact model files before promoting a candidate. The native executable accepts exactly 18 whitespace-separated decimal integers per nonblank line, reports invalid lines separately, and continues subsequent records with a nonzero batch status if any record was rejected. The browser search engines and distributed model files are unchanged.

Run `npm run mutation` for 12 targeted semantic mutations in isolated temporary trees. See `REPAIR-REPORT-v3.0.7.md` and `evidence/repair7/` for the executed tests, coverage, benchmark records, failure witnesses, and limitations. The default mutation output is `mutation-results.json`; pass an alternate output path after `--` if desired.

## v3.0.8 eighth repair — adjudication, evidence and file safety

- Gate reservation and independent replay exclude all symmetry-canonical positions in the supplied training corpus, rather than only the four-ply prefix. This does not imply that all continuation positions in a gate are unseen.
- The common match replay API rejects moves after an enabled threefold repetition draw. Classic CLI search honors match history; repetition-aware parallel requests explicitly use the serial engine, and opening-book queries are disabled for those matches. Mathematical proof/tablebase commands still use the no-repetition board-position contract.
- All timed duels enforce equal requested per-agent milliseconds unless `allowUnequalTime: true` is deliberately supplied. `timeControls`, `equalTimeBudget`, `requestedMs` and `ms` expose actual configured limits; `ms` is null for an asymmetric duel. These are configuration budgets, not guarantees of equal measured wall-clock computation.
- CLI transformations cannot accidentally overwrite any of their inputs through identical paths, hardlinks or symlinks. The guard is not a concurrent-filesystem security sandbox.
- `npm run mutation` now tests 17 targeted semantic mutations. See `REPAIR-REPORT-v3.0.8.md`, `evidence/repair8/` and `independent-repair8/` for the fresh evidence.

## v3.0.9 ninth repair — effective search controls and independent evidence

- Missing/undefined per-engine depth and time overrides inherit the validated common values in both research drivers. Explicit invalid values are rejected.
- Opening book lookup canonicalizes piece ordering without mutating input.
- League seed reservation checks examine every original record before trajectory deduplication.
- The independent Python gate validates deterministic search configuration; Python and JS reject contradictory per-engine time controls when supplied. Historical archives lacking all three later metadata fields remain readable.
- Ultra CLI accepts raw state or match exports; search honors repetition and history-aware parallel search explicitly uses serial native search. Mathematical proof and indexing commands remain board-only.
- Run `npm run mutation` for 21 selected JS mutants and `npm run mutation:python` for three selected Python mutants. Both run in isolated copies.
- See `REPAIR-REPORT-v3.0.9.md`, `evidence/repair9/`, `independent-repair9/`. Prior release is the rollback baseline.

## v3.0.10 tenth repair — hard budgets and import ordering

- MCTS respects the minimum of the requested simulation budget and optional positive safe-integer `nodes` cap. In this opponent, a node budget counts simulations, not allocations. Deterministic research uses the same effective target.
- Native tournament controls report whole milliseconds (the native ABI truncates fractional milliseconds). Unequal effective timed budgets require explicit opt-in. The reported MCTS `depth` field remains a common requested experiment parameter, not a limit on MCTS tree traversal.
- Delayed file imports are discarded if the user changes live difficulty, opponent, opening book, pondering or orientation after import starts.
- Three new JS regression tests, an additional browser fault-injection suite, terminal/goal-ordering tests for the independent Python gate, and three new targeted JS mutations.
- See `REPAIR-REPORT-v3.0.10.md` and `evidence/repair10/`. Prior release remains the rollback baseline.

## v3.0.11 — JavaScript branch-coverage repair

- The Node production-module coverage command now enforces both 95% line and 95% branch coverage.
- Malformed match markers are rejected consistently by both CLIs; actual parallel workers reject malformed requests inside their error boundary and recover on the next valid request.
- New tests cover CLI defaults in temporary directories, real worker messages, interruption, callback failures, proof verification and cleanup faults. See `REPAIR-REPORT-v3.0.11.md` and `evidence/repair11/`. Browser execution-range coverage is a separate metric.

## v3.0.12 — import-race and benchmark integrity repair

- Late imports cannot overwrite staged match controls or active user selections.
- Every benchmark trial must complete the requested depth and agree on the score; median times no longer mask incorrect trials.
- Separate Python statement and branch gates; new browser and Node regression tests. See `REPAIR-REPORT-v3.0.12.md` and `evidence/repair12/`.

## v3.0.13 verification campaign

See `REPAIR-REPORT-v3.0.13.md` for the campaign ledger and exact evidence scope. The benchmark now verifies selected-move values in addition to root scores. `npm run coverage:extended` adds the deeper CLI, proof, benchmark and build checks. The automatic mutation sample exposed substantial surviving mutants; the candidate consolidated browser rerun was interrupted, so this release is a research candidate rather than a fully green release. The v3.0.12 baseline is the rollback option.

## v3.0.14 repair and reproducible evidence

See `REPAIR-REPORT-v3.0.14.md` and `evidence/campaign14/`. Run `sh verify_release.sh` for the extended verifier, including the new browser harness; per-browser script deadline is controlled by `KM_BROWSER_TIMEOUT` (seconds). Run `node campaign_survivors.js evidence/campaign14/matched-plan.json /tmp/knightmoves-mutants 3` for the original 68-survivor matched experiment. The plan is source-hash bound. Do not equate survivor detection with an exhaustive mutation score. Run heavy benchmarks separately from mutation jobs to avoid contention.

## v3.0.15 repair evidence

See `REPAIR-REPORT-v3.0.15.md` and `evidence/campaign15/`. Run `node campaign15_survivors.js` to replay the prior 18 survivors; `node campaign15_statistical.js` checks the large paired sign-test underflow witness separately. `sh verify_release.sh` includes the new browser recovery suite and the extended Node regression tests.

## v3.0.16 repair evidence

See `REPAIR-REPORT-v3.0.16.md` and `evidence/campaign16/`. The tablebase probe now returns certified graph-relative distances and a progress-preserving policy. `npm run mutation:residual` replays the prior residual cases; `node campaign16_tablebase.js` independently checks attractor distances. Both CLI modules now meet the individual branch coverage target. The standalone HTML is unchanged.

## v3.0.17 — reliability and verification hardening

- Browser worker replies reject sparse variations and non-boolean optional telemetry. A failure attaching idle-cache handlers no longer interrupts a valid completed move.
- Single-file outputs from the standalone builder, CLI/research tools, model trainer and native model header generator are staged beside their destinations and atomically replaced. Existing non-regular/symlink destinations are rejected. This is not a multi-file transaction or a power-loss durability guarantee; native compiler outputs and other experiment logs have separate lifecycles.
- `verify_release.sh` enforces 95% branch coverage on **each** of the 17 measured Node modules, plus existing language gates and a normalized browser execution-range gate. Raw CDP range-identity counts remain reported. The normalized metric measures observed source execution, not browser branch coverage.
- `npm run mutation:sample` runs the deterministic four-per-module JavaScript sample. Use `node --expose-internals campaign17_mutation.js 4 2 OFFSET` for other sample offsets, or `all` in place of `4` to enumerate the full generated population. Set `KM_MUTATION_OUT` to a new evidence directory to retain earlier results. `python campaign17_multilang.py` samples native, Python and browser mutations; `python campaign17_replay.py` reruns the recorded surviving sample against stronger tests. All three tools refuse to overwrite existing result files; set `KM_MULTILANG_OUT` or `KM_REPLAY_OUT` to fresh directories for the Python tools.
- `python campaign17_formal.py` checks six named native transition/encoding obligations with Z3's shared library. These obligations are not a full implementation proof.
- Independent corpus and certificate checks live in `independent-campaign17`. This release does not change playing profiles, evaluation weights or trained models, and does not claim improved playing strength.

See the v3.0.17 repair report and `evidence/campaign17` for scope, raw results, failed runs, and residual limitations.

## v3.0.18 — native publication and broader assurance

- `native/build.sh` stages both outputs before replacing existing binaries and attempts rollback on handled second-publication failures. It does not claim atomicity across both files on power loss, hard termination, or concurrent builds. Run `python test_campaign18_build.py` to exercise the fault scenarios.
- `sh verify_release.sh` additionally checks explicit UI condition outcomes in disposable, instrumented HTML. The production HTML is not instrumented. The condition gate measures explicit `if`, ternary and loop predicates and left-hand logical operands; it excludes optional-chain internals, exception edges, implicit iterator exits and worker code embedded in strings. The previous raw and normalized CDP range measures remain separate.
- `python campaign18_browser_conditions.py /tmp/km-ui-new` runs the instrumented suite. Use a fresh output directory. `node campaign18_replay.js /tmp/km-matched-new` replays the source-pinned campaign sample's survivors. `node --expose-internals campaign18_core_mutation.js engine.js /tmp/km-core-new` enumerates the generator's entire population for Classic; substitute `advanced.js` or `ultra.js` for the other modules. These direct-contract checks have short VM deadlines; timeouts are inconclusive, not mutation kills. Run mutation jobs separately from release benchmarks.
- See `REPAIR-REPORT-v3.0.18.md` and `evidence/campaign18/` for the precise evidence and remaining limits.

## v3.0.19 — callback isolation and native publication recovery

- Search progress callbacks receive detached move objects, pass paths, PV arrays and MCTS visit data. Mutating a telemetry snapshot must not corrupt search-owned state or a returned result. This does not sandbox arbitrary user callback code, and callbacks may still deliberately throw.
- `native/build.sh` serializes cooperating builds with `.km-native-build.lock`, stages both binaries, backs up both previous outputs and rolls back either published output after a handled failure/signal. If rollback cannot be completed, the lock and remaining recovery files are deliberately retained. After a hard kill or failed rollback, confirm no build process is active, inspect the reported staging directory and restore a matched pair from the backups or the known-good archive before removing the stale lock and rebuilding. Do not remove the lock while a writer is active. This is not a two-file atomic transaction for readers, hard-kill recovery or power-loss durability guarantee.
- `sh verify_release.sh` includes the callback regression tests, independent board/feature/transition oracle and new native publication tests. `npm run test:deep` additionally checks deeper cache bounds, mate distance, repetition, validation, and history cases. `npm run mutation:repair19` verifies that the four callback repair reversals are detected.
- The historical core mutation replay uses frozen v3.0.18 source files in `evidence/campaign19/baseline-core/`. For each of `engine.js`, `advanced.js`, `ultra.js`, run `node --expose-internals campaign19_replay.js MODULE /tmp/km-replay-NEW evidence/campaign19/baseline-core`. The stored deep replay uses that first replay's results and exact source spans; `node campaign19_deep_replay.js MODULE /tmp/km-deep-NEW` reruns its corresponding cohort. Use fresh output directories. `node campaign19_validation_replay.js /tmp/km-validation-NEW` reruns the independent malformed-input cohort. The JSON summary merges overlapping detections by identity; timeouts remain inconclusive. The historical matched replay is not a newly generated mutation score for v3.0.19.
- Regenerate the independent fixtures with `python campaign19_oracle.py` and `python campaign19_validation_oracle.py`. Both are deterministic. See `REPAIR-REPORT-v3.0.19.md` and `evidence/campaign19/` for exact measurements and limits.

## v3.0.20 — public state ownership and stable search configuration

- `apply` and `replay` return independently mutable board arrays. `fastApply`, Forge `pack` and `step` remain low-level structural-sharing interfaces: treat their input and output arrays as immutable.
- Forge snapshots configured weights, neural parameters and the PVS selection at search entry. Exported `WEIGHTS` and `SCALES` are copies, not mutable references to internal defaults. Callbacks still execute synchronously and may deliberately throw; they are not sandboxed.
- `npm run campaign:ownership` checks the new ownership contracts. `node campaign20_repairs_mutation.js` verifies all six deliberately reversed repairs. `python campaign20_oracle.py` regenerates the separately implemented Python oracle corpus; `node --test test_campaign20_oracle.js` checks it.
- `node campaign20_replay.js <engine.js|advanced.js|ultra.js> <new-output-directory>` replays the prior unresolved historical mutation cohort against the additional contract family. See `evidence/campaign20/` for the exact source identities, results and unresolved ledger. Historical detections are cumulative, not a fresh whole-codebase score.

## v3.0.22 — immediate movement and turn handoff

See `REPAIR-REPORT-v3.0.22.md` and `evidence/movement22/` for the reproduced default-pass failure, independent movement oracle, all-engine handoff and completed test evidence. Run `npm run test:movement` with Python Playwright and Chromium installed.

## v3.0.23 — universal movement

No manual route mode or Finish pass control. Select any own piece, then one highlighted destination. Legal paths are computed by the original rules engine; all intermediate receivers are animated automatically. See `REPAIR-REPORT-v3.0.23.md` and `evidence/movement23/`. Run `npm run test:movement`.

## v3.0.24 — exact history-aware native caching

The C++/WASM engine uses collision-checked hash buckets for incremental repetition counts and a bounded exact prefix interner for history-aware transposition entries. Mode 3 (selective LMR) continues to exclude history-aware score reuse. An exhausted prefix pool disables new context caching and triggers a reset on the next search; correctness does not depend on cache capacity. MCTS now rolls back path counts instead of cloning history each simulation. The JavaScript reference and Forge alpha-beta engines already maintain incremental counts, and their history-aware TT score policies remain unchanged. The game rules and v3.0.23 movement interface are unchanged.

Run `sh native/build.sh && npm run build`, `npm run test:history`, and `npm run benchmark:history`. For the native adversarial suite: `g++ -std=c++23 -O2 -g -fsanitize=address,undefined -fno-omit-frame-pointer native/test_history24.cpp -o /tmp/km-history24 && /tmp/km-history24`. See `REPAIR-REPORT-v3.0.24.md` and `evidence/history24/` for the pinned baseline, benchmark samples and limitations.

## v3.0.25 — evidence-gated native search ordering

The four exact native profiles use root principal variation search (PVS), two distinct killers per ply, bounded signed history with penalties for earlier failed moves, and a per-side countermove table. The selective LMR profile keeps its previous ordering and root search because its reductions are order-dependent. Rules, evaluation, repetition/TT keys and UI movement are unchanged. Tie-breaking may select a different equally scored move. No new selective pruning or strength claim is made.

Run `sh native/build.sh && npm run build`, `npm run test:search`, `npm run benchmark:search -- 982451 5`, and `sh reproduce_search25.sh` to reproduce the candidate ablations. The pinned v3.0.24 WASM and source, raw per-case observations, oracle tests, and limits are in `evidence/search25/` and `REPAIR-REPORT-v3.0.25.md`. Earlier roadmap statements are historical.

## v3.0.26 — experimental exact parallel search

Select **Ultra · parallel exact (experimental)** in the opponent engine menu to use independent WASM workers (maximum four in the browser, eight via Node). The existing native exact engine remains the recommended default because all six controlled benchmark positions favored serial search. The parallel option supports threefold repetition, validates root partitions, publishes only complete rounds, cancels all workers on interruption, and falls back to one worker for short budgets or recoverable worker faults. No network or cross-origin isolation is needed.

Rebuild: `sh native/build.sh && npm run build`. Tests: `npm run test:parallel`, `python test_parallel26_browser.py`, `npm run test:search`, `npm run test:history`. Run `npm run benchmark:parallel` for the six-position, three-repeat JSON-lines benchmark. CLI: `node ultra_cli.js parallel-exact 7 5000 4 position.json 0` (position may be a match export). The original `parallel` command is retained unchanged for historical compatibility. Node API: `require('./parallel26_node').parallel(state,{depth:7,ms:5000,workers:4,nativeMode:0,history})`; optional `strategy:'scout'` is research-only. Supported modes: 0, 1, 4. A global node budget is deliberately unsupported.

`km_search_partition(depth,ms,nodes,mode,part,parts,preferred,lower)` is a single-depth API for `parts>1`. Partitions use native generated root order modulo `parts`. The default full-window lower bound is -200000. If an explicit lower bound is supplied and the result is <= that bound, the result is an upper bound, not an exact score. The JS adapter marks it as such. Independent worker tables are not shared across workers or turns. See `REPAIR-REPORT-v3.0.26.md` and `evidence/parallel26/`.

## v3.0.27 — Engine Tournament Laboratory

Run a round robin or two-engine duel offline using Node.js 22+:

```sh
npm run tournament -- run my-tournament evidence/tournament27/smoke-config.json
npm run tournament -- verify my-tournament
python audit_tournament27.py my-tournament
npm run test:tournament
```

A final optional positional argument to `run` limits the number of new opening pairs committed, for example `... smoke-config.json 3`. Resume with the same config and directory. Use a new directory for changed configs or source/environment changes. Do not remove a `.lock` unless you have verified that the original process is gone; a hard kill may also leave a `.km-write-*` temporary directory in `pairs/`, which must be inspected and removed before resuming. Atomic file replacement does not promise full power-loss durability. The summary can be regenerated by resuming. Verification checks the pinned manifest, legal replay, metric shape and recomputed summary; it does not cryptographically attest actual execution or prevent an attacker from fabricating valid records.

Profiles: `reference`, `forge`, `native`, `strategic`, `tactical`, `selective`, `nnue`, `hybrid`, `mcts`, `parallel2`, `parallel4`. Config fields: `engines` (2–11), `pairs` (1–2000 per matchup), `seed` (positive uint32), `mode` (`timed` or `depth`), `depth` (1–16), `ms` (1–60000), `maxPlies` (5–10000), optional `excluded` array of symmetry-index strings for disjoint opening reservations. Fixed-depth mode excludes selective/tactical, MCTS and parallel profiles; the time ceiling still applies and incomplete results fail the run. Timed control is a per-decision soft ceiling, also bounded by depth or simulation limits; timing includes dispatch/startup, but equal elapsed budget is not equal CPU work. Wall-time overruns exceeding ms + max(10 ms, 25%) are recorded. Each pair uses the same four-ply prefix with colors swapped; both geometries and first players cycle across pairs. Capped games are unresolved and not counted as draws. Ratings are pairwise logistic Elo estimates, not calibrated absolute Elo. Promotion is an evidence gate, not an automatic engine change: one prespecified timed duel, all pairs finished, no caps or overruns, at least 12 non-tied pairs, candidate score >= 55%, and one-sided paired sign-test p <= .05. Statistical inference assumes independent opening pairs and a fixed prespecified comparison; use disjoint held-out openings, avoid optional stopping, and independently replicate before changing defaults. The small pilot is not promotion evidence. Historical versions are not yet selectable as engines in the new runner.


## v3.0.28 — Neural self-play laboratory

The deployed model and native engine are unchanged. Two experimental neural candidates are retained under `evidence/selfplay28/{training,scale-training}/candidate.json` and are **not promoted**. This laboratory uses Node 22+ and Python with NumPy (tested with NumPy 2.3.5). No network or GPU is required.

From the project directory, create a new campaign (the packaged 10,000-game configuration is a capacity-planning example, not a completed run):

```sh
npm run selfplay -- my-campaign evidence/selfplay28/10k-config.json policy-model.json 100
npm run selfplay -- my-campaign evidence/selfplay28/10k-config.json policy-model.json
npm run selfplay:train -- my-campaign evidence/selfplay28/10k-config.json my-training --epochs 12
npm run selfplay:evaluate -- my-evaluation my-campaign my-training evidence/selfplay28/eval-teacher-config.json
npm run test:selfplay
npm run selfplay:audit
```

A campaign creates one atomic JSON shard per game and binds source/model/config hashes and reserved symmetry-distinct four-ply openings in a manifest. The optional final integer limits newly generated games/pairs. Re-running the same command validates and resumes the records. After a hard kill a stale `.lock` can remain; verify that no process is active before manually removing it. Training requires a complete campaign and an unused output directory; training itself restarts from the frozen teacher, not a saved optimizer state. Capped games are excluded from supervised data. Random opening and exploration decisions are excluded from policy/value labels. The trainer streams batches of at most 256 examples, uses reflected-board augmentation for training only and selects a checkpoint on the validation split. The test split is evaluated only after selection. The two evaluation opponents are `teacher` (same MCTS architecture with the starting policy) and `native` (serial alpha-beta); both use equal nominal time budgets. The evaluation gate is screening only: no automatic model deployment or promotion.

The `mctsEvery` setting interleaves MCTS teacher games into native teacher data; zero is native-only. For the tested value 10 it chooses one game per ten, alternating geometries. With value 1 the current alternating selector chooses half, not all, MCTS games; the older `league.js generate` command remains available for pure MCTS data. For new independent campaigns, verify that opening reservations do not overlap previously used campaigns/evaluations; the generator automatically excludes the two archived historical policy datasets, and the evaluator excludes its own campaign and those datasets. The independent audit supplied here checks the packaged two campaigns and four tournaments together. It does not claim that every intermediate board across different trajectories is unique, or that timed decisions are deterministic.

See `REPAIR-REPORT-v3.0.28.md` for measured results and limitations. The historical v3.0.27 laboratory and its evidence remain untouched.

## v3.0.29 — Certified sparse endgame tablebases

A bounded multi-root retrograde generator now creates independently checkable ranked win/loss certificates. A separate exact-history proof generator handles the actual threefold rule, including terminal priority. Open-frontier positions are explicitly unknown, never declared draws. Rank is a certified strategy length bound, not a globally minimal distance to mate. These research tools are not enabled in the browser AI.

```sh
npm run test:tablebase
npm run tablebase:campaign
npm run tablebase:audit
# build from an array of positions or {state,history} query objects
npm run tablebase -- build evidence/tablebase29/queries.json my-table.json 3 160000
# certify a stored table before use
npm run tablebase -- verify my-table.json
```

A query JSON file has a `state` object (`blocks`, `balls`, `turn`, `geometry`) and optionally `history`, an ordered array of canonical position keys ending at the query state. A missing history denotes a fresh start at the supplied position, not an actual game's omitted history. History transitions are validated; custom puzzle start positions are allowed. `probe` uses board-only semantics; `live` checks the actual history and conservatively declines risky reuse; `prove` builds an explicit history-dependent certificate with a bounded search. For example:

```sh
npm run tablebase -- probe query.json my-table.json
npm run tablebase -- live query.json my-table.json
npm run tablebase -- prove query.json my-proof.json 5 20000 my-table.json
npm run tablebase -- verify my-proof.json
```

`verify` reports `verified:false` for an unresolved history query. The tablebase API `openTable(table)` certifies once and privately retains its lookup index. `live()` never treats a missing history as an existing game's history. Applications must supply the actual history for live games. See `REPAIR-REPORT-v3.0.29.md` for limits, exactness argument and measurements.

## v3.1.0 — Certified engine and championship consolidation

The default is still native exact search. Select **Ultra · certified wins + native (experimental)** to consult the independently checked v3.0.29 tablebase, use only a proven winning move when repetition history permits, and otherwise invoke native exact search. The tablebase rank is a certified upper bound, not a promise of the shortest mate. No claims of general strength improvement are made.

```sh
npm run build
npm run test:certified
python test_certified310_browser.py
npm run championship -- run my-duel evidence/championship310/duel-config.json
npm run championship -- verify my-duel
python audit_tournament27.py my-duel
```

A run can be paused at an atomic pair checkpoint using the optional pair limit after the config path, and resumed with the identical command/configuration. Manifest verification binds sources and runtime environment, so archived runs may require the original environment; the independent Python replay is portable. Timed control is nominal wall time (not identical CPU work), and includes a soft overrun tolerance. A crashed process may leave a lock: confirm no process is active before removing it. Archived `pilot` and `duel` results are under `evidence/championship310`. Both recorded zero certified-table hits, so neither measures a tablebase strength uplift. See the report for the evidence and remaining limits.
