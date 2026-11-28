# KM4-15 — Optimistic single-player race relaxation

## Mathematical contract

Project the real board onto one player's five blocks and sphere, and
reflect Black vertically so the target row is always row seven. Remove
every opposing block. Allow uninterrupted own turns, keeping the
carrier restriction, friendly occupancy, knight moves, pass geometry
and scoring rules. Ignore repetition in this one-player abstraction.

Every real own move before scoring projects to a legal relaxed move:
the opponent cannot change friendly coordinates, and removing opposing
pieces can only remove obstructions. A real scoring path projects to a
relaxed scoring path of the same number of own moves. Thus exhaustive
relaxed nonreachability at k own turns rules out real scoring by that
player in k own turns. Relaxed reachability alone proves nothing about
the adversarial outcome.

The exact bounded DFS uses five sorted block coordinates, carrier,
geometry and remaining own turns. Memoize completed success or
exhaustion; never cache budget cutoffs as failures. The cheap bound
1 + ceil(minimum row distance / 2) is admissible and used before
expansion. The resulting status is reachable (explicit legal witness),
unreachable (exhausted relaxed search), or unknown (cap). Both
reachable and unreachable are independently checked in Python; unknown
is not certified. Horizon 0..6 own turns; visit cap 1..200,000 per side.
The independent exhaustive checker uses a different move order and
set-based transitions, with memoization of complete contexts and a
unique-context cap equal to the producer's visit cap.

The exact mobility invariant KM4-12 excludes no-move terminal losses.
The independent history-aware repetition bound is unchanged. For a
nonterminal real query at horizon d, if both sides are relaxed
unreachable at their respective available own-turn budgets and the
repetition lower bound exceeds d, no terminal is reachable inside d.
The gated solver then returns UNKNOWN with interval [-1,+1], not a
game outcome. Otherwise it delegates unchanged to KM4-13 guided
search. The independent audit reconstructs the projection, replays
witnesses, exhausts nonreachability, and verifies both gated and
ungated strategy certificates. No new trusted game outcome axiom.

## Evidence and limits

A local exploratory prototype found cooperative scoring in five own
turns in both opening geometries, matching the existing lower bound.
This does not show a forced win in nine plies. Disconnected scoring
blocks can yield stronger bounds than the row-only relaxation.
The new campaign measures that effect rather than assumes it.

    node --test test_relaxed_race40.js
    node campaign_relaxed_race40.js /path/to/output
    python audit_relaxed_race40.py /path/to/output/proofs.json

62 query/horizon pairs: 18 tactical queries at depth two, two
disconnected fixtures at depths one and three, and all 20 official
opening/orbit queries at depths eight and twelve. Each has a gated and
ungated run. The relaxed cap is 20,000 visits per side, the underlying
targeted search cap is 3,000 visits. These are exploratory root-gate
budgets, not directly comparable to previous 60,000-node campaigns.
Report relaxation work and real search work separately, along with
elapsed time, strengthened bounds, root skips and unknown sides.
The terminal-free root gate is not a general internal-node cache.
The full game, unbounded strategies and performance advantage remain
unproven. No stable gameplay changes.
