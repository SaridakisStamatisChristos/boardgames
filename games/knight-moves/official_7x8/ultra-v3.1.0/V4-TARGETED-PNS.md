# KM4-13 — Goal-targeted depth-first strategy search

## Motivation

KM4-12 removed terminal-free bounded subtrees but did not resolve an
official opening branch at depths eight or twelve. The previous PNS
engines distribute effort over unresolved proof-number frontiers. This
experiment instead pursues a particular player's strategy depth-first,
with exact opponent obligations.

## Threshold semantics

Four strategy goals cover the two Boolean thresholds W (can force win)
and N (can force nonloss) from the root mover's perspective:

| Root predicate | Strategy owner | Accepted terminal |
|---|---|---|
| W=true | root mover | owner win |
| N=false | root opponent | owner win |
| N=true | root mover | owner win or draw |
| W=false | root opponent | owner win or draw |

At the strategy owner's turn, one certified legal child suffices.
At the other player's turn, every legal child must be certified.
The owner is fixed throughout an attempt; the W/N label and truth
alternate with the side to move. The recursion explicitly preserves
the complete live repetition history, terminal precedence, and horizon.

A failed attempt, budget cutoff, or unreachable-target cutoff contributes
no certificate. It never asserts the negation of the attempted goal.
Successful thresholds produce independent interval constraints: W=true
establishes win, N=false establishes loss, N=true supplies lower bound
draw, and W=false supplies upper bound draw. The intersection of these
constraints is the reported outcome interval. Only a singleton interval
establishes an exact result.

## Target-specific distance bound

KM4-12 establishes that a non-goal position cannot be immobilized.
For a specified winner p, some friendly block must reach p's goal row
and the sphere must arrive by a pass. A knight move advances at most
two rows. Ignoring blockers, the carrier restriction, and pass geometry
gives a lower bound of 1 + ceil(minimum row distance / 2) own turns.
Convert to plies by the side to move. If that exceeds the remaining
horizon, a terminal win for that owner cannot be established inside
the horizon. For nonloss attempts, also require the independently
derived repetition lower bound to exceed the remaining horizon before
pruning. Actual terminal adjudication is checked before either bound.
These tests do not imply an infinite-horizon outcome.

## Search configurations

* Natural: legal order, depth-first.
* Guided: order by goal progress, reachable sphere progress, frontmost
  blocks and an immediate-goal-route bonus. At defender nodes, prioritize
  replies unfavorable to the strategy owner.
* Balanced: same ordering, but divide the remaining existential node
  quota among remaining candidates, retaining unused quota for later
  candidates.

All modes partition the total node budget among successive root targets
and stop when an exact outcome is established. Every recursive visit
counts, including repeated root visits across targets. Move-ranking work
is measured separately. Ranking is heuristic only, not a proof or a
legal-move elimination rule. Balanced quotas may miss proofs which
another allocation finds. No completeness claim is made at finite
budgets. The approach is neither DFPN nor an unbounded strategy solver.

## Evidence

    node --test test_targeted_pns40.js
    node campaign_targeted_pns40.js /path/to/output
    python audit_targeted_pns40.py campaign /path/to/output/proofs.json

The independent Python verifier replays each legal threshold tree from
the original full history and recomputes the reported interval. Both
existential and universal obligations are checked. The verifier does
not trust search-order scores, visited counts as evidence of proof, or
the producer's distance pruning decisions.

The comparison uses the unchanged KM4-12 bounded tree PNS baseline
and two targeted configurations, guided and balanced. The existing
18-query corpus runs at depth two with 100 and 20,000 node budgets.
All official opening and first-move orbit queries run at depth eight
with 20,000 nodes and depth twelve with 60,000 nodes. Horizons are local
to each query. The full campaign has 228 planned experiments.
Depth-two outcomes and individual thresholds are checked against the
independent exhaustive oracle. All resolved outcomes and partial
intervals must be mutually compatible. Terminal visits and maximum
actual depth are recorded for the new engine; the existing baseline
does not expose comparable instrumentation for those metrics.

No speed advantage, opening solution, persistent strategy checkpoint,
95% coverage or formal verification is asserted. The stable game and
all earlier engines remain unchanged.
