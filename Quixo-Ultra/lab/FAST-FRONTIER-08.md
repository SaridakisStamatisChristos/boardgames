# Engine Laboratory 08 — exact fast tactical frontier

## Motivation

Lab 07 ([CI 46243842030](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46243842030), merged at 89d1545fa6e45befd28097f09c0c4c347b12139b) verified 630 leaf cases, 78 exact search comparisons and 48 deterministic repeats. The known catalog showed that probe overhead reduced 10,000-work-unit solution agreement from 130/132 (Shallow) to 124/132 (win frontier) and 123/132 (threat frontier). At 45,000 units the results were 132/132, 132/132 and 129/132. Preserve these negative outcomes.

## Candidate

Keep the Lab 07 tactical horizon exactly unchanged; optimize its win predicate and immediate-win probe. The new implementation has two separable changes:

- A row-aligned bit-parallel five-in-a-row predicate; columns use stride five and the two diagonals use exact masks. Scan the same legal path order as Lab 07, checking the mover's resulting line before checking the opponent's line. A simultaneous opposing line excludes a mover win, preserving the original rule. The uncached implementation must produce identical results, search counters and probe accounting to Lab 07.
- A per-search direct-mapped cache for immediate-win existence. Normalize own/enemy masks by side to move. A 50-bit exact integer key and explicit occupied/result byte prevent hash collisions from producing false hits. Capacity is a power of two, bounded at 262,144 entries, default 32,768 (294,912 payload bytes). A completed scan may be cached; interrupted scans cannot publish a result. Each eligible lookup and each actually examined legal move costs one work unit. The low-mark early exit remains unchanged.

The cached version changes the charged-work path, not the mathematical frontier value. It may complete a different iteration under a finite budget. No claim that these work units are equivalent CPU costs.

## Prespecified tests

1. Exhaustively compare the single-color line predicate over all 33,554,432 masks against twelve independently constructed line masks. This does not exhaust all two-color board states.
2. On the fixed fresh and previous opening samples, the Academy puzzles, their nonterminal solution successors and 32 deterministic legal walks, compare immediate-win existence against independent array rules, both sides and color normalization. Test cache capacities 0, 1, 2, 64 and 32,768, including forced eviction, cache hits, invalid capacities and interrupted-miss atomicity. Check all three frontier modes against Lab 07 and the independent array leaf oracle; uncached charges must be identical.
3. Six fresh reachable openings (12 and 24 plies, seeds 0x514c1001/02), disjoint under D4/color equivalence from all fixed Lab 01–07 corpora. At depths 1–3, compare all three modes with the original uncached engine and verify the cached engine's exact completed-depth value and optimal move using the Lab 07 independent oracle. Repeat bounded cached searches at caps 1, 128, 2000, 6000 and 10000; verify every completed depth and preserve depth-zero fallbacks.
4. Full known 132-puzzle catalog at caps 10,000 and 45,000. Seven configurations (Shallow static; original, direct and cached for win and threat): 1848 searches. Counterbalance the order of the three tactical implementations. Enforce uncached behavioral equivalence and immediate-win correctness. Report overall and five-ply solution agreement, mean completed depth, charged work, probe and cache counts, elapsed time.

Do not claim a controlled speedup or held-out strength result from this catalog and shared CI runner. No production changes or promotion; results can refute the candidate's practical usefulness.

## Reproduce

Node 22.16.0:
```sh
node Quixo-Ultra/lab/fast-frontier-experiment.js dist/quixo-engine-lab-08.json
```

Archive all individual checks, sample positions, fingerprints and results. Existing verification gates remain unchanged.
