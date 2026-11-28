# Seven unresolved mutations after the matched rerun and extra statistical witness

These are not counted as detected. The source offsets refer to the mutation plan. The notes below are hypotheses or scoped analytical observations, not whole-program equivalence certificates.

| File and offset | Mutation | Disposition |
|---|---|---|
| engine.js:9043 | reverse internal move ordering | May affect bounded-budget search performance; no evaluation counterexample in the bounded discovery corpus. Open. |
| advanced.js:5655 | disable positive mate-score TT encoding | Potential semantic error when a positive mate entry is reused at a different ply. No witness in bounded discovery corpus. Open. |
| advanced.js:6163 | remove goal priority bonus | Search-order/performance behavior; exact-depth correctness tests not expected to distinguish all such changes. Open. |
| solve.js:1174 | disable proof-copy DAG deduplication | Bounded-depth output can remain equal; repeated traversal can increase work. Open performance/resource investigation. |
| ultra.js:5470 | weaken initial history-format guard | Later canonical validation still rejects extra fields; missing-field cases may fail differently. Not certified equivalent. |
| benchmark_check.js:477 | change negative terminal move score | For a valid move from a live board, any immediate terminal outcome favors the mover: only own sphere changes and no-move loss concerns the new side-to-move. This negative branch appears unreachable under current rules; no claim about alternate rules or invalid inputs. |
| ultra.js:533 | reverse condition inside unused `id` helper | No invocation found in current module, and the helper is not exported. Scoped static dead-code observation; kept rather than changing coverage denominator. |

Additional detected mutant: league.js:2096, AND-to-OR in upper-tail branch selection. Synthetic 1,200 paired openings, one positive and 1,199 negative, exact tail 1 - 2^-1200 (rounds to 1 in binary64). Mutant underflows to 0; baseline returns 1. This is a statistical test fixture, not 2,400 played games.
