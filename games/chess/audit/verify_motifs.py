#!/usr/bin/env python3
"""Independent, non-engine 10,000-position strategy motif audit.

Recomputes ten families' deterministic geometry from raw FEN without using
the original producer's predicates. Flags genuine editorial category
mismatches separately from legality failures. Source ZIP is never altered.
"""
import argparse
import collections
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]

def board_from_fen(fen):
    board={}
    ranks=fen.split()[0].split("/")
    if len(ranks)!=8:raise ValueError("Not 8 FEN ranks")
    for rank,row in zip(range(8,0,-1),ranks):
        file=0
        for piece in row:
            if piece.isdigit():file+=int(piece)
            else:
                if file>=8:raise ValueError("FEN file overflow")
                board[chr(97+file)+str(rank)]=piece
                file+=1
        if file!=8:raise ValueError("FEN rank not 8 squares")
    return board

def own(piece,side):
    return piece.upper() if side=="White" else piece.lower()

def enemy_pawn(side):
    return "p" if side=="White" else "P"

def pawn_files(board,side):
    return [square[0] for square,piece in board.items()
            if piece==own("p",side)]

def islands(files):
    groups=[]
    for f in sorted(set(files)):
        if not groups or ord(f)!=ord(groups[-1][-1])+1:groups.append(f)
        else:groups[-1]+=f
    return groups

def verify_witness(board,kind,w,fen):
    if kind=="_isolated":
        side=w["side"];sq=w["pawn"]
        assert board.get(sq)==own("p",side)
        assert w["file"]==sq[0]
        assert all(abs(ord(f)-ord(sq[0]))!=1 for f in pawn_files(board,side))
        dr=1 if side=="White" else -1
        assert w["possible_blockade_square"]==sq[0]+str(int(sq[1])+dr)
    elif kind=="_doubled":
        side=w["side"]
        squares=sorted(sq for sq,piece in board.items()
                       if piece==own("p",side) and sq[0]==w["file"])
        assert len(squares)==w["pawn_count"]>=2
        assert sorted(w["pawns"])==squares
    elif kind=="_passed":
        sq=w["pawn"];side=w["side"]
        assert board.get(sq)==own("p",side)
        assert w["promotion_square"]==sq[0]+("8" if side=="White" else "1")
        assert w["relative_rank"]==(
            int(sq[1]) if side=="White" else 9-int(sq[1]))
        for t,piece in board.items():
            if piece!=enemy_pawn(side) or abs(ord(t[0])-ord(sq[0]))>1:
                continue
            # Only strictly *ahead*, not pawns on the same rank.
            if side=="White":assert int(t[1])<=int(sq[1])
            else:assert int(t[1])>=int(sq[1])
    elif kind=="_majorities":
        wing=w["wing"]
        files="abc" if wing=="queenside" else "fgh"
        wcount=sum(sq[0] in files and piece=="P"
                   for sq,piece in board.items())
        bcount=sum(sq[0] in files and piece=="p"
                   for sq,piece in board.items())
        assert (wcount,bcount)==(w["white_pawns"],w["black_pawns"])
        assert abs(wcount-bcount)==w["difference"]>0
        assert ("White" if wcount>bcount else "Black")==w["larger_side"]
    elif kind=="_rook_files":
        side=w["side"];sq=w["rook"]
        assert board.get(sq)==own("r",side)
        assert sq[0]==w["file"]
        friend=sum(t[0]==w["file"] and piece==own("p",side)
                   for t,piece in board.items())
        enemy=sum(t[0]==w["file"] and piece==enemy_pawn(side)
                  for t,piece in board.items())
        assert friend==0 and enemy==w["enemy_pawns_on_file"]
        assert w["file_type"]==("open" if enemy==0 else "semi-open")
    elif kind=="_outposts":
        side=w["side"]
        assert board.get(w["knight"])==own("n",side)
        assert all(board.get(t)==own("p",side)
                   for t in w["supporting_pawns"])
        assert w["enemy_pawns_in_potential_challenge_files"]==0
    elif kind=="_bishop_pair":
        white=sum(piece=="B" for piece in board.values())
        black=sum(piece=="b" for piece in board.values())
        assert (white,black)==(w["white_bishops"],w["black_bishops"])
        assert (white if w["holder"]=="White" else black)>=2
    elif kind=="_shelter":
        side=w["side"]
        assert board.get(w["king"])==own("k",side)
        shield=[sq for sq in w["immediate_shield_squares"]
                if board.get(sq)==own("p",side)]
        assert shield==w["friendly_pawn_shield"]
        assert len(shield)==w["shield_count"]
    elif kind=="_central_tension":
        side=w["side"];src=w["pawn_from"];dst=w["capture_on"]
        assert board.get(src)==own("p",side)
        # Promotion captures add a fifth UCI character, q/r/b/n.
        assert w["legal_uci"].startswith(src+dst)
        assert len(w["legal_uci"])==4 or (
            len(w["legal_uci"])==5 and w["legal_uci"][-1] in "qrbn")
        assert abs(ord(src[0])-ord(dst[0]))==1
        opposite=board.get(dst)
        if opposite is None:
            assert dst==fen.split()[3]
            return "en_passant"
        assert opposite.isupper()!=(side=="White")
        return "pawn_target" if opposite.lower()=="p" else "nonpawn_target"
    elif kind=="_islands":
        wi=islands(pawn_files(board,"White"))
        bi=islands(pawn_files(board,"Black"))
        assert wi==w["white_islands"] and bi==w["black_islands"]
        assert len(wi)==w["white_count"] and len(bi)==w["black_count"]
    else:raise ValueError("Unknown motif "+kind)
    return "checked"

def audit():
    archives=list((ROOT/"editions"/"volume-04").glob("*.zip"))
    if len(archives)!=1:raise ValueError("Volume IV canonical ZIP ambiguity")
    counts=collections.Counter();central=collections.Counter()
    nonpawn_records=[]
    faults=[]
    with zipfile.ZipFile(archives[0]) as archive:
        names=sorted(n for n in archive.namelist() if n.startswith("book-")
                     and n.endswith("/positions.jsonl"))
        if len(names)!=10:raise ValueError("Expected 10 strategy datasets")
        for name in names:
            for i,line in enumerate(archive.open(name),1):
                row=json.loads(line)
                board=board_from_fen(row["fen"])
                category=row["motif"]["predicate"]
                observed=[]
                try:
                    for witness in row["motif"]["witnesses"]:
                        result=verify_witness(board,category,witness,row["fen"])
                        observed.append(result)
                        if category=="_central_tension":
                            central[result]+=1
                    if row["motif"]["witness_count"]!=len(observed):
                        raise ValueError("Witness count mismatch")
                except Exception as exc:
                    faults.append({"source":name,"serial":i,"id":row["id"],
                                   "error":str(exc)})
                if "nonpawn_target" in observed:
                    nonpawn_records.append({"id":row["id"],"fen":row["fen"],
                          "source":name,"record_in_book":i,
                          "target_types":observed})
                counts[category]+=1
            if i!=1000:raise ValueError(name+" not 1000 records")
    if sum(counts.values())!=10000:
        raise ValueError("Total motif record count mismatch")
    return {"examined":10000,"category_counts":dict(sorted(counts.items())),
            "independent_geometric_assertion_errors":len(faults),
            "geometric_failure_examples":faults[:30],
            "central_capture_target_witnesses":dict(central),
            "central_positions_with_nonpawn_targets":len(nonpawn_records),
            "central_nonpawn_record_ids":nonpawn_records,
            "critical_note":"Central Pawn Tension and Breaks contains legal pawn "
                "captures of non-pawns; those source examples may not teach "
                "pawn-on-pawn tension. This is an EDITORIAL CATEGORY risk, "
                "not an illegal move or erroneous SAN claim."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",required=True)
    args=p.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    result=audit()
    (out/"MOTIF_AUDIT.json").write_text(json.dumps(result,indent=2)+"\n")
    note=[
      "# Independent strategic-geometry motif audit","",
      "Computed from raw FEN without calling the original production "
      "predicate implementation. The challenge is **structural geometry**, "
      "not strategic-plan optimality.","",
      "**Reviewed positions:** 10,000 across ten original themes.",
      "**Geometric assertion errors:** "+
          str(result["independent_geometric_assertion_errors"])+".",
      "**Editorial category warning:** "+
          str(result["central_positions_with_nonpawn_targets"])+
          " of the 1,000 Central Pawn Tension and Breaks examples contain "
          "at least one pawn capture of a knight, bishop, rook or queen.",
      "Witness targets: "+str(result["central_capture_target_witnesses"])+".",
      "",
      "A nonpawn capture is legally valid but does not by itself "
      "demonstrate an opposed-pawn structural tension. The list of "
      "affected study IDs is in MOTIF_AUDIT.json for expert review.",
      "",
      "All other verified geometry supports only its precise reported "
      "feature. No assertion of best strategic move or plan has been proved.",
      ""]
    (out/"MOTIF_AUDIT.md").write_text("\n".join(note))
    print("motifs",result["examined"],
          "geometry_failures",result["independent_geometric_assertion_errors"],
          "central_nonpawn_records",result["central_positions_with_nonpawn_targets"])
    if result["independent_geometric_assertion_errors"]:
        raise SystemExit(1)

if __name__=="__main__":
    main()
