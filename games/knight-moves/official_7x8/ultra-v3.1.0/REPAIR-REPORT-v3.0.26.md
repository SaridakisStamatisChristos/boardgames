# KnightMoves Ultra v3.0.26 — parallel search research milestone

## Scope and disposition

Base: v3.0.25 complete source archive. Added an opt-in parallel exact-search profile for the offline browser and Node worker threads. **Serial remains the recommended default.** The performance gate for default promotion failed. No claim of stronger play, universal speedup, shared transposition tables, or native executable multithreading is made. The native C++ partition API is compiled into both the native executable and freestanding WASM; real concurrent search runs as multiple WASM instances on CPU workers. The original CLI parallel prototypes remain unchanged for compatibility. No movement or rules changes.

## Implementation

- `native/engine.cpp`: validated root partition entry point, full-window exact single-depth search of disjoint root subsets, optional previous-best ordering and lower-bound scouting. The original `km_search` uses the full root and unchanged iterative search. The root generator, terminal and repetition adjudication, absolute ply/mate encoding, evaluator and exact history keys are unchanged. No child-root mate adjustment is needed.
- `ultra.js`: validated partition options, WASM adapter, explicit upper/exact bound tag for completed bounded partitions. `native/build.sh` exports the new function. Both native and WASM were rebuilt.
- `parallel26.js` / `parallel26_node.js`: shared coordinator and actual Node/browser transports, independent WASM memories and history-aware TT per worker, deterministic full-window tie selection, completed-depth barrier, deadline reserve, request identity and root/PV validation, worker cleanup and abort, bounded concurrency (browser 4, Node 8), short-budget serial search, recoverable worker failure fallback. No global node budget is accepted. Reported nodes include completed worker replies, not the unreported work of forcibly terminated workers.
- `ui.js` / `template.html` / `build.js`: opt-in profile, offline worker blobs, no change to default selection or movement. Fresh pool each search; private tables are retained between rounds but not across turns. UI reuses a lightweight facade only. If every worker fails before a certified result, raise an error instead of silently choosing a move. Deadline before any completed round yields a legal depth-zero fallback with `complete:false` and no certified score.
- Experimental principal-partition scout strategy: first search the previous best partition exactly, then use its exact score as a lower bound for other partitions. Fail-low scores are upper bounds and never win ties against an exact result. Exposed through Node API, not selected in browser.

## Correctness argument (reviewable, not formally verified)

The native generator enumerates each distinct legal root move once. Partition i contains precisely the root indices congruent to i modulo k. Each search begins at the original position, uses its original repetition history, and recurses with original root ply. In the full-window strategy every completed partition computes a maximum over its subset. The maximum over all completed subsets equals the maximum over the entire root. A round with a missing or incomplete subset is not committed. For scouting, an exact principal value L is known; if a partition fails low its true maximum is <= L, so ignoring it cannot decrease the global maximum. A strict improvement above L is searched with no upper root cutoff and is exact. This proof assumes the underlying serial search's fixed-depth semantics, valid TT bounds, and deterministic evaluation. Selective profiles 2 and 3 are excluded from partitioned search. The actual engine can terminate earlier on proven mate; tested results cover both geometry and draw modes, but are not a formal game solution.

## Executed verification

| Check | Result |
|---|---|
| New Node suite | 6/6 test groups |
| Direct partition differential comparisons against pinned v3.0.25 | 360/360 |
| Actual multi-worker comparisons | 24/24 |
| Scouted actual multi-worker comparisons | 30/30 |
| Native ASan/UBSan partition score/bound checks | 612/612 |
| Existing engine/compat/forge test groups | 40/40 |
| Existing repair/adversarial tests | 19/19 |
| Independent exhaustive minimax oracle (existing search25) | 144/144 |
| Search interruption recovery (existing search25) | 48/48 |
| Selective trace comparisons (existing search25) | 12/12 |
| History regression (existing history24) | 157/157 |
| Browser parallel handoffs | 8/8, both geometries and draw modes |
| Legacy browser handoffs | 18/18 |
| Browser keyboard/touch, animation, rapid clicks, undo, import, pause, auto mode | Passed |

New tests exercise malformed/wrong-partition replies, identity errors, invalid PV, worker failure, full recovery, partial certified round retention, total failure, deadline and cancellation. Browser test instruments live workers and checks zero retained workers at completed/cancelled search boundaries. Native sanitizer exercises illegal partition coordinates, modes and lower bounds, interruption/recovery and root draw. Fresh project-wide coverage and historical mutation suites were not executed; no new percentage is claimed. Browser testing used Chromium only. The original v3.0.25 benchmarks/evidence remain historical.

## Benchmark — negative result preserved

Node 22.16.0, g++ 14.2.0, clang 17, container CPU quota 4 cores, 4 GiB memory cap. Seed 26261128. Six positions, both geometries, openings without history and later positions with real legal histories. Three trials per case, alternating execution order (1/2/4, 4/2/1, 1/2/4). Serial baseline uses the current unchanged full-root search with cache disabled between trials. Parallel results include worker construction, search barriers and coordinator overhead. All 18 sets of three configurations completed and matched score. Raw JSONL in `evidence/parallel26/benchmark.jsonl`.

| Position | Depth | Serial ms | 2 workers ms | 4 workers ms | Serial / 4 workers |
|---|---:|---:|---:|---:|---:|
| Queen opening | 9 | 305.1 | 436.2 | 392.3 | 0.778x |
| Queen ply 4 | 7 | 86.1 | 168.4 | 204.1 | 0.422x |
| Queen ply 8 | 7 | 75.9 | 178.2 | 239.0 | 0.317x |
| Straight opening | 9 | 173.9 | 342.3 | 323.2 | 0.538x |
| Straight ply 4 | 7 | 76.2 | 176.1 | 210.1 | 0.363x |
| Straight ply 8 | 7 | 98.3 | 196.8 | 226.8 | 0.433x |

Measurements were made on the full-window implementation before the optional scouting variant was added; the full-window logic remains the same. A larger depth-6/8/10 matrix hit the execution limit and did not produce complete raw results, so it was replaced with the smaller saved matrix. Exploratory single opening timings at depth 10 sometimes favored full splitting, but are not sufficient for promotion. The optional scouting strategy reduced nodes in exploratory opening runs, yet extra synchronization offset the saving; it remains a research option, not a promoted optimization. Principal variation search across the serial root shares alpha cheaply, while full partitioning duplicates work and pays worker startup/communication. The next performance experiment should use persistent workers, dynamic root jobs and asynchronous validated shared bounds or a diversified Lazy SMP approach, with held-out fixed-time strength matches. Native process/thread integration and cross-browser validation remain future work.

## Reproduction

```
sh native/build.sh
npm run build
npm run test:parallel
python test_parallel26_browser.py
node --test test_engine.js test_compat.js test_forge.js test_repair.js test_adversarial.js
node test_search25.js
node test_history24.js
python test_v3022_handoff.py
python test_v3023_animation.py
g++ -std=c++23 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -fno-pie -no-pie native/test_parallel26.cpp -o /tmp/km26-san && /tmp/km26-san
npm run benchmark:parallel
```

This is an experimental engine release and a falsified speedup hypothesis, not a replacement for v3.0.25's serial search. The next roadmap milestone is the engine tournament laboratory, which should judge timed playing strength rather than node throughput alone.
