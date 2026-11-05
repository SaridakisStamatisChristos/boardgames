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
