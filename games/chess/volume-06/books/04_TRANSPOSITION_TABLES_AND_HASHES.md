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
