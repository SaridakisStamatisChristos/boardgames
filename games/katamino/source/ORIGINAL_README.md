# Katamino Pocket: independent 3,000-challenge expansion

Prepared 4 November 2026. Independent educational puzzle collection, not affiliated with Gigamic.

## Outputs

- `Katamino_Starter_500_Challenges.pdf` - manageable 500 free-play challenges.
- `Katamino_Starter_500_Solutions.pdf` - matching verified solutions.
- `Katamino_All_3000_Challenges.pdf` - 746 free-play piece selections, plus 2,254 guided puzzles with one piece fixed to a validated position.
- `Katamino_All_3000_Solutions.pdf` - one verified witness tiling per challenge.
- `Katamino_3000_Challenges_and_Solutions.json` - all challenge records and 3,271 unsolvable selections.
- `Katamino_Starter_500.json` - machine-readable starter selection.
- `solver.cpp` - native exhaustive pentomino solver.
- `check_shapes.py` and `build.py` - independent witness validation and PDF generation.

## Rules

Use a 5-row by N-column rectangle on the original Pocket board with exactly N selected pieces. The standard 12 pentominoes are F I L N P T U V W X Y Z. Match by shape, not colors. The long straight I is vertical (parallel to the divider) as specified for manufacturer's Piece 1. Other shapes may be rotated and reflected. For a guided puzzle, place the colored clue piece exactly as shown, then fill the remaining squares.

## What the enumeration actually proves

The solver exhaustively tested **4,017 subsets** of 3 to 12 pentominoes and found **746 solvable** and **3,271 unsolvable** under the stated geometry and straight-piece restriction. Solvable counts by piece count are {3: 7, 4: 26, 5: 45, 6: 106, 7: 182, 8: 187, 9: 127, 10: 53, 11: 12, 12: 1}. Each of the 746 independent selections yields a free-play challenge. There are 2,254 additional *guided* tasks, constructed by fixing one piece in the position shown by a verified witness tiling, for **3,000 total tasks**. Guided tasks are different constraints on the same underlying subset; they are not 3,000 different piece selections. Different tasks can have overlapping solutions. Some base sets may overlap the official 500 puzzles because no original-booklet comparison was performed.

Difficulty levels 1 through 5 are based on 3-4, 5-6, 7-8, 9-10, and 11-12 pieces respectively; guided puzzles are generally easier at the same piece count. Ratings are not based on measured human solving time. The 500 starter tasks are all free-play piece selections (no fixed clues).

## Verification

Compile/run: `g++ -O3 -std=c++17 solver.cpp -o solver && ./solver > all_subsets.tsv`.
The solver uses 64-bit cell masks, exhaustive DFS over the first uncovered cell, and connected-region modulo-5 pruning. Independently, `build.py` checks that the witness covers the board, uses every required shape exactly once, uses legal rotations/reflections, and respects vertical orientation of I. Each guided anchor is checked against the witness tiling. `solutions_2cap` is capped at 2; it is not total tilings nor symmetry-reduced count.

## Original game resources

Gigamic product: https://en.gigamic.com/puzzles/102-katamino-pocket.html

Gigamic rulebook (third-party-hosted): https://cdn.1j1ju.com/medias/51/ff/ee-katamino-pocket-regle.pdf
