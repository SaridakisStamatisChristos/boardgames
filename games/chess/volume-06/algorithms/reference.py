"""Executable, intentionally non-competitive finite-depth chess search reference.

No transposition cache on real chess: FIDE draw claims are history dependent.
A full root-window result is exact relative to the stated finite horizon and
leaf evaluator, never a solution of the entire game.
"""
from __future__ import annotations
from dataclasses import dataclass
import chess

INF=10**12
MATE=10**9
VALUES={chess.PAWN:100,chess.KNIGHT:320,chess.BISHOP:330,
        chess.ROOK:500,chess.QUEEN:900,chess.KING:0}

@dataclass(frozen=True)
class Result:
    value:int
    best_move:str | None
    nodes:int
    depth:int

def validate(board,depth):
    if not isinstance(depth,int) or depth<0:
        raise ValueError("negative or nonintegral depth")
    if not board.is_valid():
        raise ValueError("invalid standard chess board")

def material(board):
    side=board.turn
    return sum(v*(len(board.pieces(p,side))-len(board.pieces(p,not side)))
               for p,v in VALUES.items())

def terminal(board,claim_draw=False):
    out=board.outcome(claim_draw=claim_draw)
    if out is None:return None
    if out.winner is None:return 0
    return MATE if out.winner==board.turn else -MATE

def moves(board,order="natural"):
    m=list(board.legal_moves)
    if order=="natural":return m
    if order=="reverse":return list(reversed(m))
    if order=="uci":return sorted(m,key=lambda move:move.uci())
    if order=="captures":
        return sorted(m,key=lambda move:(not board.is_capture(move),move.uci()))
    raise ValueError("unsupported search move ordering")

def perft(board,depth):
    """Count legal move routes at depth. No automatic or claimable draw pruning."""
    validate(board,depth)
    def walk(d):
        if d==0:return 1
        if d==1:return board.legal_moves.count()
        count=0
        for move in board.legal_moves:
            board.push(move)
            try:count+=walk(d-1)
            finally:board.pop()
        return count
    return walk(depth)

def negamax(board,depth,*,order="natural",claim_draw=False):
    validate(board,depth)
    visited=0
    def rec(d):
        nonlocal visited
        visited+=1
        value=terminal(board,claim_draw)
        if value is not None:return value,None
        if d==0:return material(board),None
        best=-INF
        choice=None
        for m in moves(board,order):
            board.push(m)
            try:child,_=rec(d-1)
            finally:board.pop()
            if -child>best:
                best,choice=-child,m
        return best,choice
    value,move=rec(depth)
    return Result(value,move.uci() if move else None,visited,depth)

def alphabeta(board,depth,*,order="natural",claim_draw=False):
    validate(board,depth)
    visited=0
    def rec(d,alpha,beta):
        nonlocal visited
        visited+=1
        value=terminal(board,claim_draw)
        if value is not None:return value,None
        if d==0:return material(board),None
        best=-INF
        choice=None
        for m in moves(board,order):
            board.push(m)
            try:child,_=rec(d-1,-beta,-alpha)
            finally:board.pop()
            score=-child
            if score>best:best,choice=score,m
            alpha=max(alpha,score)
            if alpha>=beta:break
        return best,choice
    value,move=rec(depth,-INF,INF)
    return Result(value,move.uci() if move else None,visited,depth)

def graph_key(board):
    """Four FEN fields are fine for opening geometry; NOT for draw-sensitive TT."""
    return " ".join(board.fen(en_passant="legal").split()[:4])

def history_key(board):
    """Conservative but costly full-history teaching key."""
    return (board.fen(en_passant="legal"),tuple(x.uci() for x in board.move_stack))

def replay(moves_uci,fen=None):
    board=chess.Board(fen) if fen else chess.Board()
    if not board.is_valid():raise ValueError("invalid initial board")
    for uci in moves_uci:
        move=chess.Move.from_uci(uci)
        if move not in board.legal_moves:
            raise ValueError("illegal move "+uci)
        board.push(move)
    return board
