# KM4-08 — Official opening solution attempt

## Objective and exact scope

Solve the official initial position under the live goal/no-moves-before-
threefold-repetition rules, separately for queen and straight passing.
The first player can be White or Black. Vertical reflection combined with
color exchange maps the complete White-first history to the Black-first
history and preserves side-to-move values. Horizontal reflection fixes
the opening and maps first moves into exact orbits. These are automorphisms
of the entire history, not independent canonicalization of old positions.

The independent Python rules generate every legal opening endpoint. Each
orbit records every move, its representative, and the symmetry mapping.
The representative query contains the initial board and resulting board
as its complete two-position history. Direct opening queries are also run.
The regression suite compares both players' move sets with the actual JS
engine.

## Compositional proof

Encode loss=-1, draw=0, win=+1 from the side to move. A verified child
value v is worth -v to the opening player; unknown has interval [-1,+1].
The opening interval is [max of child lower bounds, max of child upper
bounds]. Exact equality of endpoints establishes an outcome. One losing
child suffices for an opening win. All children winning establishes loss.
A draw requires a drawing continuation and exclusion of every winning
continuation. Unresolved children are not implicitly draws or losses.
A verified direct proof can tighten the interval, but cannot contradict
a certified branch bound. Cross-engine contradictions halt the campaign.

This is a finite compositional certificate: the complete move partition,
symmetry witnesses, independent exact-history child certificates and
minimax aggregation. No extra inference is made from the search telemetry.
Unknown means no solution was established by this campaign.

## Budget and execution

| Preset | Root depth and per-engine/query budget |
|---|---|
| smoke | 2 / 3,000 |
| ci | 8 / 20,000; 12 / 60,000 |
| extended | CI ladder plus 12 / 200,000 |

Branch depth is root depth minus one. Both existing live engines run on
each query at every rung. The node metrics differ by engine. CI runs both
geometries in parallel. The extended preset is available for explicit
execution only, not a claim that it ran.

    python -m unittest -v test_opening_campaign40
    python opening_campaign40.py out/queen --geometry queen --preset ci
    python opening_campaign40.py out/queen --verify

Use --max-cases N for incremental execution. The manifest includes source
hashes, full branch cover and exact query/budget identities. Per-case proof
artifacts and independently replayed results reuse KM4-07's ledger and
atomic publication. Unpublished live searches restart from scratch. Verify
reconstructs the plan and all published results, including the final
opening bounds; corruption or missing evidence fails closed. One
coordinator per directory. The workflow retains all output artifacts.

The game is not declared solved just because the implementation or CI
passes. Only an independently verified exact opening result is a solution.
The nine engineering milestones are distinct from the scientific objective.
If the interval remains non-singleton, future research must improve
search, memory, proof reuse and/or mathematical bounds. No SOTA or 95%
coverage claim is made. The playable release is untouched.
