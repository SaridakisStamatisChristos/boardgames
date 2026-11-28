# KM4-17 — Native certified finite scoring

Successor to merged KM4-16. No change to existing game rules, playing
engines, live proof schemas, certificate limits, or workflows.

The native producer represents each player's blocks as a 56-bit mask,
carrier as a six-bit square and turn as one bit. Exact two-word
identity includes all board information; geometry and owner are fixed
per search, horizon is a separate table index. Hash collisions are
resolved by equality. Horizontal reflection is a rules automorphism
and the entire state (both masks and both carriers) is reflected
together. Cached witness coordinates are transformed back before
export. Native search has the same finite predicate and admissible
carrier/row/one-own-turn tests as KM4-16, not the live game predicate.
Unknown is never cached. The independent Python auditor regenerates
universal moves and checks every emitted branch using the original
KM4-16 schema; no reliance on native hashes, move order or truth flags.

A negative opening claim requires every legal first move to be
refuted. The symmetric initial position has 18 moves in nine
reflection orbits. Independent composition verifies that the exact
successor orbit set is covered, no duplicate orbit exists, all
queries use the specified geometry, owner and horizon, and every
certificate is independently replayed. A single verified true
successor proves the relaxed positive predicate; unknown prevents
a negative opening claim. Both outcomes remain separate from any
unbounded or live-game result.

## Gates and resource limits

- Differential test against independently generated Python legal
  moves and transitions, seeded legal trajectories, nominal boards,
  terminal and tactical fixtures, both owners and exhaustive shallow
  minimax; malformed board/CLI tests; ASan/UBSan build and proof smoke.
- Optimized C++20 search, budget max 60m for whole-root diagnostics;
  certificate queries max 6m as in KM4-16. Whole-root 19/21 search
  is explicitly not a certificate. No assumption that 21 completes.
- Orbit certificates generated individually at horizons 17 and 19
  and independently checked. Full 17-ply refutation is required
  (regression). At 19, report partial refutations and unknown orbits.
- File export uses sibling temporary file and rename, not a power-loss
  durable checkpoint. CLI requires an existing output directory.
  Resource bounds are visit counts, not RSS or elapsed-time bounds.
- Matrix isolates geometry/horizon and limits jobs to 30 minutes.
  Full evidence uploaded separately for each run, 30-day retention.

## Reproduction

```sh
g++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -Werror native_scoring40.cpp -o native
python audit_native_scoring40.py differential ./native
mkdir -p proof17
./native 0 17 6000000 1 proof17
python audit_native_scoring40.py compose proof17 queen 17
mkdir -p proof19
./native 0 19 6000000 1 proof19
python audit_native_scoring40.py compose proof19 queen 19
./native 0 19 60000000 1
./native 0 21 60000000 1
```

Geometry argument 0=queen, 1=straight; symmetry flag 0 or 1 for
diagnostics (1 required for orbit certificates). Separate directories
per geometry/horizon. Search depth limited to 21, orbit horizon to 20
because existing verifier accepts depth <=20. A verified refutation
through 17 implies a conditional minimum of 19 plies for the first
player. Unbounded value remains unknown. No measured coverage or
performance-superiority claim. Previous native exploratory evidence:
PR #31 comments 7244618949 and 7244627890. Whole-root shared cache
search and isolated subgame extraction have different visit metrics.
A later compact verified shared-DAG approach is justified if 19-ply
individual certificates exceed the existing per-query cap.
