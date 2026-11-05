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


## Observed computational-evidence update — 2026-11-05

The source code was tested in successful [reference workflow #42088116545](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42088116545) and in [publisher workflow #42090501954](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42090501954) with **15 executed and passing unittest tests**. The 197,281 depth-four starting-position perft, legal en passant/castling, threefold-history counterexample, 50/75-move distinction, mate outcome, random legal search, 80 layered random DAGs, cyclic retrograde WDL and seeded UCT were exercised. No other proof assistant was invoked.

| Claim | Observed upgrade | What has NOT been established |
|---|---|---|
| P01 finite-tree negamax | Direct textbook induction plus reference testing | No formal proof assistant artifact |
| P02 alpha-beta finite-tree bounds | Standard human-readable bounding argument and differential random tests | Formal verification, complete characterization of all selective engine pruning |
| P03 perft route recurrence | Direct combinatorial argument; exact startpos counts through depth four | Independent implementation of all chess movement rules |
| P04 history-sensitive repetition | Actual legal knight-loop counterexample with claim status comparison | Production TT design fully proving all path-dependent draws |
| P05 TT bound flags | Tested on 80 random finite layered DAG cases and one hand-built transposition | General history-dependent chess TT correctness |
| P06 opening path provenance | Concrete multiroute accumulator; full Volume III route corpus separately archived | All possible opening names/transpositions exhaustively catalogued |
| P07 UCT toy search | Seeded root-choice behavior checked on a two-action zero-sum toy tree | General chess convergence or a full trained AlphaZero reproduction |
| P08 generalized chess complexity | Accurate attribution to [M05] and [M13] | Original EXPTIME reduction independently reproved or fixed 8×8 game solved |

The above are the strongest current evidence levels, not guarantees of external peer review. Exact paper passages remain to be audited.
