# Book II — Counting and Exploring Chess Game Trees

*The Mathematics and Algorithms of Chess · original technical draft*

## 1. Trees, positions, paths

Suppose we start from a legally specified chess position s and follow every legal move to depth d. A *search tree* has one node for every move sequence, even if two sequences reach the same resulting board position. A *position graph* can merge some of those nodes when their states are equivalent under a declared equivalence relation. They are not the same mathematical object.

If the branching factor were the constant b at each interior node, there would be b^d paths at depth d and a total of (b^(d+1)-1)/(b-1) nodes when b differs from 1. This is an elementary model, not a fact about every chess position: some nodes have very few legal moves, some have dozens, and many end before depth d. It is easy to derive large numbers from b^d and then mistakenly announce an exact count of chess positions. The former is a simplifying growth estimate; the latter is a difficult combinatorial census.

There are at least four quantities worth separating: number of legal move *routes*, number of distinct canonical board configurations, number of distinct history-sensitive legal states, and number of game outcomes. Each addresses a different research question. Increasing search depth adds routes, but two routes can transpose to one board. Exact game histories can remain distinct even when the static board is shared.

## 2. Defining perft

The widely used move-generator test perft counts the number of legal leaf paths at exactly a specified depth. Set P(s,0)=1. For positive integer d, P(s,d)=sum over m in L(s) of P(T(s,m),d-1). When a state has no legal successors and d is positive, the sum is zero. This recursion is a definition rather than an unproved theorem.

**Proof of the path-count identity.** Every legal path of length d has exactly one first legal move m. Paths beginning with different first moves are disjoint. For any fixed m, removing the first move gives a one-to-one correspondence between length-d paths with first move m and length-(d-1) paths from its successor. Therefore the number of all length-d paths is the sum of these successor counts. This is a complete finite combinatorial argument, independent of chess-specific heuristics.

Perft ordinarily measures the move generator, not tournament adjudication. If a game has reached a claimable repetition, one can still ask how many legal piece movements exist from its board geometry. The Codex implementation does not stop because a player could claim a draw. That convention must be stated, because a "game path until legal termination" counter and perft are different computations.

## 3. Known starting-position counts

The standard initial chess position has exactly twenty legal first moves under orthodox rules. Its perft sequence for depths zero through four is 1, 20, 400, 8,902 and 197,281 respectively. The included reference implementation recomputes these counts through the installed chess rules library and explicitly tests the exact integers.

At depth one the count is easy to inspect manually: each of eight pawns can move one or two squares, giving sixteen moves, and each knight has two choices, giving four more. At depth two, Black has twenty responses after every legal opening move in this particular starting position, hence 20×20=400. At depth three, this uniformity fails because legal move counts differ with opening sequences and pawn contacts. The number 8,902 must be established by enumeration or a more detailed combinatorial partition of the move tree, not by assuming the branching factor remains twenty.

These are counts of *routes*, not assertions that each leaf is a different board or that 197,281 is the number of legal chess positions. An opening graph with transpositions may have fewer distinct keys than source move orders. Volume III of this Codex illustrates how named opening routes can share positions while retaining distinct historical labels.

## 4. Search-growth bounds

For a finite tree of maximum branching B and maximum depth d, the number of nodes is at most 1+B+...+B^d, provided B is a valid bound for every node in the specified domain. This is a direct count: at depth k there are no more than B^k nodes, by induction. Such a bound is exact only in the extreme full tree.

We must not substitute a typical or average chess branching factor for the required maximum and then call the result a proof. A measured average can be useful for predicting runtime on a documented corpus. The difference is that a universal bound must cover rare positions with high legal mobility as well as typical middlegames.

A different question is the asymptotic complexity of generalized chess, in which the board size and sometimes piece rules vary with input parameter n. Fraenkel and Lichtenstein's 1981 paper proves EXPTIME completeness for a *specified natural generalization* [M05, M13]. This statement is about a family of inputs that grows with n, not about the fixed finite game played on the standard board. It would be a category error to deduce from EXPTIME completeness alone the game-theoretic value of the initial 8×8 chess position.

## 5. Depth does not imply understanding

A complete move enumeration can certify a path count while saying nothing about which opening move is good. A legal-move generator knows how a piece can move; an evaluation or minimax system must define a goal and compare outcomes. More search nodes do not automatically produce more strategic understanding, especially if the evaluator rewards the wrong features.

Conversely, perft's relative simplicity makes it a powerful correctness gate. If a bitboard engine claims to implement all legal moves but fails a well-known perft count, one or more transitions are likely wrong. Common bugs include castling through attacked squares, en-passant king exposure, promotions to non-queen pieces and incorrect restoration of rights after search.

Perft is not by itself a complete proof that every possible move is generated correctly. A set of tests covers only specific positions and depths. A robust generator also needs targeted adversarial test cases, randomized legal histories, independent validation and ideally formal reasoning about each piece type's legality conditions.

## 6. A reproducible benchmark is more than a stopwatch

The algorithm's mathematical recursion provides a model of the number of operations. The elapsed time also depends on programming language overhead, object allocations, cache behavior, CPU frequency and the process environment. Comparing a Python recursive perft with an optimized compiled engine without reporting that distinction would be deceptive.

The Codex benchmark harness records Python version, python-chess version, host CPU label, number of repetitions, warmup count, median and upper-tail latency. It deliberately measures both an unpruned finite-depth oracle and an alpha-beta reference using the same board, evaluator and runtime. An observed speed ratio is not a theorem about asymptotic improvement, nor evidence of state-of-the-art strength.

## 7. Counting as the foundation of falsification

The chief intellectual lesson is that discrete combinatorics gives chess programming reproducible questions. One can say exactly what a move route is, exactly what depth means and exactly what must be counted. Small depth does not make the task trivial, but it makes it independently testable. That testability is a foundation for more sophisticated algorithms.

An attractive search strategy that fails legality or count checks is not acceptable simply because it occasionally selects strong moves. Chess software is an intersection of rules, mathematics and engineering; each supplies a different route to falsification.

## Exercises

1. Prove the perft recursion by partitioning paths according to their first move.
2. Explain why the full tree's number of nodes differs from the count of distinct board positions.
3. Derive the maximum-node formula for B=1 separately from B>1.
4. Give a legal scenario in which two sequences can transpose yet retain different move histories.
5. Compare a mathematical worst-case complexity claim with an empirical branching estimate on a chosen opening dataset.
6. Run the reference perft implementation from depths 0–4 and document software/version and measured counts. Do not extrapolate the result to the number of states in chess.

**Verification:** exact starting-position perft counts and the push/pop restoration invariant are tested in GitHub CI. The simple combinatorial identities are proved by finite partition arguments. Published generalized-chess complexity is attributed to the original 1981 research, not re-proven here. [M05, M13]
