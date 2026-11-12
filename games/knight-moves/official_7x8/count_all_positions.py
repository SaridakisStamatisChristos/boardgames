"""Exact combinatorial counts of nominal/nonterminal Knight Moves board states.

IMPORTANT: This is NOT a count of reachable or forced-winning puzzle states.
No state-space search is claimed or required. Distinct means side-to-move is
part of the state. The only identifications for the final count are the four
goal-preserving board/player symmetries from engine.transform().
"""
from __future__ import annotations

from math import comb
import json

FILES = 7
RANKS = 8
BLOCKS_PER_SIDE = 5
CELLS = FILES * RANKS


def nominal_positions() -> int:
    """Every placement of two sets of 5 blocks, 1 sphere on each, turn 0/1."""
    return 2 * BLOCKS_PER_SIDE**2 * comb(CELLS, BLOCKS_PER_SIDE) * comb(
        CELLS - BLOCKS_PER_SIDE, BLOCKS_PER_SIDE
    )


def nonterminal_positions() -> int:
    """All positions with neither sphere already on its opponent's goal edge.

    Sphere0: all but rank 8 = (RANKS-1)*FILES possibilities.
    Sphere1: all but rank 1 = (RANKS-1)*FILES possibilities.
    Both may occupy the same square only in the six middle ranks: exclude
    (RANKS-2)*FILES coincident positions.
    Pick four other blocks for side 0 from the other 54 squares; then choose
    four side-1 blocks from the remaining 50. Double for side to move.
    """
    sphere_pairs = ((RANKS - 1) * FILES) ** 2 - (RANKS - 2) * FILES
    other_blocks = BLOCKS_PER_SIDE - 1
    return (
        2 * sphere_pairs *
        comb(CELLS - 2, other_blocks) *
        comb(CELLS - 2 - other_blocks, other_blocks)
    )


def left_right_fixed_nonterminal_positions() -> int:
    """Exactly count nonterminal states invariant under left-right reflection.

    Both sphere centers must occupy the center file d; one cannot be on its
    winning rank, and they cannot overlap: 7*7-6 = 43 ordered pairs.
    Apart from those forced sphere-carrying center cells there are 6 free
    center-file cells and 24 mirrored pairs of off-center squares. To give
    each player four additional blocks, each selects c singles (0/2/4)
    plus p=(4-c)/2 pairs, without overlaps. Either side may move.
    """
    assert FILES == 7 and RANKS == 8 and BLOCKS_PER_SIDE == 5
    sphere_pairs = (RANKS - 1) ** 2 - (RANKS - 2)
    unused_center_cells = RANKS - 2
    off_center_mirror_pairs = RANKS * ((FILES - 1) // 2)
    choices = 0
    for white_center in (0, 2, 4):
        white_pairs = (4 - white_center) // 2
        for black_center in (0, 2, 4):
            black_pairs = (4 - black_center) // 2
            if white_center + black_center > unused_center_cells:
                continue
            choices += (
                comb(unused_center_cells, white_center) *
                comb(unused_center_cells - white_center, black_center) *
                comb(off_center_mirror_pairs, white_pairs) *
                comb(off_center_mirror_pairs - white_pairs, black_pairs)
            )
    assert sphere_pairs == 43 and choices == 304596
    return 2 * sphere_pairs * choices


def unique_nonterminal_symmetry_classes() -> int:
    """Burnside over {identity, LR mirror, UD+swap, rotate180+swap}.

    The two player-swapping symmetries *necessarily change to_move*, hence
    fix no states in the side-to-move-inclusive state space.
    """
    aggregate = nonterminal_positions() + left_right_fixed_nonterminal_positions()
    assert aggregate % 4 == 0
    return aggregate // 4


def report() -> dict:
    nominal = nominal_positions()
    live = nonterminal_positions()
    fixed = left_right_fixed_nonterminal_positions()
    orbits = unique_nonterminal_symmetry_classes()
    assert nominal == 448648848648000
    assert live == 343624231805400
    assert fixed == 26195256
    assert orbits == 85906064500164
    return {
        "schema": "KNIGHT-MOVES-ALL-NOMINAL-POSITIONS-v1",
        "model": "FGA-KNIGHT-MOVES-7x8-2026-11-12",
        "board": "7x8",
        "nominal_positions_with_turn": nominal,
        "nonterminal_positions_with_turn": live,
        "terminal_or_invalid_as_nonterminal": nominal - live,
        "nonterminal_fixed_by_left_right_reflection": fixed,
        "nonterminal_symmetry_classes_with_turn": orbits,
        "symmetry_group_size": 4,
        "exact_count_of_reachable_positions": None,
        "exact_count_of_solvable_puzzles": None,
        "note": "This is a complete combinatorial position count, not a full reachable-game census or puzzle count. No play sequence, forced win or draw convention is established by these values."
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
