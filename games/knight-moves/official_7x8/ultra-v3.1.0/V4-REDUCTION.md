# KM4-06 — Exact bounded history elimination

## Problem and theorem

At a live position a, with d plies remaining, a past position b of
multiplicity c can affect threefold adjudication only if it is visited
at least 3-c additional times. Count multiplicity includes the current
position. Goals and no-move losses retain precedence over repetition.

Let e_p = |B_p(b) minus B_p(a)| + [sphere_p(a) differs from sphere_p(b)].
Every move by player p either changes a single block or changes that
player's sphere via a pass. It cannot do both. At least e_p moves by
player p are necessary to reach b. If the starting side to move is p
and delta is 1 iff the target side to move differs, then a path of k
plies has k=2j+delta, with j+delta moves by p and j by its opponent.
Therefore k >= L = 2 max(0,e_p-delta,e_other)+delta. Different passing
geometries are unreachable from one another.

A nonempty return to exactly the same position needs at least four plies:
it requires an even number of plies, and a two-ply return would require
both players' individual single moves to be null moves. Neither block
moves nor legal passes are null. Thus the first future occurrence has
lower bound F=4 when a=b, and F=L otherwise. For c in {1,2}, a third
occurrence has lower bound F+4(2-c). If this exceeds d, the old count of
b cannot influence any terminal outcome along any legal continuation
of at most d plies. It can be omitted from the memo identity. A current
third occurrence is retained explicitly even at depth zero; an already
terminal position is evaluated before any move expansion.

This proof concerns the original bounded history, not physically removing
moves from the game. Consider two histories with the same current board
and equal retained multisets. For every omitted count, no future path
within d can reach a third occurrence including that count. New visits
alone are determined by the common path. Hence each continuation has the
same first terminal adjudication in both histories, and the same bounded
minimax outcome. The result holds even when distinct omitted histories
have different counts.

## Canonical DAG and proof replay

Transform the board AND all retained historical positions by a single
global automorphism, fix the side to move to white, then choose the
lexicographically least entire context over the two remaining horizontal
orientations. Include the horizon in the identity. Never canonicalize
each historical board separately. The resulting equivalence preserves
the legal move graph and bounded minimax outcome.

A resolved memo record stores canonical moves and references to child
records. On replay, the verifier independently reconstructs the canonical
context from the original full history and transforms the moves back.
A shared proof node is accepted only in the same reduced context and
horizon. Every universal move is still enumerated (even if it references
a shared child); an existential win has one losing witness. Induction on
the horizon establishes soundness of the acyclic certificate, with the
history-elimination theorem justifying reuse. An unresolved frontier
never proves a draw. Unknowns caused by budget cutoff are not memoized.
Immediate goals are searched first, not used to drop universal obligations.

The implementation retains the full path counts during search. It reduces
the memo identity, not the physical history state or the nominal board
census. The current context reconstruction scans all distinct history
keys and transforms retained positions, so fewer unique nodes need not
mean less elapsed time. The budget counts newly evaluated contexts, not
memo hits or total calls. No claim of global unreachable-position census,
unbounded state deletion, or SOTA speed is made.

## Execution

    node --test test_reduction40.js
    node reduction_cli40.js prove input.json output.json 4 10000
    node reduction_cli40.js verify output.json
    python audit_reduction40.py output.json
    node campaign_reduction40.js /path/to/output
    python audit_reduction40.py campaign /path/to/output/proofs.json

The independent Python verifier derives the alternating-turn bound by a
loop over candidate ply counts, reconstructs the symmetry transform and
replays original legal moves and repetition history. Independent exhaustive
threshold minimax checks every depth-two campaign. Four ablations isolate
history elimination and symmetry, using identical move ordering and numeric
context budgets. Depth-three runs may be incomplete and are not required
to agree on unknown classifications; any resolved results must agree.
CI preserves proofs and measured counts. The playable game is unchanged.
Coverage certification and larger-horizon campaigns remain open.
