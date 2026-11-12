# Knight Moves — independently sandbox-tested solver (KM-006)

This is an independent, executable, standard-library-only Python 3.11+ 7-column × 8-row engine and bounded adversarial solver for the Family Games America edition. The Figure 1 starting layout and sphere movement interpretation were derived from the user-provided photograph of the original manufacturer sheet.

## Contents

- `sandbox_solver.py`: independent position validator, 7×8 knight movement, direct sphere passes that only opponent blocks obstruct, multi-hop one-turn sphere movement, goal detection, explicit three-valued bounded minimax, node limits and witness first move.
- `tests/test_solver.py`: **15 locally passed** test cases including first-turn geometry, pass-through, collinearity against independent oracle, opponent obstruction, exact opening three-ply BFS, forced three-ply tactics with **all 17 opponent replies**, low-budget failsafe, and reference minimax differential tests.
- `sandbox_validation.py`: one-command reproduction script for exact three-ply BFS and bounded 5-ply stress test; emits `data/sandbox_validation.json`.
- `data/official_opening.json`: source-confirmed starting state.
- `data/sandbox_validation.json`: actual execution report, not estimated metrics.

## Run locally

```sh
python3 -m unittest discover -s tests -v
python3 sandbox_validation.py
python3 sandbox_solver.py --depth 3 --node-budget 100000
```

## Verified result (sandbox)

- Python 3.13.5 on Linux x86_64.
- **15/15 sandbox tests passed.**
- Exact official-opening reachability at individual-turn depths 0–3: **1, 18, 324, 3,492** distinct newly reached states; **3,835 total**, over **6,606** legal edges. Independent of the original repo's implementation, matching its prior CI data.
- A constructed tactical position with no immediate win was independently proven to have a 3-ply forced win, with exactly one winning first move `block:f6-g8`; **all 17** opponent replies were checked and defeated by a legal sphere pass `sphere:a1-g8` (depending on reply).
- Official opening at ply horizon 3: **UNKNOWN**, not falsely classified as draw or loss.
- A bounded horizon-5 stress search with **10,000-node cap** marked **budget_exhausted=true**, returned UNKNOWN, and did not claim a proof.
- A separate DFS/cross-product line-of-sight oracle agreed with the implementation on **250 sampled legal-play positions**, as well as 120 arbitrary layout trials and 30 minimax reference cases in the tests.

## Claim boundary

A solver **has** been built and tested in an actual sandbox. It is a *bounded-search* solver, not a complete global game solver. There are ~449 trillion nominal assignments; neither this implementation nor previous GitHub runs have enumerated every legal reachable game state or resolved cycles with a specified draw convention. Consequently **no total count of all reachable winning puzzles is claimed**. The previously derived 85,906,064,500,164 symmetry classes are nominal nonterminal configurations, not winning-puzzle count. The existing KM-004 425-count is a reproducible sample, not a global total.

The official sheet does not define no-move or repeated-position outcomes, which remain UNKNOWN. This code assumes an enemy obstructs a pass only when the centre of its block is exactly on the straight centre-to-centre line segment. If a referee interprets partial-square overlap differently, that geometric choice needs a versioned change.

Preservation policy: This package is separate from previous GitHub `official_7x8/` engine, so an audit can compare independently implemented rules and search. Maintain all versions and verification reports without overwriting historical results.
