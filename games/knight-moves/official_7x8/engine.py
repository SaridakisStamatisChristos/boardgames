"""Knight Moves (Family Games America): 7 columns x 8 ranks, source-checked.

Figure 1 of the printed instructions places five blocks at b1..f1 and
b8..f8, with spheres on d1 and d8. As per the explicit instruction,
ONLY opponent blocks obstruct straight-line sphere passes. Friendly
blocks may be passed over without landing on them. Arbitrary straight
lattice direction is modeled (no queen-only restriction). Results from
this module are not interchangeable with historical 7x7 experiments.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from math import gcd
from typing import Iterable
import json

SIZE = 7  # number of columns (a..g)
HEIGHT = 8  # number of rows (1..8)
BOARD_CELLS = SIZE * HEIGHT
BLOCKS_PER_SIDE = 5
KNIGHT_DELTAS = tuple(sorted((dr, dc) for dr in (-2, -1, 1, 2)
                            for dc in (-2, -1, 1, 2) if abs(dr) != abs(dc)))


def square(name: str) -> int:
    """Convert a1..g8 to an index; row 1 is side 0's home edge."""
    if len(name) != 2 or name[0] not in 'abcdefg' or name[1] not in '12345678':
        raise ValueError(f'bad square: {name!r}')
    return (int(name[1]) - 1) * SIZE + ord(name[0]) - 97


def notation(idx: int) -> str:
    if not isinstance(idx, int) or idx < 0 or idx >= BOARD_CELLS:
        raise ValueError('square index outside board')
    return chr(97 + idx % SIZE) + str(idx // SIZE + 1)


@dataclass(frozen=True, slots=True)
class Board:
    blocks: tuple[tuple[int, ...], tuple[int, ...]]
    spheres: tuple[int, int]
    to_move: int = 0

    def __post_init__(self) -> None:
        if self.to_move not in (0, 1):
            raise ValueError('to_move must be 0 or 1')
        if len(self.blocks) != 2 or len(self.spheres) != 2:
            raise ValueError('two players required')
        if any(len(part) != BLOCKS_PER_SIDE or tuple(sorted(set(part))) != part
               for part in self.blocks):
            raise ValueError('each player needs five distinct, sorted blocks')
        occupied = self.blocks[0] + self.blocks[1]
        if any(not isinstance(p, int) or not 0 <= p < BOARD_CELLS for p in occupied):
            raise ValueError('invalid block location')
        if len(set(occupied)) != 2 * BLOCKS_PER_SIDE:
            raise ValueError('overlapping blocks')
        if any(self.spheres[who] not in self.blocks[who] for who in (0, 1)):
            raise ValueError('sphere must rest on an owned block')
        if (self.spheres[0] // SIZE == HEIGHT - 1 and
                self.spheres[1] // SIZE == 0):
            raise ValueError('simultaneous wins impossible in legal play')

    def to_dict(self) -> dict:
        return {'blocks': [[notation(p) for p in part] for part in self.blocks],
                'spheres': [notation(s) for s in self.spheres],
                'to_move': self.to_move}

    @classmethod
    def from_dict(cls, obj: dict) -> Board:
        if set(obj) != {'blocks', 'spheres', 'to_move'}:
            raise ValueError('expected blocks, spheres, to_move')
        blocks = tuple(tuple(sorted(square(p) for p in part)) for part in obj['blocks'])
        spheres = tuple(square(p) for p in obj['spheres'])
        return cls(blocks, spheres, obj['to_move'])

    def occupied(self) -> frozenset[int]:
        return frozenset(self.blocks[0] + self.blocks[1])

    def winner(self) -> int | None:
        if self.spheres[0] // SIZE == HEIGHT - 1:
            return 0
        if self.spheres[1] // SIZE == 0:
            return 1
        return None


@dataclass(frozen=True, slots=True)
class Move:
    kind: str
    path: tuple[int, ...]

    def __str__(self) -> str:
        return self.kind + ':' + '-'.join(map(notation, self.path))


def line_clear(src: int, dst: int, occupied: frozenset[int],
               mode: str = 'enemy', enemy: frozenset[int] = frozenset()) -> bool:
    """Any straight lattice segment, not queen-directions only.

    Official rule is mode='enemy': only opponents block a direct pass.
    mode='all' is retained as an explicitly nonofficial comparison mode.
    """
    if mode not in ('all', 'enemy'):
        raise ValueError('mode must be all or enemy')
    r1, c1 = divmod(src, SIZE)
    r2, c2 = divmod(dst, SIZE)
    dr, dc = r2 - r1, c2 - c1
    steps = gcd(abs(dr), abs(dc))
    if not steps:
        return False
    sr, sc = dr // steps, dc // steps
    blockers = occupied if mode == 'all' else enemy
    return not any((r1 + i * sr) * SIZE + c1 + i * sc in blockers
                   for i in range(1, steps))


def legal_moves(board: Board, mode: str = 'enemy') -> tuple[Move, ...]:
    """One move per resulting board; multi-hop sphere paths use BFS.

    BFS visits no block twice. A goal-edge arrival ends the game immediately.
    """
    if mode not in ('all', 'enemy'):
        raise ValueError('mode must be all or enemy')
    if board.winner() is not None:
        return ()
    who = board.to_move
    occupied = board.occupied()
    enemy = frozenset(board.blocks[1 - who])
    result: list[Move] = []
    for src in board.blocks[who]:
        if src == board.spheres[who]:
            continue
        row, col = divmod(src, SIZE)
        for dr, dc in KNIGHT_DELTAS:
            nr, nc = row + dr, col + dc
            if 0 <= nr < HEIGHT and 0 <= nc < SIZE:
                dst = nr * SIZE + nc
                if dst not in occupied:
                    result.append(Move('block', (src, dst)))
    # Directed graph of currently possible sphere passes, compressed into
    # one deterministic shortest path for each destination.
    root = board.spheres[who]
    paths: dict[int, tuple[int, ...]] = {root: (root,)}
    queue = deque([root])
    goal_row = HEIGHT - 1 if who == 0 else 0
    while queue:
        src = queue.popleft()
        if src != root and src // SIZE == goal_row:
            continue
        for dst in board.blocks[who]:
            if dst in paths or not line_clear(src, dst, occupied, mode, enemy):
                continue
            path = paths[src] + (dst,)
            paths[dst] = path
            queue.append(dst)
            result.append(Move('sphere', path))
    return tuple(sorted(result, key=lambda m: (m.kind, m.path)))


def apply_move(board: Board, move: Move, mode: str = 'enemy') -> Board:
    if move not in legal_moves(board, mode):
        raise ValueError(f'illegal move: {move}')
    who = board.to_move
    spheres = list(board.spheres)
    blocks = list(board.blocks)
    if move.kind == 'block':
        src, dst = move.path
        blocks[who] = tuple(sorted((set(blocks[who]) - {src}) | {dst}))
    else:
        spheres[who] = move.path[-1]
    return Board(tuple(blocks), tuple(spheres), 1 - who)


def _unchecked_apply(board: Board, move: Move) -> Board:
    who = board.to_move
    if move.kind == 'sphere':
        spheres = list(board.spheres)
        spheres[who] = move.path[-1]
        return Board(board.blocks, tuple(spheres), 1 - who)
    blocks = list(board.blocks)
    blocks[who] = tuple(sorted((set(blocks[who]) - {move.path[0]}) | {move.path[1]}))
    return Board(tuple(blocks), board.spheres, 1 - who)


@dataclass(slots=True)
class SearchResult:
    value: int  # +1 proven win, -1 proven loss, 0 unresolved (NOT proven draw)
    line: tuple[Move, ...]
    nodes: int
    depth_plies: int

    def to_dict(self) -> dict:
        return {'value': self.value,
                'status': {1: 'PROVEN_WIN_WITHIN_HORIZON',
                           -1: 'PROVEN_LOSS_WITHIN_HORIZON',
                           0: 'UNRESOLVED'}[self.value],
                'line': [str(move) for move in self.line],
                'nodes': self.nodes, 'depth_plies': self.depth_plies}


def solve(board: Board, depth_plies: int = 3, mode: str = 'enemy') -> SearchResult:
    """Depth-bounded perfect-information minimax with an exact trinary horizon.

    A 0 does NOT mean a draw: it includes unresolved search horizon.
    Nonterminal no-move positions are treated as unresolved, not a loss.
    """
    if not 0 <= depth_plies <= 32:
        raise ValueError('depth_plies must be 0..32')
    if mode not in ('all', 'enemy'):
        raise ValueError('invalid line blocking mode')
    nodes = 0

    @lru_cache(maxsize=None)
    def visit(state: Board, remaining: int) -> tuple[int, tuple[Move, ...]]:
        nonlocal nodes
        nodes += 1
        winner = state.winner()
        if winner is not None:
            return (1 if winner == state.to_move else -1), ()
        if remaining == 0:
            return 0, ()
        moves = legal_moves(state, mode)
        if not moves:
            return 0, ()
        best = -2
        best_line: tuple[Move, ...] = ()
        for move in moves:
            score, child_line = visit(_unchecked_apply(state, move), remaining - 1)
            score = -score
            if score > best:
                best, best_line = score, (move,) + child_line
            # +1 is maximal; no need to inspect other legal choices.
            if best == 1:
                break
        return best, best_line

    outcome, pv = visit(board, depth_plies)
    return SearchResult(outcome, pv, nodes, depth_plies)


def winning_first_moves(board: Board, depth_plies: int, mode: str = 'enemy') -> tuple[Move, ...]:
    """Enumerate all first moves leading to a certified forced win."""
    return tuple(m for m in legal_moves(board, mode)
                 if solve(_unchecked_apply(board, m), depth_plies - 1, mode).value == -1)


def transform(board: Board, kind: str) -> Board:
    """Goal-preserving symmetries; up/down transforms exchange the players."""
    if kind not in ('identity', 'mirror_lr', 'flip_ud_swap', 'rotate180_swap'):
        raise ValueError('unknown symmetry')

    def mapped(p: int) -> int:
        r, c = divmod(p, SIZE)
        if kind in ('flip_ud_swap', 'rotate180_swap'):
            r = HEIGHT - 1 - r
        if kind in ('mirror_lr', 'rotate180_swap'):
            c = SIZE - 1 - c
        return r * SIZE + c

    swap = kind in ('flip_ud_swap', 'rotate180_swap')
    order = (1, 0) if swap else (0, 1)
    blocks = tuple(tuple(sorted(mapped(p) for p in board.blocks[who])) for who in order)
    spheres = tuple(mapped(board.spheres[who]) for who in order)
    return Board(blocks, spheres, 1 - board.to_move if swap else board.to_move)


def canonical_key(board: Board) -> str:
    def code(state: Board) -> str:
        return json.dumps([state.blocks, state.spheres, state.to_move], separators=(',', ':'))
    return min(code(transform(board, kind)) for kind in
               ('identity', 'mirror_lr', 'flip_ud_swap', 'rotate180_swap'))


def puzzle_id(board: Board) -> str:
    return sha256(canonical_key(board).encode('ascii')).hexdigest()[:16]


def render(board: Board) -> str:
    rows = []
    for r in range(HEIGHT - 1, -1, -1):
        symbols = []
        for c in range(SIZE):
            p = r * SIZE + c
            if p == board.spheres[0]:
                mark = 'O'
            elif p == board.spheres[1]:
                mark = 'X'
            elif p in board.blocks[0]:
                mark = 'o'
            elif p in board.blocks[1]:
                mark = 'x'
            else:
                mark = '.'
            symbols.append(mark)
        rows.append(f'{r+1} ' + ' '.join(symbols))
    return '\n'.join(rows + ['  a b c d e f g', 'O/X: spheres; o/x: blocks'])


def official_opening(to_move: int = 0) -> Board:
    """Figure 1: each player has five blocks on its home rank, sphere central."""
    return Board(
        (tuple(square(col + '1') for col in 'bcdef'),
         tuple(square(col + '8') for col in 'bcdef')),
        (square('d1'), square('d8')),
        to_move)


def model_specification() -> dict:
    """Machine-readable version gate: never mix 7x7 and 7x8 census results."""
    return {
        'model_id': 'FGA-KNIGHT-MOVES-7x8-2026-11-12',
        'columns': SIZE, 'ranks': HEIGHT,
        'blocks_per_player': BLOCKS_PER_SIDE,
        'official_opening': official_opening().to_dict(),
        'sphere_pass_blockers': 'opponent_blocks_only',
        'sphere_pass_directions': 'any_straight_lattice_line',
        'sphere_pass_intermediate_blocks': 'no_repeat_landings',
        'goal': 'opposite_home_edge',
        'unresolved_conventions': ['repetition', 'no_legal_move']
    }
