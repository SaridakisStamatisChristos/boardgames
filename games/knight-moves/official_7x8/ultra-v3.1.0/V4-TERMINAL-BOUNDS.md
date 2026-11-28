# KM4-12 — Admissible terminal-distance pruning

## Exact mobility invariant

For any set A of four distinct squares on a 7x8 board, let N(A) be the
union of their ordinary knight destinations. Exhaustive enumeration of
all C(56,4)=367,290 four-square sets establishes

    min |N(A) minus A| = 7.

The minimum occurs for six sets, including {0,2,4,6}. There are exactly
four noncarrier blocks of the player to move. Only six additional squares
are occupied (one friendly carrier and five opponent blocks). Therefore
at least one destination outside A is unoccupied and is a legal knight
move. No non-goal position can be immobilized. This argument assumes the
implemented rules: knight jumps, fixed five-block sides, no capturing, and
only the current carrier forbidden to move. It applies to both passing
geometries. It does not remove any legal move.

Two independent enumerators are provided: JS BigInt masks/popcount and
Python set unions over combinations using the independent knight rule.
CI compares the entire histogram, not merely the minimum. The invariant
is an exhaustive finite computational result plus a combinatorial
argument, not a machine-checked formal theorem.

## Earliest terminal distance

Let D_p(x) be the shortest knight distance in the empty board from x to
player p's goal row. Compute this exactly using multi-source BFS. To score,
some initial friendly block must reach that row and the sphere must arrive
by a pass. At least

    m_p = 1 + min(D_p(x) for x in the five friendly blocks)

own turns are necessary at a non-goal position. Ignoring blockers and
carrier immobility makes this a lower bound. If p is the side to move,
the earliest scoring ply is bounded below by
min(2*m_p-1, 2*m_(1-p)).

Every nonempty return to an identical full position requires at least
four plies: turns must match, and each individual move changes the
mover's board. KM4-06 bounds future returns to historical positions
using alternating-turn move requirements. An unseen position needs at
least one ply to first occur and two returns of at least four plies each.
Consequently a conservative lower bound on repetition is the minimum
of nine and every historical position's KM4-06 third-occurrence bound.
An existing third occurrence is terminal. Exact validated path counts
include the original input history and every descendant on the current
path. Goal precedence is unchanged.

With immobilization excluded, the minimum of the two lower bounds is
a lower bound on the earliest reachable terminal. If this exceeds the
remaining horizon, neither Boolean threshold can be established by
terminal replay inside that subtree. Mark the leaf inactive but keep
both proof and disproof numbers positive. This is UNKNOWN, not a loss,
draw, win or a bound on the infinite-horizon game. The existing
independent certificate verifier still checks every resolved outcome
using actual legal edges and terminal states. No skipped nonterminal
leaf may appear as a terminal certificate.

In the fresh official opening, scoring requires at least nine plies and
threefold repetition at least eight; a legal four-ply pass cycle repeated
twice witnesses the latter. Hence no terminal is reachable at horizons
one through seven, for either first player or passing geometry.

## Evaluation and limitations

    node terminal_bounds40.js
    python audit_terminal_bounds40.py census
    node --test test_bounded_pns40.js
    node campaign_bounded_pns40.js /path/to/output
    python audit_terminal_bounds40.py campaign /path/to/output/proofs.json

The ablation compares the same guided tactical engine with the bound off
and on. It covers the deterministic tactical corpus at depth two and
all official opening orbits at depths six, eight and twelve. Independent
Python checks exhaustive shallow minimax, earliest terminal reachability
at shallow horizons, and one-node root-pruning claims using a separate
row-distance bound. All actual resolved certificates are replayed.
Deep internal pruning decisions are not individually serialized or
independently replayed; their safety rests on the documented invariant
and admissible bound derivation. Node counts, pruned leaves and elapsed
time are measured separately. No speed or opening-solution claim is made
before evidence. Full game solving remains open. Stable gameplay and
existing research engines remain unchanged.
