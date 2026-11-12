# Knight Moves — reproducible solver and puzzle research

**Game:** *Knight Moves* (Donald Green, ©2005; manufactured by Family Games America). Independent, unofficial Python rule engine, bounded game-tree solver and puzzle generator. **Version: KM-001 / 12 November 2026.**

## Current capability

- 7×7 working board, two players, five wooden blocks and one sphere each.
- Unoccupied wooden blocks move by chess-knight jumps to empty squares; a sphere-carrying block cannot move.
- Spheres pass between owned blocks in an unobstructed straight line, possibly visiting several blocks in a single turn without repeating a landing block. Goal edge arrival ends the game.
- Legal move checks, text board display, validated JSON states, four goal-preserving symmetries, deterministic puzzle identifiers.
- Pure minimax with a depth horizon and three outcomes: PROVEN_WIN_WITHIN_HORIZON, PROVEN_LOSS_WITHIN_HORIZON, and UNRESOLVED. Unresolved is NOT a draw.
- Seeded, symmetry-deduplicated one-turn-win puzzle sampling with deterministic reproductions.

## Source and unresolved rules

Official [manufacturer's instructions](https://familygamesamerica.com/mainsite/web_cache/FGA/BOARD_GAMES/consumerPDF/3-164804287379.pdf) and [product page](https://www.familygamesamerica.com/mainsite/consumers/productview.php?pro_id=3) are the primary sources.

**Important pending source gates:** The physical board size is provisionally 7×7 from product imagery, but the official setup illustration has not been visually checked. The exact official opening layout is unknown. The manual says passing is along an unobstructed line in any direction but does not unambiguously define occlusion by friendly blocks. The default CLI choice --mode all considers ALL intermediate blocks to be obstacles; --mode enemy considers only enemy blocks obstacles. Either mode allows straight segments of arbitrary rational slope (not just 8 chess-queen directions); this also requires checking against the original figure. The manual leaves repetitions and no-legal-move adjudication unspecified; the engine returns unresolved rather than inventing a rule.

The solver intentionally emits one shortest sphere-passing path per destination, because multiple routes to the same final sphere square produce the same next game state. Unique winning first move therefore refers to one unique **resulting move**, not a unique physical route.

**No exact global puzzle count, game-theoretic solution, certified initial-position reachability, or publication-ready puzzle catalogue is claimed.**

## Reproduce

Python 3.11+ and the standard library only. From the repository root:

    cd games/knight-moves
    python3 -m unittest discover -s tests -v
    python3 generate.py --samples 300 --target 10 --depth 1 --seed 20261112 --output data/regenerated.jsonl
    cmp data/puzzles.jsonl data/regenerated.jsonl
    cmp data/puzzles.manifest.json data/regenerated.manifest.json
    python3 cli.py data/example.json --depth 1 --list-moves

Depth is measured in individual turns (plies), not in moves by one player. For a forced win after one full opponent reply, test depth 3, subject to resource limits.

Position JSON: a mapping with keys blocks, spheres, to_move. blocks contains two arrays of five square strings each, such as a1 or g7; spheres contains one square per player; to_move is 0 or 1. Side 0 starts from rank 1 toward rank 7, side 1 from rank 7 toward rank 1.

## Preserved data

- data/puzzles.jsonl: ten one-ply winning puzzles with unique winning resulting moves.
- data/puzzles.manifest.json: seed 20261112, 22 sampled positions, 15 winning cases, ten accepted puzzles.
- data/example.json: CLI demonstration state.
- CHECKPOINT.md: the canonical continuation point.
- tests/test_engine.py: nine tests passing locally on 2026-11-12.
- .github/workflows/knight-moves.yml: reproducibility and solution rechecking under GitHub CI.

The positions are **layout-valid**, but their reachability from an official opening has NOT been established; these are not manufacturer-supplied puzzles.

## Preservation policy

This project is exclusively under games/knight-moves in the boardgames repository. Preserve earlier milestones, their generated datasets, evidence and manifests, and update the continuation checkpoint with each substantive GitHub commit. Changes to interpretation should be versioned and all affected puzzle records regenerated or marked provisional. Chess, Solitaire Chess and Katamino project data is not modified by this work.

## Next steps

First confirm the official setup and movement geometry from the original printed Figure 1 and examples. Then add an independent path-enumerating reference oracle, legal-play-only position generation, provable three-ply tactics, calibrated search budgets, and a clearly defined large-scale census. Do not claim exhaustive counts until these gates are met.

Original code is an independent project. Trademarks and game materials remain with their respective rights holders; no manual text or artwork is redistributed.


## KM-001b — independent checks and nontrivial puzzles (2026-11-12)

The additional independent reference tests are in tests/test_reference.py. **13 local unit tests passed.** The reference sphere-routing oracle uses an independent geometric predicate, and the bounded search is checked against a small reference minimax.

New files: generate_deep.py, data/three_ply.jsonl, data/three_ply.manifest.json. This second provisional collection contains **8 distinct three-ply forced-win puzzles** with no immediate win at the initial position. Each first move is unique by resulting state; for every opposing reply, the archive includes a specific immediate winning response. All eight were found after sampling **155** layout-valid positions using seed 10268. As before, opening-position reachability and the marked rules ambiguities remain open.

Reproduce this second sample with:

    python3 generate_deep.py --samples 175 --target 8 --depth 3 --seed 10268 --output data/regenerated_three_ply.jsonl
    cmp data/three_ply.jsonl data/regenerated_three_ply.jsonl
    cmp data/three_ply.manifest.json data/regenerated_three_ply.manifest.json

The GitHub Actions verification workflow now checks both puzzle samples and the full 13-test suite. Neither the one-ply nor three-ply collection is an exhaustive census.
