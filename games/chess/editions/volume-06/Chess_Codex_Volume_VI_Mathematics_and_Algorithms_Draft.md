# The Mathematics and Algorithms of Chess
## Chess Codex VI — original ten-book research textbook

Computationally tested draft, not a solution of chess, not formally machine-verified and not peer-reviewed.

---

# Book I — Chess as a Formal State Machine

*The Mathematics and Algorithms of Chess · Chess Codex VI · original technical research draft*

## 1. A game is more than a picture

An orthodox chessboard can be drawn as an eight-by-eight array of sixty-four squares, each empty or occupied by one of twelve colored piece types. That is a useful representation of geometry, but it is not a complete representation of a legally playable state. To decide which moves can happen next, a program also needs to know whose turn it is, what castling rights survive, and whether an en-passant capture is available. To settle certain draw claims, it needs part of the earlier move sequence. A diagram might identify a geometric configuration; a rules engine needs a *state*.

Define a play prefix as h=(m_1,...,m_t), starting from a specified legal initial position. A history-dependent state is s(h)=(B,t,c,e,r,k,H), where B is piece placement, t is side to move, c castling rights, e the en-passant right, r the halfmove clock, k the fullmove number, and H a sufficient representation of the relevant previous positions for repetition. The fields are not all independent; for example, B,t,c,e can be derived by legal replay from h. Keeping them separate is a software-design choice that facilitates efficient move generation.

The transition function T(s,m) is defined only when move m belongs to the legal-move set L(s). Unlike a permissive move function that might leave a king attacked, T enforces rules. Every legal transition switches the side to move. A checkmated player has no legal move and faces a loss; a stalemated player has no legal move but the game is drawn. That difference cannot be decided by the mere number of moves available unless the presence or absence of check is also established. [M01]

The reference implementation delegates L(s) to python-chess, itself independently developed and documented [M02]. This is an oracle for integration tests, not a claim that the Codex implements a fully independent move generator in Python.

## 2. Three distinct notions of identity

The first useful identity is *diagram identity*: two positions have identical colored pieces on the same squares. The second is *position identity under the rules*: side to move and relevant special rights must agree. The third is *game-history identity*: the past must also be sufficient to determine repetition and claimable-draw obligations. These equivalences must not be confused.

As a compact first approximation, the opening atlas may use the first four FEN fields: piece placement, side to move, castling rights, and the relevant en-passant field. The resulting key helps recognize transpositions. It intentionally omits the halfmove and fullmove counters and also does not encode the history of earlier repeated positions. Therefore it can unite two openings that reach a strategically equivalent configuration but are *not interchangeable* in a search algorithm that assesses the right to claim a draw.

**Counterexample.** Start from the initial position and repeat the four halfmoves Ng1-f3, Ng8-f6, Nf3-g1, Nf6-g8 twice. The diagram and position identity have returned to the initial state. However, the history has seen that position three times, giving the player to move a possible claim. A newly initialized board reconstructed solely from the same four-FEN key has no such history, and cannot establish that repetition. The two computational objects may have identical static key and different terminal/claim semantics. The CI test constructs both and compares their claim statuses.

This distinction is not merely philosophical. A transposition table that stores a claim-dependent score under a key insensitive to the history may retrieve it at an unrelated node with different draw rights. An engine may use safeguards, special repetition logic or exclusions. The reference search in this book deliberately avoids making an unsound caching assumption.

## 3. The duality of move legality and termination

The basic legal move relation is determined by current board geometry and rights, but a game terminal result may involve more than legal moves. The official FIDE Laws taking effect in January 2023 make an important distinction in Article 9: threefold repetition and 50-move situations are generally *claimable*, whereas fivefold repetition and a sequence of 75 moves by each player without pawn movement or capture produce an *automatic* draw, subject to checkmate precedence. [M01]

This has an immediate modeling consequence. Consider a position with a rook and kings, no checkmate, after 100 halfmoves without pawn move or capture. If the player makes no claim, a model of automatic endings cannot equate this unconditionally with a terminal draw. A parameter claim_draw=True may choose the simplified game model in which an available draw claim is assumed exercised; a parameter claim_draw=False treats only automatically declared outcomes as terminal. These are different optimization problems, even from the same board.

A strong implementation must separately account for what rules *permit*, what a player might *claim*, and what a software training environment *automatically declares*. The value function under one convention need not equal the value under another. Authors who announce a solved subgame without defining its draw convention have not fully specified the mathematical problem.

## 4. Formal properties of transitions

For an orthodox full state, a legal move transition is deterministic: if s and m are fully specified and m is legal, T(s,m) is uniquely determined. This follows from the rules prescribing one result for a chosen legal move, including promotion choice. Nondeterminism appears in the *opponent's choice* of the next move, not in execution of a given move.

Determinism does not mean reversibility. A push/pop implementation may reverse an action because it saved prior rights and captured pieces, but the physical action of a pawn advance is not invertible from the new diagram alone. A castling right forfeited by moving a king cannot be reconstructed from the resulting piece locations. Therefore reversible search code either stores a stack of change records or copies the full state.

A practical invariant is: for every legal sequence prefix h and a legal move m, if an implementation performs push(m), pop(), the original board state and history must be restored exactly. This includes en passant, castling, underpromotion, clocks and repetition stack. The test harness exercises legal move sequences and verifies the final FEN and move stack after exploration.

## 5. Formally defining a value

Let the terminal utility u(s) be 1 for a win for the player to move, 0 for draw, and -1 for loss, under a particular stated set of rules. A true game-theoretic value would require considering all possible legal continuations, including every opponent decision, under the specified draws. It is not obtained merely by evaluating a position with a heuristic.

In a practical finite-depth algorithm, we often instead return an arbitrary integer function E(s) at depth zero. Such an evaluation can count material, mobility, king safety or a learned network output. The recursive number is then a finite-horizon *model value*. The distinction between terminal game truth and heuristic score is foundational for every subsequent algorithm in this volume.

The executable reference uses a material count with positive values for white or black relative to the player to move: pawns 100, knights 320, bishops 330, rooks 500, queens 900. These coefficients are an explicitly chosen teaching heuristic and are not mathematical facts about chess. Checkmate is represented with a large signed integer for testability. Equal material alone does not imply a drawn position.

## 6. Critical thought experiments

A program merges two nodes because they show the same piece arrangement. Is that a valid merge for opening classification? Perhaps, if side and rights also agree. Is it a valid merge for legal move generation? Not unless special rights are preserved. Is it a valid merge for draw-sensitive search? Not unless the relevant history is included or independent draw handling makes the merge sound.

An analyst calls a 100-halfmove state a forced draw. Ask whether they mean an available claim, an automatic draw, a player-optimal decision to claim, or a program that always claims. These are not the same proposition. The technical quality of an argument often turns on naming its assumptions before doing any calculation.

## Exercises and verification

1. Specify the shortest complete state record sufficient for legal move generation without repetition claims. Defend every included field.
2. Give two different legal histories with identical opening-graph keys but different threefold-claim status. The included tests implement the knight-shuffle example.
3. Explain why a legal-ply counter and a halfmove clock measure different quantities.
4. Prove that a fully specified legal move has exactly one successor under fixed orthodox rules.
5. Identify a mistake made by storing history-sensitive exact search scores under a four-field FEN key.

**Source and proof status:** move and draw rules follow the FIDE handbook [M01]; python-chess APIs follow the independently maintained reference manual [M02]. The uniqueness argument for the deterministic transition is a short direct deduction from those rules, not a machine-formalized proof. Source-page auditing of scholarly articles is not claimed.


---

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


---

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


---

# Book IV — Transposition Tables, Zobrist Hashing, and State Equivalence

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. Memoization seems simple until the semantics matter

A search tree repeats work whenever different legal move sequences reach the same relevant future problem. Caching a result and reusing it is a natural optimization. It is also a source of some of the most subtle correctness errors in chess engines. Before writing a cache, one must decide what precisely makes two states equivalent and what kind of result the cache claims to hold.

For a finite, deterministic, path-independent directed acyclic game graph, node identity can be sufficient. If the same node reappears from two parent nodes and its evaluation and legal successors are identical, a stored exact value is safely reusable. For orthodox chess, however, the possibility of a draw claim may depend on the move history, and search depth can change the finite-horizon problem. A cache whose key omits those dependencies is not automatically sound for every search convention.

One principle governs the entire subject: **memoization is valid only when the cached value is a function of the cache key and declared parameters.** If two states share a key but have different true values under the specified search semantics, no choice of hash function can repair the logical defect.

## 2. From states to bitstrings

A chessboard can be encoded as multiple bitboards. For each piece/color combination, a 64-bit mask identifies occupied squares; additional bits encode side to move and special rights. Bitboards support fast intersections, shifts and occupancy calculations, but a full chess state includes metadata beyond geometric occupancy.

Zobrist hashing [M06] associates independent pseudorandom bitstrings with pieces on squares and other state features. A position hash is formed by XORing the bitstrings corresponding to present features. If a piece moves from a square, XORing the old feature key removes it, and XORing the new one adds it. The identity x XOR x = 0 makes incremental updates convenient.

**Proposition.** If a feature-set hash is defined as XOR of the fixed per-feature keys, and a state transition replaces feature subset A by B, then the new hash equals old_hash XOR XOR(keys(A)) XOR XOR(keys(B)), after excluding features common to both descriptions.

**Proof.** Substitute the definition of the old and new sets. Features present in both cancel because each key appears twice. Removed features remain after one XOR with their old occurrence, and added features appear once. Commutativity and associativity of XOR complete the result. This is a purely algebraic identity; it says nothing about collision freedom.

The distinction between algebra and probability matters. Zobrist hashing produces a compact identifier but is not a mathematical injective encoding of all legal states. Different states can share the same finite hash value, especially when the number of possible states exceeds the hash range. The well-known birthday approximation for n independent uniform 64-bit hashes gives pair collision probability of roughly n(n-1)/2^65 when n is small enough for the approximation. Actual collisions depend on key generation and state structure; this heuristic is not a cryptographic security claim.

## 3. Exact, lower and upper bound records

Alpha-beta search can stop before evaluating every child of a node. Its returned number is therefore not always an exact minimax value. If a node fails high against beta, its value is known to be at least the cutoff threshold; if it fails low, the evaluation is bounded from above relative to the original alpha. A transposition table must preserve that distinction.

Typical records carry a key, searched depth, numerical value, a flag such as EXACT, LOWER or UPPER, and often the best move. An exact record can close a search request when its search conditions match. A lower-bound record can raise alpha; an upper-bound record can lower beta. If those adjusted bounds cross, the search can return immediately. Otherwise a new exploration is needed.

**Counterexample to naïve caching.** At a narrow window of [0,1), suppose the first searched child proves a score of +4 and the algorithm stops. It is sound to store a lower bound of at least +4, but not to claim that +4 is the exact minimax value: an unexplored sibling could score +20. Reusing +4 as an exact value under a different root window can change which move is chosen. The toy-game implementation stores flags explicitly and tests against an unpruned finite-tree oracle.

Depth is another dependency. A result from a two-ply search with heuristic evaluation cannot be treated as an exact four-ply result solely because the geometric position matches. In many engines a stored value is usable only when the record's search depth and the search's other conditions satisfy a carefully specified bound. Selective reductions, mate-distance conventions and quiescence conditions complicate the comparison further.

## 4. History and repetition are not optional details

Consider two move sequences returning to the same visible initial board. One reaches it for the first time; another reaches it for the third time. If the current player can now claim a draw, the path histories affect the value of the position under a model that permits such claims. A four-field FEN graph key does not record the number of repetitions.

The code provides a conservative full-history teaching key consisting of the current FEN and the entire move-stack sequence. This is deliberately expensive and not recommended as a competitive engine design. It exists to make the missing dependency visible: two transposed positions may be equal for move-generation purposes and unequal for search-value caching.

Advanced chess engines may use repetition detection outside the main hash table, exclude history-sensitive draws from certain entries or mark them as path-dependent. Those are engineering choices that require their own invariant. Our reference orthodox-chess minimax and alpha-beta procedures use no transposition caching, so the tests do not make unsupported claims about sophisticated draw-sensitive TT correctness.

## 5. DAGs, cycles and what a cache must remember

An opening graph can contain a repeated board key reached via several paths. In a directed acyclic graph with path-independent values, memoization may reduce the cost of a recursion from the number of tree paths to roughly the number of distinct nodes and edges, provided the exact same subproblem is reused. This complexity improvement assumes each cached computation is valid at each appearance and ignores hash lookups and storage overhead.

A graph with cycles introduces a different problem. A naïve recursive memoized search may repeatedly revisit an unresolved node. Marking a node as visited is not the same as establishing its game-theoretic value. Cycle-aware algorithms, such as win/draw/loss attractor propagation, treat strongly connected regions explicitly. Book VII develops a finite-graph retrograde method under a defined infinite-play-as-draw convention.

A transposition table in a bounded game-tree search can still be useful with cycles when the engine's state, repetition and depth rules are handled correctly. But an algorithm must first define whether a previously visited node represents a proven value, a current recursion path, or merely an already scheduled computation.

## 6. Replacement and the cost of finite memory

A useful TT has finite capacity. When different states map to the same bucket, the implementation must select which record to keep or replace. Policies may prefer deeper entries, more recently useful entries, exact bounds or principal-variation moves. There is no universal optimal policy independent of workload and hardware.

The performance objective includes more than raw hit rate. A table might hit frequently but return bounds too weak to reduce search. Larger records consume cache bandwidth and memory; smaller records can collide more easily or omit essential flags. Measuring the net effect requires controlled workloads and reproducible binary configurations.

This volume's Python demonstrator intentionally favors inspectability over efficiency. It does not advertise a competitive replacement policy or Zobrist bitboard engine. Its purpose is to make correct bound semantics and the dangers of path dependence testable.

## 7. Engineering tests and exercises

1. Prove the XOR update proposition for a piece capture that changes side to move and castling rights.
2. State conditions under which a node's exact search result is a pure function of a geometric board key.
3. Construct a fail-high window that returns a valid lower bound strictly smaller than the actual minimax score.
4. Explain why a transposition key that is sound for legal move generation may be unsound for terminal draw logic.
5. In a finite DAG, count the number of distinct nodes and full legal paths. Predict which figure better describes an exact memoized computation's asymptotic subproblem count.
6. Modify the toy transposition table to store a search-depth field and derive a safe retrieval rule. Test both shallower and deeper requests.

**Evidence:** the XOR identity is proved algebraically. The flag semantics are implemented and differentially tested against an exact toy DAG oracle. Original hashing provenance is [M06]; correctness of draw-status equivalence is constrained by [M01–M02]. No machine proof checker or global TT performance claim is invoked.


---

# Book V — Iterative Deepening, Quiescence and the Horizon Problem

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. Why a fixed boundary can mislead

A bounded search reaches a frontier at which it must assign a numerical score without exploring the full game. If a recapture is one move beyond that frontier, a naïve evaluator can count an extra piece as gained even though the opponent has an obvious forced response. The problem is not that minimax is mathematically wrong. Minimax is exact for the finite-horizon model it is given; the problem is that the artificial frontier fails to reflect the real tactical situation.

This is the **horizon effect**: the search may choose moves that postpone an unfavorable consequence beyond its depth. An engine might prefer a series of checks that does not eliminate a threat, or a material capture that looks attractive at a shallow horizon but fails after a routine recapture. A mathematical solution requires either extending the search where strategically necessary or improving the evaluation. Neither is free.

The teaching reference intentionally stops at a fixed depth and applies a material evaluator, making such errors possible by design. It is a useful baseline precisely because students can find counterexamples and explain what the model is missing.

## 2. Iterative deepening as an anytime procedure

Instead of searching directly to target depth D, an engine can search successively to depths 1,2,...,D. This is iterative deepening. At each completed depth it has a legal current best move and a principal variation under the specified search rules. Under a time limit, the system can return the best result from the last fully completed iteration rather than an arbitrarily incomplete deeper search.

There appears to be a computational paradox: the shallow searches repeat work. Yet their results can improve move ordering at the next depth. In alpha-beta, a better first move can cause early cutoffs, potentially making the additional searches worthwhile. The balance is workload-dependent. One cannot prove that iterative deepening is faster than every direct-depth implementation under every move order.

A robust iterative-deepening implementation records which iteration actually finished. A partial deeper search may return a fail-high bound or an incomplete principal variation. Promoting that provisional result to a final exact depth-D answer without a clearly defined interruption policy would violate the evidence contract.

## 3. Principal variation and stable ordering

At each completed root search, the principal variation is a sequence of moves selected by the search as best under its available evidence. It is not necessarily unique and may change sharply with depth. Sorting candidate moves so that the previous iteration's best move is searched first often improves the chance of useful alpha-beta cutoffs.

Capture and check heuristics are common secondary ordering signals. But a forcing move is not automatically a good move. Poor sacrifices can produce many useless branches, and quiet defensive moves can be the only correct continuation. Good ordering is empirically useful when it predicts cutoffs on a specific workload, not because it transforms a heuristic into a theorem.

Opening books and transposition tables can also supply likely moves. Their information may come from observed games or prior search results. Both need provenance: a historically popular move does not imply it is objectively strongest, and a shallow old search result can be misleading when the current search is deeper.

## 4. Aspiration windows: narrow first, re-search when necessary

A previous iteration's evaluation can suggest a small interval around the expected result of the next search. Searching with this **aspiration window** may prune more aggressively than a full interval. But if the value lies outside the narrow window, the result may only establish a bound. The engine must widen the window or re-search to obtain an exact result.

For example, suppose the previous depth returned +20 centipawns and the next iteration searches in [0,40]. A fail-high response cannot be taken as an exact +40; it tells the caller that the score is not contained in the attempted interval in the relevant direction. The next search may reveal a much larger score, a mate, or a very different principal variation.

The test is procedural: the aspiration algorithm must agree with a full-window baseline after all necessary re-searches. A benchmark that counts only the first narrow search but not the correction passes artificially exaggerates its efficiency.

## 5. Quiescence search

One practical response to the horizon effect is to continue exploration at tactically unstable leaves. A simple quiescence search may examine forcing captures rather than return immediately from a static evaluation. If a position is in check, however, restricting successors to captures is unsound: a legal escape may be a quiet king move or a block. A robust routine must handle all legal evasions when in check.

Another subtlety is **stand pat**. In many quiescence algorithms, the static evaluation acts as a baseline before tactical continuations. But stand-pat is not valid when the side to move is in check, because the player cannot choose to pass. Treating a checked king's static score as a legal alternative can produce a wrong value. The recursive game still requires an actual legal move.

Quiescence is not equivalent to a complete tactical solution. Quiet promotions, non-capture threats, discovered attacks and sacrifices that do not immediately regain material can all be missed by simple capture-only extensions. Including every forcing continuation can create new computational costs and difficult termination rules. A prudent book must present quiescence as a selective search method with explicit counterexamples.

## 6. Search reductions and pruning beyond alpha-beta

Modern high-performing chess engines employ techniques more selective than a plain minimax tree: various move reductions, pruning conditions, extensions and learned or tuned ordering information. These improve practical speed but weaken the simple guarantee that every depth-D branch was fully explored under the same leaf evaluator.

A textbook should not call a heavily selective engine's output the mathematically exact depth-D minimax of the unpruned game tree. To analyze correctness, one must specify what is omitted and under which assumptions the omitted branches cannot affect the result. In most real engine systems the evidence is empirical strength testing rather than a universal proof that no tactical counterexample exists.

Null-move pruning is an especially useful cautionary case. It uses a counterfactual pass move to estimate whether a position is already sufficiently strong. But a player cannot legally pass in chess, and zugzwang positions can make passing beneficial compared with being forced to move. The method is consequently conditional and can be unsound if applied without careful safeguards.

## 7. An experimental design

To test iterative deepening, choose a reproducible set of positions with varied tactical properties. Record the engine version, exact search parameters, node budgets and elapsed time. Compare final root values at the same achieved full-window depth whenever that comparison is semantically meaningful. Measure failed aspiration windows and the cost of every re-search.

For quiescence, curate positions in which a capture is immediately recaptured, in which the player is in check and only a quiet evasion works, and in which a quiet promotion is the principal threat. A method that improves one category while failing another should report both outcomes. Evaluating only attractive examples teaches the wrong lesson about algorithmic reliability.

A performance test cannot by itself establish correctness. The safest workflow first compares against a stronger reference on tractable cases, captures counterexamples and only then optimizes. This is why the Chess Codex begins with its small unpruned oracle.

## Exercises

1. Construct a position in which a two-ply material search favors a capture that loses a piece at the third ply.
2. Show why iterative deepening can improve move ordering even while repeating shallow work.
3. Explain why a narrow aspiration-window failure is a bound, not an exact score.
4. Construct a checked position in which all legal evasions are quiet moves. Why would capture-only quiescence fail?
5. Describe a zugzwang endgame where a null-move argument is invalid.
6. Design a benchmark recording all iterative passes and each aspiration re-search, not merely the fastest successful iteration.

**Evidence:** this book is a formal and critical specification of techniques. The executable reference implements finite-depth search and ordering, not production quiescence or pruning optimizations. No unimplemented algorithm is described as verified code. Original alpha-beta analysis is [M04]; current Stockfish benchmark cautions are [M08, M12].


---

# Book VI — Evaluation Functions, Calibration and Neural Representations

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. What does a centipawn mean?

A chess engine often reports a numerical score expressed in centipawns. It is tempting to regard a score of +100 as a measurement of an objective one-pawn advantage, or to interpret +300 as a guaranteed three-pawn win. That is incorrect without specifying the engine's evaluation function, search depth, position, side-to-move viewpoint and possible score normalization.

An elementary hand-crafted evaluator can assign each piece a material coefficient. In the Codex's executable example, a pawn is 100 units, a knight 320, a bishop 330, a rook 500, and a queen 900. The current player's material balance is the sum of values of friendly pieces minus enemy pieces. This is not a theorem that a rook is exactly worth five pawns in every position. A pinned rook, a passed pawn near promotion and a nearly checkmated king illustrate why context changes practical value.

**Counterexample to arithmetic literalism.** Suppose White is up a queen but Black threatens a forced mate in one. A static material evaluator reports White's material advantage; exact terminal search or correctly extended tactical analysis may find the position lost. The material score was not "wrong" relative to its own definition. It was an insufficient proxy for the true decision objective.

## 2. Evaluation as a model under constraints

A heuristic evaluator is a model that maps states into numbers. It can encode material, mobility, pawn structure, king shelter and piece coordination. Different feature representations emphasize different regularities and may generalize differently outside their development data.

The correct model contract specifies what the score is meant to predict: outcome probability under a particular player distribution, expected utility under a policy, a relative ranking among candidate moves, or a handcrafted teaching measure. Without that specification, it is impossible to judge calibration. A score intended to rank moves is not automatically a probability, and a probability trained on one player population may not transfer to another.

The finite-depth search composes the evaluator with adversarial continuation choices. A good evaluator can still produce weak moves if search misses forcing lines; a poor evaluator may temporarily be compensated by deeper search on simple positions. Search and evaluation errors therefore interact, and experiment must separate their contributions.

## 3. Symmetry and sign conventions

For a symmetric zero-sum game representation, one useful invariant is that changing the perspective from the current player to the opponent should reverse the sign of the outcome, when the underlying state transformation is defined consistently. The code uses side-to-move material balance, which respects this convention for the same piece placement with opposite side-to-move.

This does not imply that simply toggling the side-to-move field creates a legal reachable board in every case. Castling rights, en passant and check status may make a fabricated state invalid. Testing evaluation symmetry therefore requires carefully constructed legal states or explicitly abstract values.

A chess engine that confuses a fixed-White score with a side-to-move score can make systematic sign mistakes when applying negamax. This is an unusually easy bug to disguise: the program may still produce legal moves and apparently plausible evaluations in positions with few captures, until a decisive test exposes the inversion.

## 4. Feature interaction and calibration

A linear evaluator has form E(s)=sum_i w_i phi_i(s), where phi_i are features and w_i are coefficients. This form is interpretable in the sense that each feature has a visible weight, but it cannot automatically model every interaction. Two bishops may have different value in an open versus blocked position, a pawn weakness may be compensated by activity, and king exposure may matter much more when queens remain.

Adding nonlinear interactions can improve flexibility but reduces the direct interpretability of individual coefficients. A learned function can capture patterns difficult to hand-code while remaining opaque about which local change caused its preference. Neither representation is intrinsically guaranteed to be accurate.

For empirical calibration, collect positions with a defined outcome label or a trusted reference evaluation, partition data so related game positions do not leak between training and test, and measure both ranking performance and error. If the same game appears in training and test through many nearby positions, apparent accuracy can be inflated by overlap. Test on intentionally different openings, phases and material distributions.

A "confidence score" in chess is not trustworthy merely because an evaluator outputs a precise decimal. Uncertainty needs an empirical meaning supported by validation across the relevant deployment distribution.

## 5. Neural-network evaluation and NNUE

Modern chess software can use neural networks to evaluate positions. Stockfish introduced NNUE evaluation into its principal engine line in 2020, retaining alpha-beta/PVS search rather than discarding traditional game-tree algorithms [M11]. The hybrid design is an instructive refutation of a false dichotomy between "brute force" and "learning."

NNUE's efficient update mechanism exploits changes between nearby board positions during search. A network can be expensive to evaluate from scratch yet relatively efficient to update when only a few pieces move. But the actual speed/quality tradeoff depends on network architecture, compiler, CPU instructions and software revision. Stockfish's own documentation cautions against treating nodes-per-second numbers as directly comparable indicators of strength across different engine versions [M08, M12].

A principled comparison should hold the opponent set and playing conditions fixed, report the network hash and engine revision, and separate positional-evaluation cost from search quality. A slower engine in nodes per second can still select better moves if each evaluated node is more informative.

## 6. Mate scores, bounded scores and scales

Checkmate is not just another large material imbalance. Many engines reserve a special mate-score range to distinguish forced results from ordinary evaluations. If mate distance is represented, the score convention must account for the path length and the viewpoint. Otherwise two transposed paths to the same board can yield inconsistent cached values.

The Codex reference uses an intentionally simple constant for terminal mate outcomes. This proves neither the shortest-mate property nor the strongest move in every game. It gives a clear unit test: a checkmated player to move must receive a large negative score regardless of remaining material.

Different engines may normalize displayed scores differently. Converting their output to probabilities requires an explicit calibration mapping, not a universal fixed conversion. A publication should report raw search metadata and the exact interpretation used before making quantitative claims.

## 7. Mistaking correlation for explanation

A learned model might associate a rook on an open file with favorable outcomes. That statistical relation is not a causal proof that placing a rook on an open file is correct in every position. The defender may have a stronger tactical operation; the rook may be trapped on its file; the apparent advantage may have arisen from a different imbalance.

The distinction mirrors Volume IV's strategy textbook: a measured geometric feature can support a strategic hypothesis, but that hypothesis requires its own analysis and counterexamples. Neural scores can inspire explanation; they cannot by themselves establish historical intellectual priority or chess-theoretic necessity.

## Exercises

1. Evaluate the same material count from both players' perspectives. State exactly when a sign change should hold.
2. Construct a position in which material advantage and immediate terminal outcome disagree.
3. Define an empirical calibration experiment that avoids train/test leakage between related positions.
4. Explain how alpha-beta and NNUE can coexist within one engine. [M11]
5. Explain why comparing nodes per second across engine revisions is not enough to compare playing strength. [M08, M12]
6. Identify which parts of a model's accuracy claim are empirical and which parts might be proven as mathematical properties of its representation.

**Evidence:** code contains only simple material evaluation plus terminal outcomes, not a trained NNUE model or published prediction calibration. The primary developer sources [M08, M11, M12] support the relevant implementation history and benchmarking caution.


---

# Book VII — Retrograde Analysis, Exact Game Graphs and Tablebases

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. Forward search is not the only direction

Forward search asks what can happen from a chosen position. Retrograde analysis starts from states with known outcomes and works backward to classify states that lead to them. This reversal is especially powerful for endgames with a restricted number of pieces and for finite combinatorial games.

To understand its mathematical basis, begin with a finite directed graph G=(V,E). A directed edge (v,w) means the current player may choose action leading from state v to state w, and the move transfers control to the opponent. Each terminal vertex is classified as win (+1), draw (0) or loss (-1) **from the point of view of the player whose turn it would be at that terminal**. This perspective convention must remain fixed in code.

In a tree, one could evaluate all terminal outcomes with minimax and propagate numbers toward the root. In a graph with cycles, that recursion may never finish. Instead, retrograde analysis tracks which states are already proved to be winning or losing and treats unresolved cyclic regions as draws under a specifically stated rule.

The supplied algorithm works on **an arbitrary finite directed graph** with designated terminal outcomes and the convention that indefinitely avoiding termination yields a draw. It is a teaching model, not a direct probe of Syzygy files and not automatically the same as FIDE tournament rules.

## 2. Winning and losing attractors

The governing rules are simple.

A nonterminal vertex is a **win** if it has *at least one* successor that is a loss for the opponent. A nonterminal vertex is a **loss** if *all* its successors are wins for the opponent. Any vertex that cannot be proved winning or losing after exhaustive propagation remains a draw, provided indefinite play is counted as a draw.

A queue-based implementation begins with all terminal wins and losses. For each classified child, it examines predecessors. If the child is a loss, any as-yet-unclassified predecessor becomes a win. If the child is a win, one more possible defense has been eliminated from its predecessor; when every successor of that predecessor has become a win, the predecessor becomes a loss. Draw terminal nodes do not themselves force a predecessor's classification.

This asymmetry is crucial. **One** losing child is sufficient to prove a predecessor winning, because the current player can choose it. But **one** winning child does not prove a predecessor losing, because other choices might survive. A losing classification requires the exhaustion of every alternative.

## 3. Proof of soundness in a finite reachability game

**Proposition.** Under the rules above, every vertex labeled win by the attractor algorithm admits a strategy forcing the opposing player into a loss terminal in finitely many moves; every vertex labeled loss has every legal move leading to a vertex at which the next player can force a win.

**Proof by induction on queue propagation order.** Terminal outcomes satisfy the claim by definition. Suppose all previously classified vertices satisfy it. If a predecessor v is labeled win because some child w was a proved loss, the player at v chooses the move v→w, after which the opponent confronts the losing state. By the induction hypothesis, this produces the required forced result. If v is labeled loss, the algorithm has observed every legal successor w being classified as a win for the next player. Whatever move the current player makes, the opponent receives a winning position and follows its already established strategy. Thus v is losing. Induction completes the argument for every propagated win or loss.

The remaining states require a separate draw argument. Suppose no remaining state can force an opponent loss. At such a state, the player can avoid choosing a previously classified winning successor whenever an alternative unclassified or terminal-draw successor remains, or else the algorithm would have marked the state as losing. Following such choices indefinitely stays in unresolved states or eventually reaches a draw terminal. Under the stipulated convention of infinite play as a draw, the unclassified region is drawable. This reasoning depends on finiteness and the stated terminal/loop rules; it is not a proof of every chess tablebase interpretation.

## 4. A concrete game graph

Let a terminal state L be a loss for its player to move, and W a terminal win. A state A with one legal action to L is winning, because its current player forces the next player into a loss. A state B with its only action to W is losing. Now add C and D with edges C→D and D→C, and no terminal edge. Both are draws under the declared endless-play convention.

The graph can also have a position E with a choice between W (bad for the player moving to W) and C (endless play). E is not losing: the player can choose the drawing region. Any engine that labels E lost because it has a successor with a win for the next player has mishandled the universal quantifier in the loss condition.

The Codex test suite constructs this example, checks propagated WDL labels, and supplies cycle cases. This test proves that the implementation computes the specified outcomes on those examples; the proof above establishes the general graph rule under its assumptions.

## 5. How true chess tablebases differ

Endgame tablebases cover carefully specified piece sets and encode perfect-play results relative to a rules convention. **Syzygy** provides categories such as WDL under the 50-move rule and a distance-to-zeroing measure often called DTZ. The python-chess documentation explicitly distinguishes winning, losing and drawn positions from *cursed wins* and *blessed losses*, which can arise when a nominally winning or losing continuation cannot be converted within the 50-move rule's requirements [M07].

This is more nuanced than a three-valued graph solver. A position may be won in unconstrained chess but drawable if a player correctly invokes a draw claim at the proper moment. A move that brings checkmate quickly is not necessarily the one minimizing DTZ, and minimizing the next reset distance is not the same as minimizing moves to mate.

A zeroing move is a capture or pawn move that resets the relevant halfmove clock; some tablebase conventions handle checkmate similarly as a terminal zeroing outcome. A tablebase using DTZ must be interpreted in the context of the counter and current rule. Simply looking at whether DTZ is positive or negative, without reading the probe conventions, can produce incorrect advice.

## 6. Claimable and automatic draws

The FIDE Laws make 50-move draws ordinarily claimable and 75-move draws automatic; similarly, threefold can be claimed and fivefold is automatic [M01]. Thus a complete game state cannot always be reduced to the piece placement of a tablebase position. Even a seven-piece endgame can have a move history that affects repetition claims.

A probe may assume an endgame state reached immediately after a pawn move or capture, or encode special conditions about the halfmove counter. The exact interpretation is documented by the tablebase interface [M07]. A textbook that reports "tablebase says win" must also state the rule convention and whether the outcome can be realized without a draw claim.

Syzygy data files have their own distribution requirements and checksums. The reference algorithms in this volume do not ship binary Syzygy tables; the exact Volume II endgame production project already provides a separately scoped tablebase study. Here the emphasis is on understanding the mathematical logic behind retrograde classification.

## 7. Complexity and termination

Let V be the set of states and E the set of directed edges. With adjacency lists, reverse-edge lists and a remaining-successor counter, the simple WDL attractor procedure requires O(|V|+|E|) graph traversal after building the graph. Each vertex is classified at most once and each directed edge is inspected only a bounded number of times. This is a graph-algorithm bound, not a claim that enumerating all physically legal chess endgame states is inexpensive.

The memory requirement is also O(|V|+|E|) for an explicit stored graph. Larger tablebases use symmetry, compression, carefully arranged indexing, and other engineering techniques. Their design requires separate proof and benchmarking. A small exact graph solver serves as a conceptual correctness oracle, not a competitive compressed tablebase generator.

## 8. Exercises and proof obligations

1. Prove that one losing successor suffices for a winning predecessor but one winning successor does not suffice for a losing predecessor.
2. Analyze the cycle C↔D under both an endless-play-is-draw convention and a rule imposing a fixed move cap. How must the state change?
3. Explain why a three-valued WDL label cannot represent every Syzygy WDL50 category.
4. Distinguish distance to a zeroing move from distance to mate and give a qualitative scenario where the shortest strategies differ.
5. Analyze why a halfmove counter and repetition history may affect an otherwise identical endgame diagram.
6. Derive the O(V+E) propagation bound and state the cost of explicitly materializing the full game graph.

**Evidence status:** the attractor rules and soundness argument are complete under the finite-graph model; the Python implementation is tested on cyclic/draw and forced win/loss examples. No claim that this program solves standard chess, generates seven-piece tablebases or verifies all Syzygy files is made. [M01, M07]


---

# Book VIII — Monte Carlo Planning and Learned Search

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. When exhaustive search is not the only approach

Minimax and alpha-beta reason about possible adversarial continuations. Monte Carlo methods instead use sampled trajectories to estimate the consequences of choices, allocating computation where it seems most informative. Sampling can be especially appealing when a game or planning problem has very large branching and when exact evaluation at every successor is prohibitively expensive.

A sample-based method must be understood statistically. It does not ordinarily certify the true best move with a finite number of rollouts. An estimate may be biased by rollout policy, exploration schedule, unequal sampling of branches or mistaken assumptions about the reward process. A strong technical textbook must distinguish convergence results under stated assumptions from empirical playing strength in a real chess engine.

The classical **UCT** algorithm was introduced by Kocsis and Szepesvári in 2006, applying upper-confidence ideas to tree planning. The published work analyzes conditional consistency and finite-sample properties in particular finite-horizon or discounted Markov decision-process settings [M09]. These results cannot simply be transferred as a theorem about arbitrary full chess under adversarial rules, finite hardware and a neural evaluator.

## 2. A bandit at each decision node

A multi-armed bandit models repeated choices among alternatives with uncertain reward distributions. A common upper-confidence expression is:

U(a) = Q(a) + c sqrt(ln N / n(a)).

Here Q(a) is the observed mean reward for action a, N is a suitable parent visit count, n(a) is the number of times the action was tried, and c controls exploration. The second term is large for rarely sampled actions, encouraging exploration, and shrinks as evidence accumulates. The formula is a selection heuristic whose theoretical properties depend on the chosen problem model.

At an adversarial node, the sign of exploitation must reflect whose turn it is. If rewards are stored from the root player's perspective, the opponent should prefer actions with *lower* root reward. Adding a positive exploration bonus is still appropriate, because the opponent also needs to investigate uncertain choices. An implementation that maximizes root reward at both players' turns models a cooperative game rather than a zero-sum opponent.

The included UCT demonstrator stores payoffs from the root perspective and multiplies the exploitation term by +1 on root-player levels and -1 on opponent-player levels. The test suite confirms that a fixed-seed toy problem concentrates visits on the genuinely winning root choice. It does not claim that a few hundred simulated samples guarantee a correct chess move.

## 3. Selection, expansion, simulation and backup

A basic Monte Carlo tree search repeats four conceptual operations. First it selects a path using current tree statistics. Next it expands an unvisited successor. It then runs a simulation or obtains a value estimate for the reached state. Finally it backs the observation up along the visited path, updating visit counts and cumulative returns.

These phases should not be conflated. The policy used to sample outcomes can differ from the policy used to choose which branch to explore, and both can differ from the final policy used to play a move. A rollout distribution can be systematically misleading if it plays unrealistic replies: a sharp sacrifice might win against random defense but fail against accurate calculation.

The Codex example uses deterministic seeded randomization for its expansion choices and terminal outcomes in a finite toy tree. It reports root child counts and sample mean rewards, which can be reproduced under the same seed. It does not include a neural network, policy training, batched GPU inference or sophisticated chess legality.

## 4. Sampling under a zero-sum payoff convention

Suppose the root chooses between A and B. Move A leads directly to a terminal state that is a loss for the next player; B leads directly to a win for the next player. The correct root utilities are +1 for A and -1 for B. In a model with finite rollouts, the sample means should converge toward those values and the winning move should accumulate more visits under a sensible exploration policy.

This example is deliberately easy. It verifies reward sign handling and selection logic but does not demonstrate competence on long tactical chess trees. More difficult problems require the sampling procedure to find rare defensive replies, handle long delayed rewards, and avoid overconfidence about moves never sufficiently investigated.

A surprising statistical failure can occur when an attractive line has high average rollout return only because the opponent was sampled weakly. Against a strong adversarial opponent its value may be far lower. This is one reason sample policies and value networks must be evaluated on adversarial test sets, not only by average success against a casual rollout policy.

## 5. UCT versus PUCT

A learned policy can provide prior probabilities for which actions appear promising. Variants often called **PUCT** combine those priors with visit counts and a confidence bonus, guiding search toward actions a model expects to be useful while retaining exploration. Their exact formula and constants vary across implementations and publications, so a reader should not infer a universal algorithm from the acronym.

The central design choice is how to balance a model's prior belief against new evidence from tree search. A biased prior can focus computation productively when it is accurate; it can also delay discovery of an important move that the model underrates. Search therefore interacts with evaluation uncertainty in a way quite different from simply sorting moves once by a static heuristic.

AlphaZero's 2018 paper describes a system that learned from self-play and combined a deep network with tree search across chess, shogi and Go [M10]. The research establishes a major engineering milestone under its published conditions. It does not imply that modern chess search is exclusively Monte Carlo: Stockfish's NNUE development illustrates a successful neural evaluator integrated into alpha-beta search [M11].

## 6. Selection bias, uncertainty and stopping

Once a stochastic algorithm selects actions based on observed rewards, the data it collects become adaptively biased toward the currently attractive options. A naïve confidence interval that assumes fixed independent sampling may no longer have its advertised coverage. Theoretical analysis of adaptive bandit algorithms addresses these conditions through appropriately designed bounds; a textbook should not recycle a standard independent-sample formula without checking the assumptions.

Stopping matters. A method that performs 100 rollouts has much weaker evidence than the same method with millions, but more simulations do not automatically repair a mis-specified game model or reward orientation. The result also depends on the fraction of compute spent exploring defensive replies. The most effective verification compares sample-based recommendations with exact minimax on small fully enumerable toy games, then tests harder cases against stronger independent reference searches.

No stochastic experiment, regardless of its sample size, becomes a mathematical proof unless the domain of uncertainty and proof method are explicitly satisfied. A numeric score with six decimal places can still be an uncertain estimate.

## 7. Hybrid algorithms and the false dichotomy

The modern field should not be narrated as "classical calculation replaced by neural intuition." Tree search and learned evaluation are different computational components. One may use alpha-beta with a neural evaluator; another may use MCTS with a learned prior; another may use handcrafted or tabular values at the end of a search. Each design reflects tradeoffs among computation, data, explainability, hardware and robustness.

The important educational question is which components have independently validated behavior and which rely on empirical generalization. The rule engine should always produce legal moves. The search should respect the specified perspective and reward. The value estimator should be assessed out of sample. The final move-selection mechanism should be tested in conditions matching its intended use.

## 8. Experimental exercises

1. Derive the exploration bonus and explain why it decreases as n(a) increases.
2. Construct a two-step zero-sum toy game where an implementation that maximizes root reward at every level chooses an incorrect move.
3. Hold the seed fixed and compare UCT root statistics for 10, 100 and 1,000 rollouts. Report the actual observations, not an assumed trend.
4. Design a rollout policy that overestimates a dubious sacrifice because the opponent fails to find the only defense.
5. Explain how a learned prior can help and also harm early search allocation.
6. Distinguish UCT's published conditional consistency result from a claim that any modern chess engine will be optimal after finite simulations.

**Evidence:** [M09] supplies original UCT literature and [M10–M11] supply contrasting learning/search architectures. The executable module demonstrates only finite toy-tree UCT with seeded rollouts and explicit sign handling, not a chess-strength benchmark or a formal convergence checker.


---

# Book IX — Opening Graphs, Transpositions and the Algebra of Move Orders

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. Why a list of lines is not a graph

A chess opening book is often organized as a tree of move sequences. Each line begins at the standard starting position, and named variations branch when players choose different legal moves. This presentation is natural for reading, but it duplicates positions that can be reached by multiple move orders. A **transposition** occurs when different histories reach the same relevant chess position, even though the paths taken were different.

A rooted tree contains each route as a separate branch, regardless of geometric overlap. A transposition graph identifies positions according to a chosen equivalence relation and connects them with labeled moves. The equivalence can reduce duplication, but it also removes information unless path provenance is preserved separately.

This tradeoff matters especially in a historical opening encyclopedia. A single board position can appear in several named move orders, and those names describe instructional and literary traditions as well as chess geometry. Merging the board nodes should not destroy the historical identities of the routes by which that node was reached.

## 2. Defining the position equivalence relation

Let h be a legal history from the starting position. Define K(h) as its current legal board position's first four FEN fields: piece arrangement, side to move, castling rights and the relevant en-passant field. We write h1 ~ h2 if K(h1)=K(h2). Equality of these keys is reflexive, symmetric and transitive; therefore ~ is an equivalence relation on the set of legal histories for which K is defined.

**Proposition.** The relation ~ partitions the legal histories into disjoint equivalence classes of positions.

**Proof.** Every history has the same key as itself, satisfying reflexivity. If the key of h1 equals that of h2, equality also holds in reverse, giving symmetry. If K(h1)=K(h2) and K(h2)=K(h3), then K(h1)=K(h3), giving transitivity. An equivalence relation by definition partitions its domain into classes. This is a complete elementary proof, but it establishes nothing about history-dependent draw-value equivalence.

The warning is essential. Two histories in one K-class can have different halfmove clocks and different repetition histories. Therefore the partition is appropriate for a given opening-structure purpose but not necessarily for a chess search value. Graph construction must record its equivalence contract rather than referring vaguely to "identical positions."

## 3. A legal transposition example

From the ordinary initial chess position, consider two move orders:

Route A: 1.Nf3 d5 2.d4 Nf6.

Route B: 1.d4 Nf6 2.Nf3 d5.

Both are legal and reach the same board arrangement with Black and White having made the same moves in different orders. Neither sequence contains a capture or promotion. The castling and en-passant rights are also the same in the final position, and the side to move is White. Consequently both routes share a four-field FEN key.

This can be tested computationally by playing the two sequences with an independent legal move generator. The equality does not tell us whether earlier book authors gave the lines identical names, and it does not prove that both routes have equal practical value against all intervening alternative choices. A historical player could have met different possibilities along the way.

Transpositions can also depend on the status of en-passant rights. A seemingly identical piece placement can have a different immediate legal capture if the prior move was a two-square pawn advance and an enemy pawn is positioned to take en passant. A naïve graph keyed only by piece placement would merge these legally distinct nodes.

## 4. Edges, labels and multiplicity

A directed opening edge should be represented as (source_key, move_uci, target_key). Two source records can document the same edge. One may derive from a named opening catalogue, another from a game PGN, and another from an independently annotated study. The graph should count the edge once if its geometric identity matches, while preserving all source witnesses in an associated provenance list.

There are several different counts: number of named source lines, number of route moments, number of distinct position nodes, number of directed position/move transitions and number of published study records. These values cannot be substituted for one another. A dataset containing 10,000 named-route exercises can represent far fewer than 10,000 distinct boards because one position is repeated in many histories.

Volume III's verified opening graph provides a concrete production precedent. Its catalogue legally replayed 3,865 opening-name records, obtained a canonical graph of 7,983 board nodes and 8,192 documented directed edges, and selected 10,000 route-moment exercises representing fewer unique positions. Those are *observed historical dataset counts* from that volume, not universal constants of chess opening theory.

This Book IX module includes a small provenance-aware edge accumulator. It maps the pair (position_key, next_uci_move) to the list of observed source-route identifiers and ply locations. No real-world source line is invented merely to reach a target count.

## 5. Graphs can have cycles

Opening trees are often visualized as expanding away from the initial position, but a full legal state graph can contain cycles. Knights can leave and return; pieces can maneuver while reproducing a familiar configuration; and history-dependent repetitions can occur. If the key omits the clocks and move history, the graph may contain directed cycles even if individual *annotated opening paths* are limited to a modest number of plies.

A directed acyclic graph (DAG) permits topological ordering and simple dynamic programming. A graph with cycles generally requires fixed-point semantics, cycle detection, or an explicit horizon for recursive computations. One should not call a complete chess state graph a DAG merely because an opening-line database happens to list paths in increasing move number.

For a bounded-opening model, it may be useful to expand nodes by both canonical position key and depth. This creates an unrolled search structure that distinguishes the same position reached at different plies. Such a structure can be acyclic in the depth coordinate even while preserving shared geometry across layers.

## 6. The value of route context

A player learning an opening does not study only a terminal board. The move order determines which alternatives the opponent could have chosen before the final position was reached. A named variation may be distinguished by the opportunities it offers or avoids en route to a transposition.

For example, two ways of developing a knight and advancing a pawn can reach the same final diagram but face different intermediate pawn captures, checks or gambits. A route-based exercise can ask whether an alternative opponent response was available earlier. A state-only exercise cannot answer that question without reconstructing the path.

Thus a robust opening encyclopedia should keep both representations: a canonical board graph for transposition analysis and individual route histories for historical naming and practical move-order study. Compressing the latter away would lose information that often constitutes the purpose of opening instruction.

## 7. Algebra and data engineering

Let R be the multiset of documented route observations. Define the support of R as the set of distinct observed (source_key, move, target_key) triples. Adding a duplicate observation increases multiplicity but not support size. This simple set-versus-multiset relation explains why a source corpus can grow while the underlying graph remains unchanged.

A database schema can enforce a unique composite key on (source_position, move, target_position), while a separate relation stores source identifiers, edition details and route indices. Such a separation supports reproducible counts and prevents historical attribution from being accidentally transferred from one move order to another.

When a graph edge leads to a new position key, a mechanical legality check should replay the move and recompute the target. Imported SAN must be parsed relative to the source board; UCI provides an unambiguous move encoding once the board and promotion choice are known. Normalization should retain castling and en-passant semantics.

## 8. Exercises

1. Formally prove that equality of canonical four-field FEN keys is an equivalence relation.
2. Replay the two legal move orders in Section 3 and independently check their final canonical keys.
3. Explain why equal board keys do not establish equal threefold-claim status.
4. For a catalogue of 100 route observations sharing 15 unique transitions, report separately the number of observations and distinct graph edges.
5. Construct a graph whose board-position nodes form a cycle even though the source lines are finite prefixes.
6. Design relational tables that preserve a canonical position and multiple original opening names without duplicate-count inflation.

**Evidence:** the equivalence-relation proposition is proved by the properties of equality; the transposition is independently replayable. Graph count evidence for Volume III is specific to that earlier published computational dataset. The exercise route module is original code, not a new 10,000-position opening catalogue.


---

# Book X — Reproducibility, Falsification and the Limits of Chess Algorithms

*The Mathematics and Algorithms of Chess · original technical research draft*

## 1. The algorithm is not its benchmark

An algorithm has a defined contract and mathematical properties. A program is a particular implementation of that algorithm under a programming language and runtime. A benchmark is an empirical measurement on one workload, one machine, and one execution environment. Mixing these categories produces unreliable research.

For example, alpha-beta pruning can be proved to preserve finite-tree minimax under sound bounds. A Python implementation can be tested against an unpruned oracle. A GitHub Actions runner can measure the time taken by each algorithm on several positions. These are three different claims: mathematical soundness, observed program correctness on samples, and observed speed in a specific environment.

A study becomes credible when each conclusion is explicitly matched to the strongest evidence that supports it. A benchmark win cannot repair a correctness bug. An inductive proof that an algorithm is correct cannot guarantee that one implementation is fast. A successful unit test does not imply full functional coverage.

The Chess Codex adopts an evidence ledger precisely to prevent these promotions of confidence across unrelated categories.

## 2. Problem contracts before optimization

To benchmark a search algorithm meaningfully, define the task before testing alternatives. What is the input? A legal FEN alone, or a board with historical move stack? What is the output? A best move, a score, a legal-move count, a WDL classification, or a set of sampled policy values? What is the objective? Exact finite-depth minimax, maximum playing strength under a time control, or minimum latency for evaluating a batch?

The resource model is equally important. Is memory bounded? Can computations cache between queries? Is initialization included? Are openings or tablebase files already loaded? Are all algorithms using the same evaluator and game rules? Without answers, reported speedups can reflect non-equivalent work.

For this textbook's reference benchmarks the tasks are deliberately narrow. The perft baseline counts legal depth-d paths with no draw adjudication. The minimax and alpha-beta baselines evaluate the same legal states under the same material heuristic, terminal convention and depth. Both run in the same Python process with python-chess as the rules library. This creates meaningful semantic equivalence even though it does not reproduce the performance characteristics of a production C++ engine.

## 3. Correctness oracles and differential testing

When the expected result is known, an oracle can reject incorrect implementations. The initial chess position's perft counts offer a direct move-generator oracle for small depths. A simple unpruned negamax supplies a finite-horizon value oracle against which a pruning algorithm can be compared. A retrograde graph solver can be checked against hand-constructed win/loss/draw examples with known results.

Differential tests are especially useful for complicated optimizations: change one mechanism, run both implementations on the same generated inputs, and compare outputs. If the optimized version disagrees with the trusted baseline, preserve the smallest counterexample and inspect it before continuing to optimize.

The provided tests generate multiple legally reachable chess states through seeded move sequences and compare alpha-beta values against negamax across depths and move orders. For abstract game DAGs, the tests create many small layered graphs with transpositions and verify exact equality between a simple oracle and a bounded transposition-table search.

A passing test suite does not establish universal program correctness. It establishes that the implementation survived the tested cases. Its value lies in revealing assumptions and creating regression guards, not replacing a proof.

## 4. Counterexample-guided refinement

An algorithm that is claimed correct should be attacked with the smallest relevant adversarial examples. For game search, examples include a mate at the depth boundary, a move order that delays discovering a cutoff, a narrow-window fail-high result, and two histories with the same board placement but different repetition rights.

For a transposition table, test exact versus lower/upper flags and depths smaller than the stored record. For retrograde WDL, test a cycle with a drawing escape, a forced loss whose every successor is winning for the opponent, and a winning position with exactly one losing successor for the opponent. For Monte Carlo planning, test whether the opponent's move selection reverses the reward orientation.

The counterexample should be recorded in a form another researcher can replay. A UCI move sequence and full FEN establish a chess state. A small JSON edge list and terminal payoffs establish an abstract game. A random seed helps reproduce generated cases, but the individual minimized witness should also be preserved because library versions may change the random-generation process.

This style of research is deliberately adversarial toward one's own preferred algorithm. The purpose is to discover failure before claiming success.

## 5. Mathematical evidence states

One useful classification is to treat each algorithmic claim as proposed, specified, analyzed, surviving attempted refutation, empirically validated, proved, or formally verified. The order is not a universal pipeline; mathematical proof and empirical benchmarking address different propositions. A program can be mathematically justified yet untested in its implementation, or extensively tested yet lacking a proof of global correctness.

For example, the finite-tree negamax recurrence includes a direct induction proof in Book III. Its Python implementation is tested against toy cases and compared with a rule oracle. Neither action produces a machine-checked formal proof. A claim of formal verification would require an actual proof assistant or model checker validating the relevant theorem with no admitted obligations. Such a checker is not included in this edition.

For a published complexity result, like the EXPTIME completeness of a specified n×n chess generalization, the source literature [M05, M13] supports its attribution. This volume does not reproduce the full reduction or certify it independently. The reader should therefore distinguish a published theorem whose proof lies in a cited source from a new proposition proved in the current manuscript.

## 6. Benchmark protocol and uncertainty

A robust benchmarking record names the benchmark and its exact workload; reports runtime/compiler/library versions; records hardware and operating system; specifies seeds, warmups, repetitions, cache state and threading; and preserves machine-readable samples or summaries. It also reports failures rather than dropping slow or incorrect cases from the output.

The benchmark harness supplied with this volume records wall-clock nanosecond measurements after warmups, reports the median and an empirical upper percentile, and writes a JSON record with the host CPU label, Python version, chess library version and GitHub runner commit. It also writes a Markdown summary and SHA-256 checksum for the results.

**Important limitation:** shared CI runners do not guarantee CPU isolation, constant frequency or stable thermal behavior. Seven measurements per workload are enough to show an order-of-magnitude difference in a teaching experiment, not to support a 0.3% micro-optimization claim. Stockfish's benchmark guidance recommends substantially more repetitions for small engine changes and warns that nodes per second vary across versions and networks [M08, M12].

Benchmark data are not extrapolated to the strength of a chess engine, the number of legal positions, or the possibility of solving chess.

## 7. Failures to avoid

**False exactness.** A finite-depth score is exact under its explicit evaluator but not necessarily a true game value. An alpha-beta fail-high is a lower bound unless a full-window re-search establishes exactness.

**False state identity.** A four-field FEN key is useful for an opening graph but incomplete for history-sensitive repetition and draw claims.

**False external validity.** A toy UCT success does not show that an MCTS program plays strong chess. A few depth-three search timings do not predict behavior at depth thirty.

**False proof status.** Passing tests, finding no counterexample or citing an unpublished intuition is not formal verification.

**False novelty.** Recombining known techniques into a new implementation can be useful engineering without constituting a new algorithmic invention. Novelty requires comparison with current prior art and defensible contribution boundaries.

**False publication completeness.** A technically coherent first edition still needs source-page checks, code review, proof auditing, typography inspection, rights review and, for a claim of research-quality benchmarks, independent replication.

## 8. Complexity of generalized chess

One of the most important limitations concerns what it means to "solve chess." Standard 8×8 orthodox chess is a finite, completely specified game under a finite-state interpretation that incorporates draw rules. In principle its value is a mathematically well-defined proposition, but computing that value from the initial position is a far more demanding task than solving small toy trees or tablebase endings.

Fraenkel and Lichtenstein showed that a natural family of generalized n×n chess problems is EXPTIME-complete [M05]. This demonstrates hardness as board size grows under that generalization. It does not imply that the initial 8×8 game is a draw, a white win or a black win. Nor does it establish that the particular source code in this Codex is a full strategic solution.

Shannon's foundational 1950 research and its historical archive [M03, M14] likewise show why chess became a computational research problem. It remains important to distinguish the size of a speculative search tree, the difficulty of a generalized decision problem and the exact outcome of one fixed initial position.

## 9. An accountable engineering release

A publication-ready algorithmic book should have a fixed source revision, a complete build command, exact dependency versions, independent test evidence, visible negative results, downloadable artifacts and checksums. Each proof statement should list assumptions, and each benchmark claim should point to recorded measurements. Reproducing the report must not require trusting an author's confidence.

The Chess Codex series now has four exercise atlases, a historical intellectual-history draft, and this mathematical capstone. Their evidence contracts intentionally differ. They should not be collapsed into a single metric of "40,000 solved chess problems" or "six peer-reviewed volumes." The mathematical edition is valuable only insofar as its examples can be independently checked and its limitations remain explicit.

## 10. Final problems and research agenda

1. Specify a full benchmark contract for comparing two chess search algorithms with different implementations but identical input and output semantics.
2. Construct and minimize a move-history counterexample to a board-only draw-status transposition key.
3. Explain why a 64-bit hash is a useful index but not an injective proof of state equality.
4. Classify the evidence state of negamax's finite-tree proof, the tested Python reference, the toy UCT demonstrator, and generalized-chess complexity research.
5. State the extra independent experiments required before a claim of improved real-world chess strength could be made.
6. Derive a testable research question that connects opening-transposition graphs to history-safe search. State assumptions that would falsify the approach.
7. Design a programme for external scholarly peer review of the book's original mathematical arguments and technical source citations.

**Evidence statement:** the reference implementations, test suite and benchmark harness are inspectable and executed through CI; human-checkable direct proofs are printed where given. No global chess solution, independent contemporary peer review, formal theorem-prover success or state-of-the-art engine claim is asserted.


---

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


---

# Chess Codex VI — mathematics, computation and audit method

## Computational contract

Reference rules: orthodox chess, including legal en passant and castling rights, standard promotion, checkmate, stalemate and claimable/automatic draws as specified by [M01]. Historical moves and engine search shall not be represented as proven winning when they are only bounded finite-depth calculations.

**Finite-depth scores.** Let E(s,p) be an integer static score from the perspective of player p to move at leaf state s. For nonterminal s, V_d(s) is computed recursively by V_d(s)=max_{m in legal(s)}[-V_{d-1}(T(s,m))], with a terminal score adapted to the current side-to-move. This is the algorithmic value of the **finite search horizon with leaf evaluator E**, not the mathematical value of an entire unrestricted game.

## Rules and history

FIDE Article 9 distinguishes a draw that can be **claimed** after the 50-move or threefold threshold from an **automatic** draw after 75 moves or fivefold occurrences. A repeated geometry can have a different draw-claim status under different move histories. FEN includes halfmove counters but not the full path history; table entries keyed only by piece placement can be unsound for history-sensitive search.

We intentionally compute a safe exact *tree search* with a copy of the complete board history for reference behavior and limit transposition caching to clearly declared pure finite DAG examples. The safe reference search does not use speculative TT in history-sensitive orthodox chess.

## Bounds and complexity

For uniform branching b and full-width depth d, a tree may have O(b^d) nodes. Real board positions exhibit variable branching, terminal states and move-order effects. Alpha-beta pruning preserves exact minimax **for a fixed finite tree under sound bounds**; the number of nodes differs enormously with move order. No asymptotic claim is derived from a few benchmarks.

The abstract minimax suite uses integer leaf values, legal fixed edges and well-founded finite trees. The binary invariant for negamax is that changing the player to move negates the previous player's value in the stated zero-sum model. In a chess engine the evaluation and history inputs must respect that viewpoint.

## Distribution / rights

Source journal articles are linked, not copied. Original diagrams/code/proofs and benchmark outputs are independently authored. Bibliographic records are identified at the *title/abstract/index* level; there are zero claims of exact page-level primary-text audit until such reading happens.

The books and computational code are new original teaching materials; final publisher licence and scholarly editorial sign-off remain open.

## Verification levels

PROPOSED → SPECIFIED → ANALYZED → SURVIVING → EMPIRICALLY_VALIDATED; PROVED requires a complete direct argument; FORMALLY_VERIFIED requires a real formal checker run without admits. Our CI Python tests can support empirical validation, not formal proof. When a textbook presents a fully stated inductive proof it is **human-checkable**, not machine-certified.


---

# Verified bibliography and qualification index

These records point to original publishers, official rules and developer documentation. Checking online metadata is not the same as complete page-by-page scholarly inspection. All precise original-text page claims remain outside this initial verification pass.

## M01 - FIDE Laws of Chess taking effect 1 January 2023

**Author/institution:** FIDE.
**Type:** normative_rules.
**URL:** https://handbook.fide.com/chapter/e012023.
**Documented scope:** Article 9 draw claims vs automatic draws and Article 3 move legality.
**Evidence inspected:** institutional full text online checked.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M02 - Core documentation, python-chess 1.11.2

**Author/institution:** python-chess.
**Type:** implementation_manual.
**URL:** https://python-chess.readthedocs.io/en/stable/core.html.
**Documented scope:** legal moves, repetition versus claim, outcome interfaces.
**Evidence inspected:** online API reference checked; exact local runtime must be checked.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M03 - Programming a Computer for Playing Chess (1950)

**Author/institution:** C. E. Shannon.
**Type:** published_original_research.
**URL:** https://doi.org/10.1080/14786445008521796.
**Documented scope:** Philosophical Magazine 41(314), 256-275, March 1950.
**Evidence inspected:** bibliographic and abstract metadata checked; source body not independently fully audited.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M04 - An analysis of alpha-beta pruning (1975)

**Author/institution:** D. E. Knuth and R. W. Moore.
**Type:** published_original_research.
**URL:** https://doi.org/10.1016/0004-3702(75)90019-3.
**Documented scope:** Artificial Intelligence 6(4) 293-326; correctness and complexity analysis.
**Evidence inspected:** journal abstract and bibliographic metadata checked, no complete paper audit.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M05 - Computing a perfect strategy for n x n chess requires time exponential in n (1981)

**Author/institution:** A. S. Fraenkel and D. Lichtenstein.
**Type:** published_original_research.
**URL:** https://doi.org/10.1016/0097-3165(81)90016-9.
**Documented scope:** Generalized n by n chess EXPTIME completeness under paper's specified rules.
**Evidence inspected:** journal abstract checked; do not transfer claim automatically to fixed 8x8 chess.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M06 - A New Hashing Method with Application for Game Playing (1970)

**Author/institution:** Albert L. Zobrist.
**Type:** original_technical_report.
**URL:** https://research.cs.wisc.edu/techreports/TR88.pdf.
**Documented scope:** Technical report TR#88 April 1970; later 1990 journal reprint.
**Evidence inspected:** report title and reprint metadata checked, not a full audited proof.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M07 - Syzygy tablebase probing documentation

**Author/institution:** python-chess project.
**Type:** software_manual.
**URL:** https://github.com/niklasf/python-chess/blob/master/docs/syzygy.rst.
**Documented scope:** WDL 50 move and DTZ zeroing, exceptions, no castling rights.
**Evidence inspected:** online developer reference checked.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M08 - Stockfish Advanced Topics benchmark guidance

**Author/institution:** Stockfish developers.
**Type:** software_benchmark_methodology.
**URL:** https://official-stockfish.github.io/docs/stockfish-wiki/Advanced-topics.html.
**Documented scope:** nodes per second version dependence, repeated bench and noise.
**Evidence inspected:** official live documentation checked.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M09 - Bandit Based Monte-Carlo Planning (2006)

**Author/institution:** L. Kocsis and Cs. Szepesvari.
**Type:** published_original_research.
**URL:** https://doi.org/10.1007/11871842_29.
**Documented scope:** UCT via bandit algorithm, conditional finite-horizon/discounted MDP convergence.
**Evidence inspected:** peer reviewed published metadata/abstract checked; no blanket finite-sample guarantee for chess.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M10 - A general reinforcement learning algorithm that masters chess, shogi, and Go through self-play (2018)

**Author/institution:** D. Silver and collaborators.
**Type:** published_original_research.
**URL:** https://doi.org/10.1126/science.aar6404.
**Documented scope:** Science 362(6419) 1140-1144, learning and search.
**Evidence inspected:** abstract and bibliography checked; experimental settings require primary supplementary audit.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M11 - Stockfish NNUE evaluation introduction (2020)

**Author/institution:** Stockfish developers.
**Type:** primary_developer_record.
**URL:** https://stockfishchess.org/blog/2020/introducing-nnue-evaluation/.
**Documented scope:** hybrid alpha-beta search and learned evaluation.
**Evidence inspected:** developer announcement historically checked.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M12 - Stockfish current FAQs on NNUE speed

**Author/institution:** Stockfish developers.
**Type:** software_performance_note.
**URL:** https://official-stockfish.github.io/docs/stockfish-wiki/Stockfish-FAQ.html.
**Documented scope:** nps differs with NNUE and engine version.
**Evidence inspected:** official live documentation checked.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M13 - Fraenkel Lichtenstein 1981 conference version

**Author/institution:** Weizmann Institute of Science.
**Type:** bibliographic_institution_record.
**URL:** https://weizmann.elsevierpure.com/en/publications/computing-a-perfect-strategy-for-nn-chess-requires-time-exponenti/.
**Documented scope:** 1981 ICALP version pp 278-293 distinct from journal pp 199-214.
**Evidence inspected:** institutional metadata checked.
**Complete text examined:** NO. **Exact original page checked:** NO.

## M14 - Official chess computer chess Shannon archival record

**Author/institution:** Computer History Museum.
**Type:** historical_archive_catalogue.
**URL:** https://www.computerhistory.org/chess/doc-431614f453dde/.
**Documented scope:** Original 1950 Shannon publication provenance.
**Evidence inspected:** catalogue checked; do not assume free reproduction rights.
**Complete text examined:** NO. **Exact original page checked:** NO.


---

# Volume VI — reproducible CI timings (observed)

These timings are per-run measurements in an uncontrolled/shared environment, not an engine-strength or global SOTA claim.

Python: 3.12.16
CPU: AMD EPYC 7763 64-Core Processor
System: Linux-7.0.0-1017-azure-x86_64-with-glibc2.39
Repetitions: 7
Warmups per workload: 2

| Workload | Algorithm | Depth | Nodes / Result | Median (ms) | P95 (ms) |
|---|---|---:|---|---:|---:|
| start_perft_2 | perft | - | 400 | 1.096 | 1.628 |
| start_perft_3 | perft | - | 8902 | 18.635 | 35.265 |
| start_perft_4 | perft | - | 197281 | 429.112 | 448.691 |
| initial_position | negamax | 2 | 421 nodes / 0cp | 12.060 | 12.200 |
| initial_position | alpha_beta | 2 | 60 nodes / 0cp | 2.425 | 2.467 |
| initial_position | negamax | 3 | 9323 nodes / 0cp | 271.395 | 273.033 |
| initial_position | alpha_beta | 3 | 581 nodes / 0cp | 17.963 | 18.362 |
| after_e4_e5 | negamax | 2 | 865 nodes / 0cp | 24.923 | 25.011 |
| after_e4_e5 | alpha_beta | 2 | 87 nodes / 0cp | 3.753 | 3.824 |
| after_e4_e5 | negamax | 3 | 25690 nodes / 100cp | 755.745 | 762.476 |
| after_e4_e5 | alpha_beta | 3 | 1070 nodes / 100cp | 34.657 | 34.936 |
| after_queens_pawn | negamax | 2 | 1017 nodes / 0cp | 29.651 | 29.993 |
| after_queens_pawn | alpha_beta | 2 | 155 nodes / 0cp | 6.016 | 6.284 |
| after_queens_pawn | negamax | 3 | 30899 nodes / 100cp | 924.021 | 943.846 |
| after_queens_pawn | alpha_beta | 3 | 1594 nodes / 100cp | 52.664 | 53.012 |

## Validity and caveats

- not a comparison of two equally optimized implementations
- no SOTA chess strength established
- small workload and shared CI runners may distort latency
- no general theoretical complexity inferred from empirical data


---

# Reproducible implementation directory

These are the exact audited source modules and test harnesses distributed in this archive. They implement a finite-depth chess reference, a finite DAG solver, a retrograde attractor and toy UCT. They are not a production-strength chess engine.

- source_code/algorithms/abstract_games.py (SHA256 3b4ab4e0aac7a8a0df1217b8321dbe891f3bfabc444c59742b46691201470642)
- source_code/algorithms/reference.py (SHA256 3887f5b476ee9aa705f002b78ddf0b0c5b605ff9b2c08886d232a90704917f98)
- source_code/algorithms/retrograde.py (SHA256 a5fa8cd94128c97904f35e70c144a5611dc0b8df76060503532f9dcd291419c7)
- source_code/algorithms/uct.py (SHA256 cb6758cb8f833afa172050d098a8fedb93e1134dd092dff12851c8686289621e)
- source_code/benchmarks/bench_search.py (SHA256 6ad60f05f830ac1582f86bfbe69fe031fe2b2249f40ae267826540ce1a13774a)
- source_code/tests/test_algorithms.py (SHA256 c5bcf1094a61bc0ca9482dbb798b3926010386c9bd7f7d8c3d9c3afd7c0699f7)
