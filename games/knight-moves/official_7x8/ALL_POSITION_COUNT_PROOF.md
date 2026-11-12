# All-position count for Knight Moves (official 7 × 8 edition)

**KM-005 — exact finite combinatorial count; 12 November 2026**

The counts in this note are **not counts of chess-like tactical puzzles with winning solutions**. They are a complete closed-form enumeration of *nominal piece placements and whose turn*, under the official 7-file × 8-rank setup and 5 wooden blocks per player. No number is claimed for the full reachable game graph, strategic wins, drawn states, or "all solvable puzzles." The official instruction sheet does not define a complete draw/repetition convention.

## Exact raw position count

There are 56 board squares. Choose five unordered squares for White blocks, then five of the remaining 51 for Black; independently choose one of the five same-color blocks to carry each sphere, and whose turn (two choices):

    N_all = 2 × C(56,5) × C(51,5) × 5²
          = 448,648,848,648,000.

**Independent count by sphere-first construction:**

    N_all = 2 × (56 × 55) × C(54,4) × C(50,4),

which produces the same exact integer.

## Exact nonterminal nominal position count

A White sphere not already on its goal rank 8 has 49 possible locations. A Black sphere not on its goal rank 1 also has 49. The two spheres may not occupy the same square; their allowed regions overlap in 42 squares (ranks 2–7):

    N_sphere_pairs = 49 × 49 − 42 = 2,359.

For each ordered sphere pair, choose four remaining White blocks from 54 available squares, then four Black blocks from the remaining 50, and two possible players to move:

    N_nonterminal = 2 × 2,359 × C(54,4) × C(50,4)
                  = 343,624,231,805,400.

The difference between raw and nonterminal is 105,024,616,842,600 positions, including terminal and simultaneously-terminal nominal placements. Both state-space denominators include unreachable positions and make no claim of legal-play accessibility.

## Symmetry-distinct nonterminal position count

Use the four goal-preserving board/side symmetries built into engine.transform():

1. Identity.
2. Left/right mirror, without swapping players.
3. Up/down mirror **with** exchange of players and turn.
4. 180° rotation **with** exchange of players and turn.

Because the side-to-move flag is part of each state, symmetries (3) and (4) cannot fix any state: they exchange the turn. Symmetry (2) fixes a state only if its spheres are on the central d-file and all owner-colored blocks are reflection-symmetric.

The pair of spheres can occupy 7 × 7 − 6 = 43 nonterminal ordered, distinct d-file squares. After placing them, there are six available single center-file cells and 24 pairs of mirrored noncentral squares. Each side needs four further blocks, chosen as c center-file singletons and (4−c)/2 mirrored pairs, where c ∈ {0,2,4}. For each ordered c_white, c_black with c_white+c_black ≤ 6, the number of allocations is

    C(6,c_white) × C(6−c_white,c_black)
      × C(24,(4−c_white)/2)
      × C(24−(4−c_white)/2,(4−c_black)/2).

Summing those allocations produces **304,596** block arrangements for each sphere pair. With 43 sphere pairs and two choices of whose turn, the number fixed by the left/right mirror is

    F_lr = 2 × 43 × 304,596 = 26,195,256.

By Burnside's lemma, the exact number of orbits of nominal nonterminal positions (including turn) under this group of order four is

    N_orbits = (N_nonterminal + F_lr + 0 + 0) / 4
             = (343,624,231,805,400 + 26,195,256) / 4
             = 85,906,064,500,164.

This is an exact count of *nominal nonterminal position classes*, not a count of *possible puzzles* in the strong sense of unique, solvable, legal-play-reachable challenges. It is an **upper bound** for the number of classes of reachable nonterminal board-position puzzles if each puzzle is uniquely determined by the board and side to move.

## The unresolved global puzzle total

A tactical puzzle needs at least a specified predicate (for example, a forced win for the current player in any finite number of turns), and a global game interpretation defining what counts as a drawn or no-move state. A count of such puzzles additionally requires proving which board positions are reachable by legal play from the official Figure 1 starting position and which satisfy the predicate. That work has not been done at global scale.

**Previously verified finite-sample result:** the KM-004 reproducible collection contains **425 distinct reachable short-horizon winning positions** from a sample of 120 legally generated paths of length at most 20, of which **220** have a unique winning first move. The sample count is separate from the complete combinatorial counts above and is not a full-game estimate.

## Reproduction

    cd games/knight-moves/official_7x8
    python3 count_all_positions.py
    python3 -m unittest discover -s tests -v

No enumeration of hundreds of trillions of board states is necessary for the *combinatorial* formulas: the counts are proved by the bijective constructions above and Burnside's lemma, with separate code-based consistency checks in tests/test_all_positions.py. For full reachable winning-puzzle counts, no such closed-form formula has been established.

**Source:** manufacturer Family Games America Knight Moves instructions, original Figure 1, supplied by the owner; https://familygamesamerica.com/mainsite/web_cache/FGA/BOARD_GAMES/consumerPDF/3-164804287379.pdf

**Preservation policy:** keep historical KM-001–KM-003 legacy 7×7 experiments, KM-004 sample data, and these exact nominal 7×8 mathematical counts separate.
