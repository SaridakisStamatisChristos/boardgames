# KM4-09 — Shared exact-context proof-number search

## Motivation

KM4-08 completed 80 bounded opening experiments and certified no opening
branch. Both opening intervals remain [-1,+1]. Increasing the same budgets
without a structural change is not the selected next experiment.

## Algorithm

Use the KM4-06 proven bounded-history elimination rule and a single global
symmetry transform to normalize each context. Keep the remaining horizon in
the identity. The representative contains the canonical board and retained
counts, not the entire path. This is safe because deleting a count whose
third occurrence cannot occur within the remaining horizon preserves every
terminal outcome on every admissible continuation. Applying the same argument
at every subsequent node proves correctness inductively. Current third
occurrences are always retained. The complete input history is validated
before normalization.

Nodes are shared by exact normalized context. Every legal endpoint remains
an edge, even if several edges point to the same context. Each new edge
reduces the horizon by one, so the search graph is acyclic. A node has
reverse parent links; after expansion, proof-number changes propagate in
increasing remaining-horizon order, once per dirty ancestor. Each node has
two Boolean objectives: W (win) and N (nonloss), with
W = OR NOT child.N, N = OR NOT child.W. Proof/disproof numbers use the
same min/sum recurrence as tree PNS. On a DAG they may count a shared
obligation repeatedly, so they are ordering heuristics, not exact proof
sizes or admissible work estimates. Positive sums saturate at the maximum
safe JS integer; zero and infinity retain their logical meanings.

Selection alternates unresolved active root thresholds. A tie is resolved
either in natural order or using a static sphere/block progress score.
This score never removes a legal move or asserts a terminal result.
An expansion commits the entire legal child set only if all newly allocated
contexts fit the budget. A blocked node may be skipped permanently for this
invocation; therefore no completeness claim is made at a finite node cap.
Transient candidate allocations may exceed the committed node count by one
legal child set. There is no hard RSS cap.

## Certificates

Unlike the previous engines, the DAG engine can publish an independently
verified partial threshold even when the exact game result is unknown.
W false implies upper bound draw; N true implies lower bound draw.
W true establishes win, N false establishes loss, and contradictory bounds
are rejected. An unproved predicate contributes no information.

A true nonterminal threshold has one false complementary child. A false
threshold requires every legal child to prove the complementary predicate
true. A proof node can be shared only in the same canonical context,
threshold and truth. Both verifiers reconstruct context normalization at
every step, replay legal moves and check terminal precedence. The Python
verifier independently implements rules and the KM4-06 bound, rather than
trusting the producer's proof numbers, search ordering or counters.
The certificates are bounded strategy proofs, not estimates.

## Reproduction

    node --test test_dag_pns40.js
    node campaign_dag_pns40.js /path/to/fresh-output
    python audit_dag_pns40.py campaign /path/to/fresh-output/proofs.json

The comparison uses tree PNS, reduced DFS, DAG PNS with natural ordering,
and DAG PNS with progress ordering. The existing deterministic 18-query
corpus is tested at depth two with 5,000 nodes, plus the official opening
and every first-move orbit in both geometries at depths six/eight and
budgets 5,000/20,000. These opening-branch horizons are measured from
each query, not from the original opening. All engines' actual certificates
are preserved and independently checked. Depth-two results are compared
against exhaustive independent threshold minimax. A cross-engine interval
contradiction fails verification. Node accounting differs between engines;
wall time, proof size and actual certified intervals are reported separately.

No performance superiority, formal verification, 95% coverage, persistent
DAG checkpointing, or full-game solution is asserted. The existing opening
campaign and playable release remain unchanged. This successor campaign
tests whether the structural change is beneficial before increasing the
opening budget or integrating it into the main opening ledger.
