# Proof obligations and negative-case catalogue (initial baseline)

| Claim | Conditions | Evidence | Current state |
|---|---|---|---|
| P01: Negamax equals minimax on a finite alternating zero-sum tree | Finite rooted tree, exact terminal values, deterministic negation | Induction on depth specified in Book III | human-checkable proof; tests pending |
| P02: Correctly windowed alpha-beta returns exact root minimax when called with [-∞,+∞] | Finite tree, sound pruning inequalities and leaf values | Inductive alpha/beta invariant in Book III, adversarial differential suite | argument + testing pending |
| P03: Perft(d)=sum perft(d-1) | Rules-defined legal transitions, nonnegative d and stop-at-leaf convention | Definition itself and reference oracle cross-check | definitional, running counts pending |
| P04: position alone is insufficient for repetition claims | Same FEN four-field state, different move-stack history | Construction with knight-shuffle cycle | counterexample expected; execute |
| P05: TT flag EXACT/LOWER/UPPER must preserve window meaning | Fixed finite DAG with path-independent evaluation and state | Differential tests for transposition caching on abstract games | test pending |
| P06: duplicate board nodes can represent multiple historical move orders | Legal transposition graph with explicit path provenance | Lichess Volume III data, plus self-contained crafted transposition | demonstration, execution pending |
| P07: UCT estimate convergence is conditional | bounded stochastic returns and chosen MDP assumptions | Published [M09], not re-proven for general chess | external result, no blanket guarantee |
| P08: generalized chess EXPTIME completeness is not 8x8 game solution | The precise n×n generalization of [M05] | Abstract/bibliography | published result only, underlying proof not rechecked |

**Intended counterexamples:** naïve TT exact-store on a cutoff, ignoring fifty-move/repetition history, treating depth-0 evaluations as game-theoretic outcomes, using a search benchmark at a different engine revision as strength equivalence, equating all NNUE estimates with proofs.

The final ledger must record actual CI observations, including failed tests and corrections.
