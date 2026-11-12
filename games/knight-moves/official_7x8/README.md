# Knight Moves — verified 7 × 8 game model (KM-003)

**Canonical model for the user's Family Games America edition.** The user supplied a photograph of the original manufacturer instruction sheet (Figure 1 and game-play rules), which establishes a board of **7 columns × 8 rows** and the complete starting arrangement.

Primary source: https://familygamesamerica.com/mainsite/web_cache/FGA/BOARD_GAMES/consumerPDF/3-164804287379.pdf

## Setup, rules and implementation

- White (side 0): blocks b1, c1, d1, e1, f1; sphere on d1; objective: get sphere to rank 8.
- Black (side 1): blocks b8, c8, d8, e8, f8; sphere on d8; objective: get sphere to rank 1.
- Unoccupied owned blocks move like chess knights to vacant cells. A block carrying a sphere cannot move.
- Each turn, instead of moving a block, the player may pass their sphere through a straight unobstructed line to another friendly block. They may chain passes during that turn without landing on a friendly block twice.
- The instruction sheet explicitly prohibits a sphere passing **over opponent blocks**, not over friendly ones. This source-verified solver therefore defaults to enemy-only line obstruction.
- Arrival of a sphere on the opponent's home rank immediately wins.
- The exact treatment of repeated positions and no-legal-move states is unspecified in the supplied rules and must be defined before global win/draw/loss classifications. Current engine returns UNRESOLVED at inconclusive search boundaries.
- A straight pass is modeled by collinearity of square centers; the manual states "any direction" but does not specify every possible geometric edge case. All such modeling decisions remain documented and versioned.

Canonical starting-state data: data/official_opening.json.

The current model includes engine.py (rule engine, finite-horizon minimax and symmetries), cli.py, reachability.py (exact depth-bounded graph traversal with parent witnesses), coverage.py (deterministically enumerated nominal-board shards), audit_coverage.py (gap-free checksum-verified shard auditing) and tests/test_official.py (15 source-based regression tests).

## Reproduce

Python 3.11+; no external dependencies. From the official_7x8 folder:

    python3 -m unittest discover -s tests -v
    python3 cli.py
    python3 cli.py data/official_opening.json --depth 3 --list-moves
    python3 reachability.py --initial data/official_opening.json --depth 2 --max-states 30000 --output data/reachable_generated.jsonl
    python3 coverage.py --start 3000 --count 2 --output data/shard_generated.jsonl
    python3 audit_coverage.py data/shard_generated.manifest.json --start 3000 --count 2

Full nominal placements with five indistinguishable blocks per player, two spheres and a turn:

    C(56,5) × C(51,5) × 5 × 5 × 2
    = 448,648,848,648,000 nominal assignments

This is **NOT** a count of reachable positions, unique games, or solvable puzzles. Repetition, illegal/terminal layouts, symmetry and reachability require additional treatment.

## Preservation

**Do not use the old 7x7 datasets, statistics or puzzles as official 7x8 results.** They remain preserved under the parent games/knight-moves/ folder for provenance only. No 7x7 dataset is silently converted or deleted. All further official game solver work must target this official_7x8/ folder and commit code, tests, reproducible data/manifests, and CHECKPOINT.md to GitHub.

GitHub Actions workflow: .github/workflows/knight-moves-official.yml. The official 7x8 regression tests have passed in CI; see the checkpoint and workflow history for evidence.

See CHECKPOINT.md for the next steps toward exhaustive reachable-puzzle coverage.

## Verified Figure 1 reachable-state census: KM-003b

Source-verified Figure 1 opening, opponent-only blocking, exact bounded breadth-first search through **three plies**:

| Ply depth | New distinct states |
|---|---:|
| 0 (opening) | 1 |
| 1 | 18 |
| 2 | 324 |
| 3 | 3,492 |
| **Total** | **3,835** |

**6,606 legal move edges** were enumerated and all **3,835 parent witnesses** were replayed in GitHub CI. The complete three-ply horizon was reached, no state budget cap triggered. The reproducible manifest is archived in data/official_depth3.manifest.json; SHA-256 of the complete deterministically regenerated JSONL is **2f966287a94345ea427e361ea29ab9e85c1bcd62d52b0ab2634181d0d88aab3c**. The verified complete bounded search is not a global state graph or total puzzle count.

Reproduce the same model and manifest using:

    python3 reachability.py --initial data/official_opening.json --depth 3 --max-states 100000 --output data/regenerated_depth3.jsonl

The official GitHub Actions job verifies these replayed states and compares the regenerated manifest to the committed one (excluding the intentionally different output filename).
