# KM4-05 — Bounded history-aware dual-threshold proof-number search

## Mathematical contract

Use the existing goal/no-moves-before-threefold-repetition rules and
validated exact position history. No board-only label is used as a live
proof. A node stores its actual board, remaining horizon and parent path;
its visit count is the validated base-history count plus path occurrences
strictly below the root. No canonicalization of individual history positions
or board-only transposition reuse is allowed.

Let W mean the current player can force a win and N mean the current player
can avoid defeat. For nonterminal positions:

    W(s) = OR over legal children c of NOT N(c)
    N(s) = OR over legal children c of NOT W(c)

Terminals supply exact truth values, including repetitions (W=false,N=true).
At an unresolved horizon leaf both predicates are unknown. Proof numbers
(p,d) start at (1,1) for unknown, (0,infinity) for true and
(infinity,0) for false. For predicate g, parent proof number is the minimum
of complementary child disproof numbers; parent disproof number is the sum
of complementary child proof numbers. Infinity is represented by null in
the serialized diagnostic numbers. Selection follows an active most-proving
path, skipping blocked or horizon-exhausted leaves.

A root win requires W true, a loss requires N false, and a draw requires
both W false and N true. Otherwise the result is unknown. A certificate
for a true nonterminal threshold has one false complementary child;
a false threshold requires every legal child to prove the complementary
predicate true. The proof is acyclic by strict horizon descent, and
its correctness follows by induction from the independently replayed
terminals and the equations above. Separate certificates for both draw
thresholds avoid pretending that partial exact minimax labels suffice.

## Bounds and execution

A search allocates an entire legal child set atomically only if it fits
the remaining node budget; it otherwise marks that leaf blocked and may
try other branches. All created tree nodes count against the budget.
Depth is 0..12, nodes 1..200000. Memory is O(nodes), plus the base history,
bounded-depth certificate traversal and output. This is a conservative
tree implementation; no persistent checkpoint, DAG sharing, unbounded
solution or board-only shortcut is claimed. Diagnostic proof numbers,
visited and expanded counts are search telemetry, not independently
reconstructed proof obligations. Both verifiers reject incomplete universal
proofs, illegal moves, missing draw thresholds, cycles, unused proof nodes
and invalid history. Python independently generates moves and replays
the exact rule history, and has an exhaustive bounded threshold oracle.

    node --test test_proof_number40.js
    node proof_number40.js prove input.json output.json 4 10000
    node proof_number40.js verify output.json
    python audit_proof_number40.py output.json
    node campaign_proof_number40.js /path/to/output
    python audit_proof_number40.py campaign /path/to/output/proofs.json

The input format is the existing state/history query. The output is a new
threshold certificate format; it does not overwrite or replace the existing
tablebase29 exact-minimax certificate format.

## Evaluation

Both geometries, the permanent same-board/different-history counterexample,
all four global symmetries, terminal positions, strict budgets, seeded legal
trajectories and tampered proofs are covered. The campaign compares the
existing bounded DFS proof solver at equal numeric depth and node limits.
PNS counts allocated nodes, DFS counts visited nodes; this is a deliberately
disclosed difference in work units. Timings and outcomes are recorded rather
than assuming speed superiority. Complete depth-two cases are compared
against the independent exhaustive threshold oracle; deeper certificates are
independently replayed. A threshold draw may be proven without identifying
the exact value of each child, unlike the existing exact minimax certificate.
No claim of solving the official opening or of 95% branch coverage is made.
