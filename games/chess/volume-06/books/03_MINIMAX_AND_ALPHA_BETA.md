# Book III — Minimax, Negamax and the Logic of Alpha-Beta

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. The finite adversarial problem

Let G be a finite rooted alternating two-person zero-sum game tree. Each leaf carries a numeric payoff from the perspective of the player whose turn it would be at that leaf. An interior player chooses a child, and the other player is assumed to choose responses that maximize that opponent's own payoff. The tree may represent a complete game or a search horizon truncated by an evaluation function.

The negamax recurrence is V(v)=u(v) at a leaf, otherwise V(v)=max over children w of -V(w). A sign reversal occurs because the same outcome is favorable to one player precisely when it is unfavorable to the other. A terminal score with a fixed player perspective must be converted before this recurrence is used. A careless implementation that negates a score already expressed from the wrong perspective can pass some symmetric tests and fail others.

A practical chess algorithm at fixed depth d applies this recurrence until depth zero, returning a heuristic E(s) there. This is exact only for that *artificial finite-horizon game* whose leaves have values E, not necessarily for chess played to completion. Shannon's 1950 paper introduced the problem of programming a machine to select moves with computational evaluation [M03, M14]; the older idea of adversarial reasoning acquires an explicit algorithmic recursion.

## 2. The induction proof

**Proposition 1 (finite-tree minimax).** For every vertex of a finite rooted alternating zero-sum tree with well-defined terminal payoffs, the negamax recurrence returns the optimal value for the current player under adversarial optimal play.

**Proof.** Proceed by induction on the height h(v) of the subtree rooted at v. If h(v)=0, the vertex is terminal, so V(v)=u(v), the payoff by definition. Assume the claim holds for all trees of height at most h-1. At an interior node of height h, the current player may choose any child w. After that choice, the opponent becomes the current player of subtree w. By the induction hypothesis, the opponent can secure value V(w) in that subtree, so the original player's value from choosing w is -V(w). The original player can secure the maximum of these available values by choosing a maximizing child. No alternative move can yield a value larger than this maximum against an optimal opponent. Therefore V(v)=max_w -V(w), completing the induction. QED.

The proof's limitations are as important as its conclusion. It does not specify whether a heuristic E is accurate; it does not claim the tree can be explored with available resources; it assumes a fully defined finite tree and adversarial objective. In chess, threefold claims and automatic draws must enter the terminal rules consistently, and a bounded search may stop well before any eventual game result.

## 3. A tiny tree worked by hand

Consider a three-ply example where the root chooses A or B, each child chooses one of two terminal moves. Let the terminal rewards from the perspective of the player at the terminal node be A:[3,7] and B:[5,4]. From child A's viewpoint the available successor utilities are -3 and -7, so its optimal value is -3. From root's viewpoint choosing A is worth +3. Child B has value max(-5,-4)=-4, making B worth +4 to the root. The root should choose B with value +4 in this precise finite toy game.

The example shows why merely choosing the largest visible terminal number fails: an opponent acts between root and terminal. It also tests sign conventions. If a program returns root value 7 or directly sums the child values, it is not implementing adversarial minimax.

## 4. Alpha and beta as bounds

Alpha-beta pruning reduces work by retaining bounds on the value of a node. At a maximizing node, alpha is the best lower bound already found for the maximizing player, while beta is a bound that would make further exploration irrelevant to an ancestor's decision. In negamax form, recursive windows are transformed to (-beta,-alpha) when the side to move changes. If a candidate value raises alpha to beta or above, remaining siblings cannot improve an ancestor's decision under that window.

**Proposition 2 (sound cutoff on a fixed finite tree).** Given a sound window and exact leaf values, discarding siblings once alpha>=beta cannot change the ancestor's minimax decision that made the cutoff relevant. A root call with a full interval (-infinity,+infinity) therefore returns the exact finite-tree minimax value.

**Argument.** A child that makes the bound cross proves the current node is at least as favorable as the ancestor is willing to accept. Any additional sibling can only improve the maximizing current player's choice and cannot reverse the ancestor's already available better alternative. The sign-reversed window transmits this same condition between alternating sides. Induction on the recursion depth yields correctness at each fully resolved window. More rigorous treatment of fail-soft bounds and the historical proof appears in Knuth and Moore's 1975 analysis [M04]; the present text gives the standard inductive bounding argument, not an independently audited republication.

The critical caveat is that a search called with a *narrow root window* may return a lower or upper bound, not an exact value. An engine may call alpha-beta repeatedly with aspiration windows, but it must widen or re-search when the result fails outside the window. Our reference algorithm always uses the full root window to preserve an exact comparison with unpruned negamax.

## 5. Move ordering changes work, not truth

Alpha-beta's pruning depends heavily on move order. If the best move is explored early, subsequent alternatives may be cut off quickly. If poor moves are explored first, the algorithm may inspect much of the tree before discovering a decisive branch. On a fixed finite tree and fixed evaluation, however, a correct alpha-beta implementation returns the same value regardless of move order.

The Codex tests this invariant with natural library order, reversed order, UCI sorting and captures-first ordering. It also compares the unpruned reference with alpha-beta across several legally generated chess positions and depths. These comparisons cannot establish the asymptotically optimal ordering strategy. They do establish whether the implementation respects the finite-horizon minimax semantics on the tested positions.

The classical complexity bounds are conditional on a model of search ordering and branching. A commonly cited best-case improvement is a much smaller explored portion of a uniform tree with perfect move ordering, while the worst case still has exponential growth similar to full search. These are not unconditional formulas for an actual modern engine using selective pruning, transposition tables and handcrafted extensions.

## 6. Checkmate and score arithmetic

Mate scores create another subtlety. If every checkmate leaf simply has a very large score, the search can identify wins without preferring the shortest forced mate. A competitive engine often stores a mate score adjusted by distance to mate and by search ply; transposition tables must then convert the distance representation when the same state is reached from a different ply.

Our reference code deliberately uses a constant plus or minus 10^9 for terminal checkmates and never claims it implements mate-distance optimality. This keeps the finite-game invariant easy to audit. An independent engine would need a clearly specified convention if it wanted to rank equally winning lines by the speed of mate or avoid a loss for as long as possible.

An automatic draw is represented by zero. A claimable draw is represented according to the selected claim convention. Both choices must be included in the exact definition of the objective.

## 7. What a benchmark can and cannot show

If alpha-beta examines fewer nodes than negamax in a benchmark, that observation illustrates a successful cutoff on the chosen workload. But a stopwatch also reflects the cost of move ordering, evaluation calls and Python runtime overhead. It is possible for an algorithm to visit fewer nodes yet run more slowly on a small workload if bookkeeping costs dominate. Correctness and speed are separate experimental gates.

A valid comparative test holds the board, horizon, terminal convention, evaluator and programming environment fixed. It reports medians across warmups and repetitions. It does not present elapsed time from a shared CI runner as a universal performance law.

## Exercises

1. Complete the induction proof of Proposition 1 for a tree with an arbitrary finite number of children.
2. Recalculate the worked two-branch example from the current player's viewpoint at every node.
3. Explain why the negamax child window must be (-beta,-alpha), rather than (alpha,beta).
4. Construct a finite tree in which perfect move ordering produces a cutoff that reversed ordering misses.
5. Explain why a fail-soft alpha-beta return after a narrow-window cutoff cannot be reused as an exact transposition score.
6. Run all four deterministic move orderings and verify that they agree on root value.

**Evidence state:** Proposition 1 includes a complete finite-height induction. Proposition 2 is an explicit standard bounding argument and refers to Knuth–Moore [M04] for a detailed historical proof. Practical tests are evidence for implementations, not machine-checked mathematics.
