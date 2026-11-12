# Knight Moves — historical archive and corrected official solver

> **CORRECTION (2026-11-12): The original Family Games America board is 7×8, NOT 7×7. This directory's older 7×7 code and datasets are HISTORICAL ONLY. The source-correct model, Figure 1 opening and current solver are in [official_7x8/](official_7x8/README.md). The manual also clarifies that friendly blocks do not automatically obstruct sphere passes. Do not use older puzzle counts as official coverage.**


**Game:** *Knight Moves* (Donald Green, ©2005; manufactured by Family Games America). Independent, unofficial Python rule engine, bounded game-tree solver and puzzle generator. **Current milestone: KM-002c / 12 November 2026.**

## Current capability

- **Confirmed physical board: 7×7**, reported by the owner who has the Family Games America edition; two players, five wooden blocks and one sphere each remain the current piece-inventory model.
- Unoccupied wooden blocks move by chess-knight jumps to empty squares; a sphere-carrying block cannot move.
- Spheres pass between owned blocks in an unobstructed straight line, possibly visiting several blocks in a single turn without repeating a landing block. Goal edge arrival ends the game.
- Legal move checks, text board display, validated JSON states, four goal-preserving symmetries, deterministic puzzle identifiers.
- Pure minimax with a depth horizon and three outcomes: PROVEN_WIN_WITHIN_HORIZON, PROVEN_LOSS_WITHIN_HORIZON, and UNRESOLVED. Unresolved is NOT a draw.
- Seeded, symmetry-deduplicated one-turn-win puzzle sampling with deterministic reproductions.

## Source and unresolved rules

Official [manufacturer's instructions](https://familygamesamerica.com/mainsite/web_cache/FGA/BOARD_GAMES/consumerPDF/3-164804287379.pdf) and [product page](https://www.familygamesamerica.com/mainsite/consumers/productview.php?pro_id=3) are the primary sources.

**Confirmed board geometry:** The owner of the physical Family Games America edition confirmed a **7×7 board** on 12 November 2026. The exact official opening layout remains unknown. The manual says passing is along an unobstructed line in any direction but does not unambiguously define occlusion by friendly blocks. The default CLI choice --mode all considers ALL intermediate blocks to be obstacles; --mode enemy considers only enemy blocks obstacles. Either mode allows straight segments of arbitrary rational slope (not just 8 chess-queen directions); this also requires checking against the original figure. The manual leaves repetitions and no-legal-move adjudication unspecified; the engine returns unresolved rather than inventing a rule.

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

## KM-002 — audited bounded coverage census (12 November 2026)

The code now supports **two independent definitions of exhaustive bounded coverage**, with tests that forbid claiming more than the evidence establishes.

**Nominal layout census** in coverage.py visits *every* sphere-pair and turn combination for a deterministic half-open interval of ordered, disjoint five-block layouts. An interval of 16 layouts contains exactly 16 × 5 × 5 × 2 = 800 nominal assignments. All 800 were classified under the provisional 7×7 rules model: 160 already terminal, 320 without an immediate win, and 320 with at least one immediate win. All 320 winning assignments in this particular interval had exactly one winning resulting move. These are not independent representative samples and are not certified reachable from the official start. A full 7×7 nominal enumeration would involve 2,070,891,279,072 block layouts and 103,544,563,953,600 sphere-and-turn assignments **before** invalid/terminal/reachable filters.

**Legal-play BFS** in reachability.py records parent move witnesses, hashes the full result, and reports coverage only through completely expanded depths. On the existing synthetic data/example.json position, all positions through two plies were enumerated: 1 at depth zero, 23 at depth one, and 395 at depth two (419 distinct positions). This example has **not** been established as the manufacturer opening. If the max-states cap interrupts exploration, the manifest marks the requested depth incomplete.

**Completeness auditor:** audit_coverage.py validates a specified target range across multiple shard manifests, rejects overlaps, reports gaps, requires the original data bytes to match SHA-256, and distinguishes complete coverage of the requested interval from any global claim. It also never equates nominal coverage to official reachable-game coverage.

Commands, from games/knight-moves:

    python3 -m unittest discover -s tests -v
    python3 coverage.py --start 500000000000 --count 16 --output data/coverage_demo.jsonl
    python3 audit_coverage.py data/coverage_demo.manifest.json --start 500000000000 --count 16
    python3 reachability.py --initial data/example.json --depth 2 --max-states 10000 --output data/reachable_demo.jsonl

The two evidence manifests (data/coverage_demo.manifest.json and data/reachable_demo.manifest.json) contain reproducible counts and SHA-256 hashes. GitHub Actions regenerates the complete row-level JSONL, compares all substantive manifest fields and hashes, and independently checks exact interval coverage. As the row-level outputs are reproducible from versioned code, bulky generated JSONL is not committed to GitHub by default.

**Critical rules gate before claiming official coverage:** the board dimensions are confirmed as **7×7 by the owner of the physical copy**. The arrangement shown in Figure 1 of the manufacturer's PDF and the exact movement/occlusion geometry remain to be confirmed. The game's product page lists 10 blocks but inconsistently describes six cubes per side; a secondary site reports 7×8. Those listings do not override the user's direct measurement of their edition. The physical illustration must also resolve whether a pass can cross a friendly block. Do not elevate any current census to an official-game count without that validation.

**Expansion plan:** first confirm exact rules/initial setup, then add reachable-game BFS and transposition database for increasing depths, distributed exact interval shards, symmetry orbit audits, stronger forced-win certificates, and eventually retrograde/attractor classification with an explicit repetition convention. Do not describe a depth-limited search as full game-theoretic solving.

### KM-002b — verified three-ply reachability expansion

An additional exact breadth-first traversal from the *synthetic* data/example.json starting position has enumerated 5,178 distinct states through three plies (1 + 23 + 395 + 4,759). The generation explored 8,841 legal transitions before deduplication, hit no resource cap, and produced parent move witnesses for every non-root state. The manifest in data/reachable_depth3_demo.manifest.json freezes the exact state count, depth histogram, and SHA-256 of the full regenerated JSONL. The GitHub Actions workflow now rebuilds that dataset and replays **all 5,178 witnesses**, not merely a sample.

Reproduce:

    python3 reachability.py --initial data/example.json --depth 3 --max-states 100000 --output data/reachable_depth3_demo.jsonl

The result remains **independent of the official opening** and is not global complete-game coverage.

## KM-002c — owner-confirmed board size (2026-11-12)

The owner reports that their physical **Family Games America Knight Moves board has 7 rows and 7 columns**. This confirms the board dimensions already implemented by `SIZE = 7`; no code change or dataset regeneration is required on this fact alone. This is first-hand owner confirmation, not an independently captured photograph. The **initial piece placement, the exact sphere-passing and blocking rules, and any repetition/no-move convention are still unverified**. Earlier provisional data and reports must continue to be interpreted under their original modeling assumptions. The next priority is an official initial-state record and reachability witnesses before calling any puzzle census 'official'.
