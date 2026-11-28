# KM4-16 — Certified finite-horizon adversarial scoring

## Claim and nonclaim

Fix a scoring owner p, exact position s, and remaining plies d. The
finite predicate asks whether p can force a scoring terminal by d,
against every legal opponent response, with repetition adjudication
removed. The existing KM4-12 global mobility theorem excludes no-move
terminals (independent 367290-placement census, minimum 7). The auditor
recomputes the census. Every live winning strategy by d is a winning
strategy in this relaxed model: histories on a live winning strategy
cannot adjudicate a draw before the win; the only additional relaxed
continuations would be through a live draw. Consequently a verified
false refutes a live forced win by d. A true does not certify a live win.
Neither a finite false nor a cutoff certifies live W=false, loss or draw.
No live result schema, engine, UI or prior gate is changed.

Terminal positions are classified by the scoring player. At a nonterminal,
the owner must ultimately pass to a friendly block on the goal row.
For each candidate block, its row distance requires at least ceil(r/2)
knight moves, plus a final pass. If it is the current carrier, it is
not on its goal row (otherwise terminal) and requires a distinct earlier
pass to release it. Minimizing over the five candidates is admissible.
With fewer owner turns than this bound, scoring is impossible. On the
owner's turn with at most two plies left there is only one own move;
the exact pass-target test decides the predicate.

At other nodes the predicate is OR on the owner's turn and AND on the
opponent's turn. A completed true OR / false AND requires one legal
witness; a completed false OR / true AND requires all legal moves.
Unknown is not cached; an incomplete universal expansion is not proof.
Cache keys are exact board and remaining depth, with owner fixed per
query. Repetition-free semantics make history omission sound ONLY here.

The certificate is a compact DAG of explicit non-leaf contexts and
optional witness moves. The independent Python auditor regenerates
all legal moves at universal nodes and independently evaluates every
implicit leaf. It rejects missing, duplicate and unused contexts,
wrong polarity, illegal moves, invalid headers, and malformed unknowns.
Depth strictly decreases, so the certificate cannot contain a cycle.
Proof size is bounded by the visited count; verifier work is O(B*L)
for B explicit contexts and maximum L legal successors, plus independent
mobility census. JS search worst-case exponential in d, limited to
6 million visits and depth 20; memory grows with completed contexts.
No claim of a runtime speedup, measured coverage, or full weak solution.

## Reproduction

```sh
node --test test_bounded_scoring40.js
node --max-old-space-size=4096 campaign_bounded_scoring40.js /tmp/scoring40
python audit_bounded_scoring40.py /tmp/scoring40/proofs.json
```

Campaign: 48 shallow oracle queries, two geometries, four fixtures each,
both owners, depths 0..2; ten opening cases at 9,11,13,15,17 plies.
Previously explored negative results through 15 must be reproduced;
17 is exploratory and may legitimately return unknown at the 6m cap.
An independently audited false at 15 implies that any forced opening
win requires at least 17 plies (scoring occurs only on the owner's turn).
A verified false at 17 would advance the minimum to 19. These are
conditional lower bounds, not statements that a winning strategy exists.
Prior exploratory measurements are archived in PR #30 comment 7244070612.
