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

## KM-004 — verified reachable tactical puzzle count (12 November 2026)

This project now includes a **reproducible, source-legal, symmetry-deduplicated puzzle census of a fixed sampled subspace**, not a census of all reachable game states.

**Definition:** A puzzle is a nonterminal board position actually reached through legal play from the manufacturer's Figure 1 starting position, with the side to move able to force victory either immediately (1 ply) or on its next own turn regardless of every legal opposing reply (within 3 plies, but with no immediate win). Both owners' turn and piece locations are part of the state. Four goal-preserving board/player symmetries are identified as the same abstract puzzle. A "unique-first" puzzle has exactly one winning first resulting move (multiple physical routes producing the same next position are treated as one move).

**Deterministic sampling configuration:** 120 independent legal playouts, maximum 20 plies per playout, random seed 20261112, with documented bias toward forward-moving blocks. 2,237 distinct visited positions, of which 2,229 were nonterminal; 2,196 nonterminal symmetry orbits were visited. This is a *deliberately nonuniform sample*, not an estimate of global frequencies.

| Certified class within this sample | Symmetry-distinct puzzles | Unique winning first move |
|---|---:|---:|
| Win in 1 ply | **57** | **57** |
| Forced win within 3 plies, but not 1 | **368** | **163** |
| **Total** | **425** | **220** |

Thus **425 tactical winning positions** were found, including **220 one-correct-first-move candidates**. Every winning move and, for 3-ply cases, the winning response to **every legal reply** is included in the preserved record and replayed by the automated verifier. These are source-valid and mathematically checked under the current engine rules; aesthetic difficulty and publication suitability have **not** been independently edited.

**Permanent files:**
- puzzle_count.py — seeded legal-play sampling, exact 1-ply checking, adversarial all-replies 3-ply certificates, and symmetry-orbit count
- tests/test_puzzle_count.py — additional replay/condition/reproducibility tests; combined official suite now **20 passing tests**
- data/puzzle_count_120x20_seed20261112.jsonl — **all 425 puzzle records**, permanently committed to the repository
- data/puzzle_count_120x20_seed20261112.manifest.json — full experiment parameters, counts, SHA-256, verification run reference
- .github/workflows/knight-moves-puzzle-count.yml — automatically reproduces and verifies every puzzle, compares the frozen manifest and preserves full results in the repository

**SHA-256** of the archived JSONL: 5338cdcd032e700bfab6a815ca6709ade15dddafef17df03f762ba80719ff20d. Verification: [successful GitHub Actions job](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43202547301).

**Reproduce from the official_7x8 directory:**

    python3 -m unittest discover -s tests -v
    python3 puzzle_count.py --rollouts 120 --max-plies 20 --seed 20261112 --output data/replay_puzzle_count.jsonl
    sha256sum data/replay_puzzle_count.jsonl
    cmp data/puzzle_count_120x20_seed20261112.jsonl data/replay_puzzle_count.jsonl

**Claim boundary:** No global total is known. The sample is finite and explicitly biased, so neither 425 nor 220 is the total count of all potential Knight Moves puzzles. The earlier 448,648,848,648,000 is a nominal state arrangement denominator, not a puzzle count. Future broad coverage requires exact/full reachable-state enumeration or rigorously scoped additional samples, stronger independent move-rule reference tests, scalable checkpointing and separately tracked audit milestones.


## KM-005 — complete nominal-state count (one-shot mathematical result)

A full **combinatorial** count is now available, without enumerating trillions of positions. See [ALL_POSITION_COUNT_PROOF.md](ALL_POSITION_COUNT_PROOF.md) and the executable [count_all_positions.py](count_all_positions.py) with five independent assertions in tests/test_all_positions.py.

- **448,648,848,648,000** nominal assignments with both spheres and side-to-move included
- **343,624,231,805,400** nominal nonterminal assignments where neither sphere has reached the opposite edge
- **85,906,064,500,164** symmetry-distinct nonterminal position classes, including side to move, under the four rule-preserving board/player symmetries

These are **exact counts of positions, not a count of reachable forced-win puzzles**. Some states are unreachable. The global exact number of solvable puzzles is *unknown* and is not implied by these figures. The latter requires full reachability and game solving under a defined repetition/no-move convention, beyond finite sample or ordinary single-job budgets.

Reproduce in one command:

    python3 count_all_positions.py

## KM-006 — independent sandbox solver implementation

The independently written and executed Python solver is preserved in [independent_sandbox_km006/](independent_sandbox_km006/README.md). Fifteen sandbox tests passed. Both GitHub Actions jobs (Python 3.11 and 3.13) verified source-file hashes, all tests, 3,835 official-opening states through three plies, 6,606 edges, a 3-ply forced win against all 17 replies, and safe UNKNOWN handling at the node cap. The successful [CI run](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43206010481) is the verification evidence.

This is not an all-game solvable-puzzle count.

## KM-008 — photographic rules source and maintained C++ play engine (12 November 2026)

- **[Read the illustrated official rules](OFFICIAL_RULES.md)** (includes the user-supplied manufacturer sheet, setup diagrams and engine-rule crosswalk).
- **[See the instruction-sheet image](assets/knight_moves_instruction_sheet.png)**.
- **[Build and play with the corrected C++ engine](claude_cpp_km007/README.md)**. Only the repaired source is retained in the working GitHub tree; the defective Claude original was removed at the owner's request. The CI workflow now compiles and tests the maintained engine only.

The rules image is a legibility-optimized crop of the photo supplied by the owner. The 7×8 figure and piece arrangement remain the canonical source. Historical research editions (including the 7×7 experiments) remain separate and are not to be conflated with this model.
