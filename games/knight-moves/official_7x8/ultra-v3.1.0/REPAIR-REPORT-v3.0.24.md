# KnightMoves Ultra v3.0.24 — exact history-aware engine optimization

## Scope
This is the first engine milestone of the v3.0.24–v4.0.0 research roadmap. v3.0.23 remains the unchanged baseline archive. The universal movement interface, legal move rules, evaluation functions, models, opening books and historical research evidence are preserved. Native C++ and WebAssembly binaries are rebuilt from the same translation unit. No new pruning, learning or mathematical solution claims are made.

## Implementation
- Replaced per-node native repetition scans with a fixed-capacity, exact-key, chained hash table. The base history is loaded once per search, and recursive scope guards increment/decrement counts. Hash collisions compare both bitboards and all position metadata. The number of live entries is bounded by the maximum 10,001 history states plus root and search-path capacity. Expected lookup cost is constant at ordinary load; deliberately colliding inputs retain exact correctness but do not have worst-case constant-time performance.
- Native nonselective search now interns exact ordered history prefixes with a bounded 131,072-slot table, limited to 65,536 contexts. An interned ID uniquely identifies the complete prefix within a cache epoch. The TT additionally verifies the full position, extension budget, exact depth, epoch, and history context. Reusing the ordered prefix is conservative: two histories with equal repetition multisets but different order cannot share a score. A prefix can be reused across a later root when its complete preceding history matches. An exhausted table refuses new identities rather than aliasing; the following search resets the epoch. Mode 3 (selective LMR) continues to exclude history-aware score reuse. Mode, graph weights and repetition-enabled state changes invalidate the epoch. The `cacheReused` flag indicates that a cache epoch was retained; it does not guarantee a cache hit.
- Winning/no-legal-move precedence, mate-distance normalization, inclusive/exclusive root convention and exact depth semantics remain unchanged. PV reconstruction follows matching history identities and stops at draws. Recursive repetition counts are rolled back on cutoffs and budget stops.
- MCTS increments and rolls back only the selected simulation path, rather than copying the entire history map on every simulation. No-history MCTS avoids path-key bookkeeping. The JavaScript reference and Forge alpha-beta engines already maintain incremental counts, so their conservative history TT policies are unchanged.
- Position hashing is recomputed from the compact bitboards and metadata; a separate incremental Zobrist position hash is not implemented. This is a deliberate scope decision, avoiding a second source of position identity and keeping the repair focused on measured repetition costs.

## Executed verification
- 157 completed native/WASM differential searches against the exact v3.0.23 archived binary, covering five native profiles, both geometries, multiple history/root conventions, real and artificial histories, true draws, weight changes, warm/cold cache, cross-root reuse and interruption. Scores and completed depths match. Returned PVs are replayed through the original JS rules, with draw termination checked.
- 42 fixed-simulation MCTS comparisons against the archived v3.0.23 implementation, including 10,001-entry histories; all moves, scores, visit counts and other deterministic results match (elapsed time excluded).
- 53/53 focused core Node tests, 7/7 targeted Ultra tests, three deep-contract lanes, and three existing native harnesses completed successfully. The new native harness passed under ASan/UBSan, with 10,097 entries, independent scan counts, actual collisions, pool exhaustion, uncached recursive fallback, interruption, draw PV truncation, selective mode, exclusive root and epoch wrap.
- Fresh LLVM combined native coverage: 100% lines (86/86), 95.09% branches (504/530), 98.68% regions (673/682), 100% functions (60/60). The original harness alone is insufficient for the new history branches; the release verification script now merges both native harnesses and adds the new history tests, keeping the 95% threshold unchanged.
- Real Chromium: existing animation regression suite and 18 human-to-AI handoffs across all nine engines and both geometries, keyboard and touch emulation, passed. All source builds completed successfully.
- Initial warm-cache candidate failed a WASM regression: a default member initializer generated per-export constructor wrappers and cleared TT entries. Removed the initializer, added compile-time triviality checks and a regression requiring actual reduction in searched nodes. The failure log is retained, not counted as a pass. An earlier coverage pass measured 94.15%; additional tests lifted it above 95%.

## Benchmark — exact native mode 0, cold caches
WASM kernel time only, same fixed depth 5, identical scores, 5 warmups and 15 alternating measured pairs per condition; medians. `evidence/history24/benchmark.json` contains all samples for modes 0, 1, 3. Long synthetic histories consist of valid position records, not continuous legal matches. The 21-position legal fixture is a continuous nonrepeating game history.

| History | v3.0.23 ms | v3.0.24 ms | Speedup | Nodes old → new |
|---|---:|---:|---:|---:|
| Repetition disabled | 1.601 | 1.687 | 0.95x | 8,351 → 8,351 |
| Opening | 2.602 | 2.580 | 1.01x | 12,882 → 12,070 |
| Legal 21 positions | 12.185 | 8.281 | 1.47x | 49,026 → 31,533 |
| Synthetic 100 positions | 3.592 | 2.467 | 1.46x | 12,882 → 12,070 |
| Synthetic 1,000 positions | 10.645 | 2.585 | 4.12x | 12,882 → 12,070 |
| Synthetic 10,001 positions | 92.454 | 3.989 | 23.18x | 12,882 → 12,070 |

Warm depth-five opening search: 12,070 → 1,846 nodes (6.54x fewer nodes), score 154 both times. Depth-four search after the best move: 3,060 cold → 515 warm nodes (5.94x fewer), score -154 both times. These are individual deterministic workload results, not strength estimates or universal speedups. Modes 1 and 3 measured 1.41x and 1.04x on the legal 21-position case. Without repetition, modes 0/1/3 were approximately 2–5% slower; WASM initial linear memory increased from 12,582,912 bytes (12 MiB) to 19,333,120 bytes (18.4375 MiB). These costs are accepted for collision-safe history caching in actual draw-enabled gameplay.

## Remaining limits
The complete legacy Ultra suite was terminated after roughly two minutes, so it is recorded as incomplete (SIGTERM), not passed. The full historical mutation campaign, complete release verification, fresh JS coverage, playing-strength tournaments, neural training, mathematical solving, real-device mobile tests and additional browser platforms were not rerun. Archived mutation/coverage numbers are historical and not new release gates. The tests are finite evidence, not proof of engine correctness for all possible states. No SOTA or general playing-strength improvement is asserted. The next milestone is a separate advanced search/move-ordering experiment with exact-score and paired strength gates.

## Reproduction
From project root:
- `sh native/build.sh && npm run build`
- `npm run test:history`
- `npm run benchmark:history`
- `node --test test_engine.js test_compat.js test_forge.js test_adversarial.js`
- `node --test --test-name-pattern="Native depth-three|All returned|Native rejects|Graph and neural|Persistent TT|Policy normalized|Native parallel exact" test_ultra.js`
- `node test_campaign19_deep_contracts.js`
- `clang++ -std=c++23 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all native/test_history24.cpp -o /tmp/km-history24 && /tmp/km-history24`
- `python test_v3023_animation.py && python test_v3022_handoff.py` (Playwright and Chromium required)

Toolchain and raw logs: `evidence/history24/`. The pinned baseline C++ source, WASM and MCTS source are there as well.
