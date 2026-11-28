# KM4-14 — Memoized exact-context strategy search

KM4-13 guided depth-first search reached terminal positions at depth
twelve but established no official opening bound. This successor tests
whether repeated completed strategy obligations can be avoided.

## Contract

Normalize every visited state using the proven KM4-06 bounded history
elimination and global symmetry. The key is the complete normalized
context, remaining horizon, threshold and required truth. A fixed target
player is represented relative to the mover; the threshold and truth
flip at every edge. Both terminal adjudication and target-specific
distance checks respect the remaining horizon.

The recursion distinguishes three results:

* A successful proof record: an existential node has one legal witness;
  a universal node has every legal reply certified.
* Exhausted: a bounded strategy is impossible within this horizon,
  including an admissible terminal-distance obstruction, exhaustion of
  every existential option, or one exhausted universal obligation.
* Cutoff: the allocation cap prevented completion. Never cache this
  as exhausted, never use it as an opposing proof.

Cache only successful records and exhausted obligations. A cache entry
has no meaning outside its exact context and predicate. Successful
records share a DAG whose edges strictly decrease the horizon. An
exhausted bounded strategy is not a game loss and does not by itself
tighten an outcome interval. Only explicit terminal-backed certificates
can tighten the root bounds. The existing KM4-09 JS and independent
Python verifiers replay the emitted DAG using exact history, complete
universal move coverage and terminal precedence. No new trusted proof
axiom is introduced.

The node budget counts every recursive visit, including cache hits.
Candidate ranking, context normalization and transient allocations are
not included in that metric. Cache storage is at most the number of
visits, but there is no hard byte/RSS cap. Every invocation starts with
an empty cache; no persistent cache format is introduced.

## Evaluation

    node --test test_memo_strategy40.js
    node campaign_memo_strategy40.js /path/to/output
    python audit_memo_strategy40.py /path/to/output/proofs.json

Compare KM4-13 guided search, normalized search without memoization,
and normalized search with memoization. The latter two isolate the
effect of caching from normalization. All use the same total recursive
visit budgets. Normalization changes legal move order and can change
heuristic tie-breaking. The 174 planned experiments cover 18 tactical
queries at depth two with 20,000 nodes, plus 20 opening/orbit queries
at depth eight (5,000 nodes) and depth twelve (20,000 nodes).
Horizons are local to the query. Record proof coverage, tightened
bounds, failed/proven cache hits, terminal visits, expanded nodes,
heuristic work and elapsed time. The independent audit checks all
actual proof certificates, query identity, case count, compatible
intervals and exact shallow minimax. Negative cache entries themselves
are not independently serialized or certified; correctness relies on
the recursion invariant and the prior bounded-history theorem.

No speed advantage, complete game solution, formal verification or
95% coverage claim is made. Stable gameplay remains untouched.
