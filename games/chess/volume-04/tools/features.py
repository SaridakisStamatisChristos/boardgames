"""Pure chess-geometry witnesses for ten strategic themes.

None of the returned indicators claims a good plan, winning evaluation,
mate threat, or objectively correct move. Every witness is mechanically
auditable from the supplied chess.Board.
"""
from __future__ import annotations
import chess

BOOKS=(
 ("isolated-pawns","Isolated Pawns and Blockade"),
 ("doubled-pawns","Doubled Pawns and File Concessions"),
 ("passed-pawns","Passed Pawns and Restraint"),
 ("wing-majorities","Wing Majorities and Pawn Races"),
 ("rook-files","Open Files and Rook Activity"),
 ("knight-outposts","Knight Outposts and Weak Squares"),
 ("bishop-pair","The Bishop Pair and Material Imbalances"),
 ("king-shelter","Local Pawn Shelter and King Safety"),
 ("central-tension","Central Pawn Tension and Breaks"),
 ("pawn-islands","Pawn Islands and Structural Fragmentation"),
)

def color_name(color):
    return "White" if color else "Black"

def sqname(square):
    return chess.square_name(square)

def pawns(board,color):
    return list(board.pieces(chess.PAWN,color))

def files_of_squares(squares):
    return [chess.square_file(s) for s in squares]

def file_counts(board,color):
    counts=[0]*8
    for sq in pawns(board,color):
        counts[chess.square_file(sq)]+=1
    return counts

def islands(counts):
    pieces=[]
    current=[]
    for f,n in enumerate(counts):
        if n:
            current.append("abcdefgh"[f])
        elif current:
            pieces.append("".join(current))
            current=[]
    if current:pieces.append("".join(current))
    return pieces

def _isolated(board):
    evidence=[]
    for color in (True,False):
        fs=set(files_of_squares(pawns(board,color)))
        for square in pawns(board,color):
            f=chess.square_file(square)
            if (f-1) not in fs and (f+1) not in fs:
                evidence.append({"side":color_name(color),"pawn":sqname(square),
                   "file":"abcdefgh"[f],
                   "possible_blockade_square":sqname(square+(8 if color else -8))
                       if 0<=square+(8 if color else -8)<64 else None})
    return evidence

def _doubled(board):
    evidence=[]
    for color in (True,False):
        fs=file_counts(board,color)
        for f,n in enumerate(fs):
            if n>=2:
                evidence.append({"side":color_name(color),
                  "file":"abcdefgh"[f],"pawn_count":n,
                  "pawns":[sqname(s) for s in pawns(board,color)
                           if chess.square_file(s)==f]})
    return evidence

def _passed(board):
    evidence=[]
    for color in (True,False):
        enemy=pawns(board,not color)
        for sq in pawns(board,color):
            rank=chess.square_rank(sq)
            relative=rank if color else 7-rank
            if relative<2:continue
            file=chess.square_file(sq)
            ahead=[opp for opp in enemy
                   if abs(chess.square_file(opp)-file)<=1
                   and ((chess.square_rank(opp)>rank) if color
                        else (chess.square_rank(opp)<rank))]
            if not ahead:
                evidence.append({"side":color_name(color),
                  "pawn":sqname(sq),"relative_rank":relative+1,
                  "promotion_square":"abcdefgh"[file]+("8" if color else "1")})
    return evidence

def _majorities(board):
    evidence=[]
    a=file_counts(board,True)
    b=file_counts(board,False)
    for label,lo,hi in (("queenside",0,3),("kingside",5,8)):
        w=sum(a[lo:hi]); black=sum(b[lo:hi])
        if w+black>=3 and w!=black:
            evidence.append({"wing":label,"white_pawns":w,"black_pawns":black,
                "larger_side":"White" if w>black else "Black",
                "difference":abs(w-black)})
    return evidence

def _rook_files(board):
    evidence=[]
    for color in (True,False):
        own=file_counts(board,color)
        other=file_counts(board,not color)
        for sq in board.pieces(chess.ROOK,color):
            f=chess.square_file(sq)
            if own[f]==0:
                evidence.append({"side":color_name(color),"rook":sqname(sq),
                   "file":"abcdefgh"[f],
                   "file_type":"open" if other[f]==0 else "semi-open",
                   "enemy_pawns_on_file":other[f]})
    return evidence

def _outposts(board):
    evidence=[]
    for color in (True,False):
        foe=pawns(board,not color)
        own_pawns=set(pawns(board,color))
        for square in board.pieces(chess.KNIGHT,color):
            rank=chess.square_rank(square)
            if (color and rank<4) or (not color and rank>3):continue
            supporters=sorted(own_pawns.intersection(board.attackers(color,square)))
            if not supporters:continue
            file=chess.square_file(square)
            possible_challengers=[
                sq for sq in foe
                if abs(chess.square_file(sq)-file)==1
                and ((chess.square_rank(sq)>rank) if color
                     else (chess.square_rank(sq)<rank))]
            if possible_challengers:continue
            evidence.append({"side":color_name(color),
                 "knight":sqname(square),
                 "supporting_pawns":[sqname(s) for s in supporters],
                 "enemy_pawns_in_potential_challenge_files":0,
                 "qualification":"pawn-secure candidate; other pieces can exchange"})
    return evidence

def _bishop_pair(board):
    evidence=[]
    w=len(board.pieces(chess.BISHOP,True))
    b=len(board.pieces(chess.BISHOP,False))
    if w>=2 and b<2:
        evidence.append({"holder":"White","white_bishops":w,"black_bishops":b})
    if b>=2 and w<2:
        evidence.append({"holder":"Black","white_bishops":w,"black_bishops":b})
    return evidence

def _shelter(board):
    evidence=[]
    for color in (True,False):
        king=board.king(color)
        if king is None:continue
        f=chess.square_file(king)
        rr=chess.square_rank(king)+(1 if color else -1)
        if not 0<=rr<=7:continue
        zone=[chess.square(ff,rr) for ff in range(max(0,f-1),min(7,f+1)+1)]
        owned=set(pawns(board,color))
        defended=[sqname(s) for s in zone if s in owned]
        if len(defended)<=1:
            evidence.append({"side":color_name(color),
                "king":sqname(king),
                "immediate_shield_squares":[sqname(s) for s in zone],
                "friendly_pawn_shield":defended,"shield_count":len(defended),
                "caveat":"geometric pawn count is NOT an attack/evaluation"})
    return evidence

def _central_tension(board):
    """Only legal central pawn-on-pawn captures, including en passant.

    Captures of enemy *pieces* were formerly misclassified here. The
    2026-11-05 independent editorial review identified 243 unsupported
    records in archived Book 9; archived original records remain immutable.
    """
    evidence=[]
    for move in board.legal_moves:
        piece=board.piece_at(move.from_square)
        if (piece and piece.piece_type==chess.PAWN
                and chess.square_file(move.from_square) in (2,3,4,5)
                and chess.square_file(move.to_square) in (2,3,4,5)
                and board.is_capture(move)
                and (board.is_en_passant(move) or
                     (board.piece_at(move.to_square) is not None
                      and board.piece_at(move.to_square).piece_type == chess.PAWN))):
            evidence.append({"side":color_name(board.turn),
              "pawn_from":sqname(move.from_square),
              "capture_on":sqname(move.to_square),
              "legal_san":board.san(move),"legal_uci":move.uci()})
    return evidence

def _islands(board):
    w=islands(file_counts(board,True))
    b=islands(file_counts(board,False))
    if len(w)>1 or len(b)>1:
        return [{"white_islands":w,"black_islands":b,
                 "white_count":len(w),"black_count":len(b)}]
    return []

DETECTORS=(
 _isolated,_doubled,_passed,_majorities,_rook_files,
 _outposts,_bishop_pair,_shelter,_central_tension,_islands
)

def evaluate(board):
    if not board.is_valid():
        raise ValueError("Cannot classify an invalid board")
    result={}
    for book,detector in enumerate(DETECTORS):
        witnesses=detector(board)
        if witnesses:
            result[book]={
                "theme":BOOKS[book][1],
                "predicate":detector.__name__,
                "witnesses":witnesses[:12],
                "witness_count":len(witnesses),
                "predicate_verified":True,
                "strategic_merit":"not established by predicate",
            }
    return result
