# Packed bitboard experiment
Baseline: `d9a1096fd9b3f621397c9c291bc0eddf592e107a` (green Capture Atlas game).

This is a research-only alternative to the existing search backend. The standalone game, build, archive and UI remain unchanged. The adapter overrides only moves, solve and analyze; parsing, validation, public capture/replay, and generation continue to use the baseline engine.

## Representation and invariants
- Six nonzero 3-bit piece codes and zero for empty, packed into two unsigned 24-bit lanes. The memo key `lo + hi * 2^24` is injective over these lanes and fits exactly within the 53-bit integer precision of JavaScript Number.
- A 16-bit occupancy mask tracks nonempty squares. Precomputed attack masks and between-square masks are generated using coordinate rays and jumps.
- Each capture clears the source, replaces the target with the source piece, clears the source occupancy bit and decrements piece count. No inventory count increases.
- Ascending set-bit iteration preserves baseline source and target order. Rule mode is fixed per call; king-target rejection and sliding obstruction tests remain mandatory.
- Solver memoizes failed states only: the first successful recursive child immediately returns to the caller, so retaining successful subpaths cannot affect a later branch in the same solve.
- Analysis counts ordered terminal sequences with BigInt, and computes the same floating-point random-play recurrence in the same child order. Exact counts do not imply exact rational probabilities. Budget semantics match the baseline.

## Reproduce
From repository root:
```sh
python games/solitaire-chess/game/build.py
node games/solitaire-chess/game/experimental/bitboard-test.cjs --benchmark
```
The script compares the exact paths and legal move ordering for 28,000 original cards in both rule modes, compares 380,390 census boards in both modes, runs the independent property oracle and boundary/resource suites, and tests 180 seeded analysis positions and 900 budget-sensitive searches. Timings use warmup, alternating order, five rounds, median elapsed time and report Node version, CPU and platform. Timing is reported, not used as a flaky CI assertion.

## Initial executed observations
On the same execution environment:
- Original cards, both rules: 56,000 paths identical, baseline 4747 ms vs candidate 1155 ms, 4.11x speedup. Seven shard runs with alternating baseline/candidate order.
- Analysis: 60 fixed generated layouts (4–8 pieces, both modes, mixed 50/50,000-state limits); three rounds, each containing three repetitions per engine. Baseline times 761,736,749 ms; candidate 259,244,251 ms. Median ratio 2.98x.
- Independent property oracle: 11,360 geometry and 9,760 analysis comparisons; 4,794 solvable and 4,966 unsolvable analysis cases.
- Additional 180 generated analysis cases, including 24 incomplete results, and 900 budget-sensitive solver calls: zero mismatches.

These are preliminary JS execution-environment timings, not cross-platform guarantees. Full census differential and pinned Node 22 benchmark are separate CI gates. Do not replace the game engine until these pass and an integration pass confirms browser behavior and mutation coverage.
