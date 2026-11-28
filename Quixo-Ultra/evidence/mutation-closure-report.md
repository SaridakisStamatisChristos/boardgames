# Quixo Ultra v1.0.3 — mutation closure report

## Scope and outcomes

The exact 128 AST mutants from v1.0.2 were replayed with six new search/proof/tournament regression groups. The full replay finished with 113 kills, nine survivors, and six outer-runner timeouts. All six timed-out mutants then failed isolated assertions: engine-01, engine-07 and bitboard-09 failed bounded VM geometry initialization; engine-10, engine-11 and engine-13 failed lightweight search contracts. No outer timeout is counted as a kill. The closure gate validated 119 kills, nine analytically equivalent survivors and zero unresolved mutants. Raw 92.96875%; equivalence-adjusted 100%. The original 128 identities are unchanged. The other 710 AST candidates were not executed as part of this closure.

## Newly detected survivors

| Mutants | Distinguishing evidence |
|---|---|
| advanced-03, advanced-04, advanced-08, advanced-09, advanced-10, advanced-16 | Depth-five comparisons against array score/move and deterministic search work/TT metrics on two concrete positions. These counters enforce the current deterministic search policy; they are not absolute performance measurements. |
| tactical-05 | Exact forced-win distances and all root actions for both attacker identities against the independent array tactical implementation. |
| studio-03, studio-05, studio-08, studio-12 | Full depth-four rankings fit a fixed 26,000-node envelope; all scores agree with array-only memoized minimax. Deterministic work baseline is 25,037 nodes. |
| tournament-05 | Equal-depth time-budget attempts must retain the latest attempt and its diagnostics, with injected constant clock. |
| tournament-11 | No-symmetry ablation must match explicit symmetry=false advanced engine execution. |
| tournament-13 | Independent seeded xorshift and paired bootstrap percentile calculation on 17 pairs. |
| bitboard-15 | Hypothetical nonterminal board `1111211001012011202111101`, player O. The actual fixture is recorded verbatim in `mutation-closure.test.js`; array and bitboard select (10,20), score -999999, depth 3, 58 nodes; the mutant selects (10,0) and visits 105 nodes. This detects a search behavior regression, not necessarily a worse move. |

## Evidence and gate

- `closure-fixed-manifest.json`: original selection; no resampling.
- `closure-full-replay.json` and `closure-full-replay.txt`: complete fresh 128-mutant replay, including timeouts and all survivors.
- `closure-replay-manifest.json`: exact snapshot source and test inputs of that replay.
- `closure-timeout-replays.json`: six isolated assertion failures with complete logs.
- `closure-survivor-tests.json`: targeted follow-up evidence for all 24 prior survivors (15 new detections, nine equivalent cases remain raw survivors).
- `closure-proof-scope.json` and `../mutation_equivalence.md`: frozen source/evidence hashes and analytical review of nine equivalent cases. The equivalence classification assumes documented legal-input/kernel contracts; it is not external or formal machine certification.
- `closure-gate-results.json`: evidence-checked aggregate results. The historical strict gate is not weakened.
- `closure-core-and-curated.txt`: 84 test groups, eight-module coverage gate and 22 curated kills from the initial core replay, before all subsequent edge tests. `closure-new-tests.txt` and `closure-startup-and-small-search.txt` cover all 11 new test groups separately.

## Scope limitations

No executable production JavaScript or puzzle data was changed. The footer was updated and the standalone bundle rebuilt and checked. No new cross-browser/persistence/heap run is implied. The generic runner was hardened after the full replay; closure rests on the captured full replay plus explicit isolated retries, not a second full campaign of the revised runner. GitHub repositories unchanged.
