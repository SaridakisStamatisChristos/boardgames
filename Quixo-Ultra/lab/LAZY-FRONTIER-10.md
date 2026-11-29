# Engine Laboratory 10 — lazy symbolic tactical existence

## Motivation

Lab 09 ([CI 46245903151](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46245903151), merged at 4aa6885c3cf3caab6780a89a128333814153f970) verified 528 geometric clauses, 160 grouped prerequisites, 29,952 clause assignments, 68,406 sparse masks, 21,968 win comparisons and 16,476 frontier comparisons. On 5,492 sample positions the direct and symbolic kernels charged 252,238 and 64,132 operations respectively. Symbolic filtering improved 10,000-unit win-mode catalog agreement from 124/132 to 128/132, and threat-mode from 123/132 to 127/132. Static remained at 130/132. Symbolic elapsed time did not consistently beat the direct kernel. Preserve these findings rather than equating charged operations with runtime.

## Frozen semantics and candidates

Derive a separate engine from symbolic-frontier.js blob 3da740ca4fb27cd3e331cff6711bd5a59035c286. Keep the same 528 move/line clauses, grouping, exact tactical frontier values, mate convention, legal moves, opponent-line precedence and budget stop contract.

- Union control: identical to Lab 09, union all candidate move masks before checking legality.
- Lazy: intersect row patterns one word at a time; immediately examine each newly discovered candidate move. Two local seen words prevent duplicate checks. Stop as soon as one legal move produces a mover line without an opposing line. If no such move exists, the scan must exhaust all satisfied clauses. No candidate union array is allocated.
- Paired: precompute the intersection of two adjacent row tables for each 10-bit pattern. Intersect two paired lookups and the fifth row rather than five independent row lookups. The resulting matched words must be identical to Lazy, so their outputs and charged work must agree exactly. Additional typed-array payload is 40,960 bytes; existing row table is 3,200 bytes.

Each candidate scan charges every word intersection, matched-clause expansion and new candidate check. Cache disabled by default; optional exact-key cache tested for collisions and interrupted-miss atomicity. A change in exploration order can change charged work in either direction and completed depth under a finite cap. It cannot change the mathematical leaf value. No claim that all work units cost equal CPU time.

## Prespecified evaluation

- Twelve fresh reachable positions, four each at 8, 16, 24 plies, seeds 0x514c1501/02/03, disjoint under D4/color equivalence from all fixed Lab 01–09 corpora. Replay every opening with the reference rules.
- Deterministic predecessor sample plus 4,096 arbitrary nonterminal two-color positions (seed 0x514c1601). Compare all four probe implementations (frozen symbolic, Union, Lazy, Paired) with independent array legal moves, both sides. Test three frontier modes, cache capacities 1 and 64, color normalization, collision handling, and interrupted-miss atomicity. Preserve any cases where Lazy charges more work.
- At depths 1–3, check exact scores and optimal moves for Union/Lazy/Paired against the independent full-window root oracle. Require exact behavioral agreement of Union with frozen Symbolic and Paired with Lazy. Repeat the latter at 1, 128, 2000, 6000 and 10000 work units, checking all completed depths and retaining depth-zero fallbacks.
- Fixed-depth timing on the twelve fresh positions: Direct, frozen Symbolic, Lazy and Paired, win/threat modes, depth 3, large cap, warm-up, five counterbalanced repetitions (480 measured searches). Report median total time and within-repetition ratios; require all requested depths complete. This compares the same tactical horizon contract, not differing completed-depth results. Shared-runner timings are exploratory, not a controlled hardware study.
- 1,848 known-catalog searches: Shallow static and three symbolic implementations in both tactical modes at 10,000 and 45,000 charged units. Record every result, difficult five-ply agreement, depth, work and elapsed time. Retain all negative outcomes.

## Reproduce

Node 22.16.0:
```sh
node Quixo-Ultra/lab/lazy-frontier-experiment.js dist/quixo-engine-lab-10.json
```

Archive all individual results, source fingerprints and corpus identities. The production game, prior verification gates and historical negative results remain unchanged. No promotion or playing-strength superiority follows automatically.
