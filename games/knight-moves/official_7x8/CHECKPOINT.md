# KM-003 — official 7 × 8 Knight Moves preservation checkpoint

Date: 12 November 2026
Repository: SaridakisStamatisChristos/boardgames
Canonical directory: games/knight-moves/official_7x8
Model: FGA-KNIGHT-MOVES-7x8-2026-11-12

## Source correction, mandatory on every continuation

A user-supplied photograph of the manufacturer's original instructions confirms **7 columns and 8 rows**; Figure 1 gives the starting formation: white b1–f1, sphere d1; black b8–f8, sphere d8. Manual Note 3 prohibits crossing an **opponent** block when passing a sphere. Crossing friendly blocks without landing is permitted. The earlier 7x7 model and all-block-interference mode are **inapplicable** to the user's real game.

Do not overwrite, reuse, or count the earlier 7x7 datasets and reports as if they represented official 7x8 positions. They remain historical artifacts in the parent directory.

## Versioned official artifacts

- engine.py: 56-cell state validation, official start, legal knight/block moves, friendly-transmissible sphere passes, terminal goal, minimax, symmetries, canonical IDs.
- data/official_opening.json: Figure 1 source-verified placement.
- cli.py: command line solution explorer using official source-backed defaults.
- reachability.py: exact legal-play BFS, with parent move certificates and incomplete search caps.
- coverage.py: exact indexed one-ply census of explicit nominal state shards.
- audit_coverage.py: SHA-256 verification, gaps/overlaps detection, and explicit target-interval completeness gate.
- tests/test_official.py: 15 local/CI source-based checks.
- .github/workflows/knight-moves-official.yml: GitHub Actions; run 43200175233 completed successfully.

## Corrected combinatorial bound

2 × 5 × 5 × C(56,5) × C(51,5) = 448,648,848,648,000 nominal assignments before reachability, symmetry and terminal-state filtering. This is a mathematical state denominator and NOT the number of unique puzzles.

## Still unresolved

- Published rules don't define repetition/no-move draw conventions needed for solving infinite cycles.
- The solver's straight-line pass uses lattice-center collinearity. The phrase "any direction" should be documented if further geometric interpretation is needed.
- The complete reachable game state graph, the global number of unique valid puzzles and any exhaustive perfect-play solution remain uncomputed.

## Next milestone KM-004

1. Run bounded BFS from the exact Figure 1 opening and publish a reproducible manifest (states per ply, exact counts, SHA-256, witness replay), explicitly scoped to completed depths.
2. Add reachable-only, symmetry-deduplicated puzzle extraction and opponent-response certificates.
3. Engineer disk-backed checkpoint/resume and distributed enumerators if necessary. Avoid reporting a partial shard as global coverage.
4. Save all major progress in GitHub with code, tests, results manifest, and this checkpoint. Preserve the 7x7 historical branch of evidence unchanged.

Reproduction commands:

    cd games/knight-moves/official_7x8
    python3 -m unittest discover -s tests -v
    python3 reachability.py --initial data/official_opening.json --depth 2 --max-states 30000 --output data/reachable_generated.jsonl
