# Engine Laboratory 09 — symbolic tactical preimages

## Verified predecessor and motivation

Lab 08 ([run 46245318173](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46245318173), merged at 81a045fce793c0cc34c23a3e380f753ef035f07f) passed the exhaustive single-color line census (33,554,432 masks), 5,584 direct and 22,336 cached comparisons, 4,188 frontier comparisons and 1,848 catalog searches. Direct bit-parallel scanning reduced observed 45,000-unit threat-mode catalog time from 332.72 to 184.94 ms. The cache's benefits were inconsistent; the static engine still solved 130/132 and 132/132 puzzles at 10,000 and 45,000 units. The direct threat frontier solved 123/132 and 129/132. Preserve those negative results.

## Exact symbolic filter

For each of 44 possible move geometries and each of 12 winning lines, compile the mask of prior mover-owned cells required to produce that line. The inserted cell requires no prior mark; every other cell has one unique source. Thus a line after a geometric move is equivalent to a subset test on its preimage mask. Group identical masks, associating each with a two-word move bitset. For each of five rows and each of 32 row patterns, precompute the satisfied partial clauses. Intersect the five row lookups, expand the surviving clauses, and union their move sets. This yields exactly the geometric mover-line candidates, before legality and simultaneous-line precedence. Test only those moves for enemy ownership at the selected cell and opposing lines after the shift. No opponent win may be suppressed by the filter.

The engine inherits the Lab 07 tactical horizon and Lab 08 line predicate. No tactical score changes, heuristic approximation or new game rule. Cache disabled by default; optional cache preserves exact keys and interrupted-miss atomicity. Charge every five-row word intersection, matched-clause expansion and candidate legality/opposing-line test to the same budget as regular search; this work unit differs in cost from the previous per-move probe. Preserve incomplete-iteration behavior. Do not equate work units to equal CPU time.

## Prespecified evaluation

- Independently construct source-label shifts for all 528 move/line pairs. Verify each compiled preimage and enumerate all assignments of its required cells, with unrelated cells all empty or occupied. Compare the independent array shift with the bitboard shift.
- Exhaustively compare complete candidate move bitsets over the 68,406 single-color masks containing at most five marks; additionally check 16,384 fixed-seed arbitrary masks and empty/full boundary masks. This is not exhaustive verification of the full two-color game.
- Generate six fresh reachable positions (10 and 24 plies, seeds 0x514c1201/02), disjoint under D4/color equivalence from all prior fixed Lab 01–08 corpora. Combine with the predecessor's deterministic sample generator and 4,096 arbitrary nonterminal two-color positions. Compare both sides' immediate-win existence against independent array rules, all frontier modes against the independent leaf oracle, and explicit simultaneous-line precedence. Check interrupted-cache-miss behavior.
- Compare direct and symbolic engines with the independent full-window root oracle at depths 1–3; preserve static behavior. Repeat symbolic budget searches at 1, 128, 2000, 6000 and 10000 work units and check every completed depth.
- Run 1,320 known-catalog searches: Shallow static, direct and symbolic win/threat at both 10,000 and 45,000 work units. Counterbalance order; record exact solution agreement, difficult five-ply agreement, depth, work and elapsed time. Preserve negative results.

Run with Node 22.16.0:
```sh
node Quixo-Ultra/lab/symbolic-frontier-experiment.js dist/quixo-engine-lab-09.json
```

This experiment does not establish held-out playing strength or controlled speed superiority. No production changes or automatic promotion. Previous verification gates remain intact.
