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
