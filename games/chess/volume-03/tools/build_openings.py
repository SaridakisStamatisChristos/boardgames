#!/usr/bin/env python3
"""Chess Codex III: legal ECO named-line atlas, transposition graph, publication.

This validates a PINNED CC0 source; route moments are named-source exercises,
not unique engine-optimal moves. The global graph merges identical legal
states while keeping multiple route histories, names and outgoing moves.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
from collections import defaultdict
from datetime import datetime, timezone

import chess
import chess.pgn

SOURCE_REVISION="3fd6ce992679e4d991a6bb4dade71f2b826c568a"
BOOKS=(
    ("A00-A49","Flank and Irregular Opening Routes"),
    ("A50-A99","Queen-Pawn and Indian Crossroads"),
    ("B00-B49","Semi-Open Defense Routes"),
    ("B50-B99","Sicilian Move-Order Networks"),
    ("C00-C49","King-Pawn Structural Systems"),
    ("C50-C99","Classical Open Games and Spanish Systems"),
    ("D00-D49","Queen-Pawn and Queen's Gambit Structures"),
    ("D50-D99","Dense Queen-Pawn Theory and Counterplay"),
    ("E00-E49","Catalan and Nimzo-Related Routes"),
    ("E50-E99","Nimzo and King's Indian Routes"),
)
EXPECTED_ROWS={"a.tsv":823,"b.tsv":781,"c.tsv":1250,"d.tsv":644,"e.tsv":367}

def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()

def sha_file(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda:source.read(1024*1024),b""):
            digest.update(chunk)
    return digest.hexdigest()

def source_snapshot(root):
    root=Path(root)
    meta=json.loads((root/"source_manifest.json").read_text(encoding="utf8"))
    if meta["revision"]!=SOURCE_REVISION:
        raise RuntimeError("Source revision is not pinned target")
    records=[]
    for filename,expected in EXPECTED_ROWS.items():
        raw=(root/filename).read_bytes()
        if sha_bytes(raw)!=meta["files"][filename]["sha256"]:
            raise RuntimeError("Source SHA256 changed for "+filename)
        reader=csv.DictReader(io.StringIO(raw.decode("utf-8")),delimiter="\t")
        if reader.fieldnames!=["eco","name","pgn"]:
            raise RuntimeError("Source TSV schema mismatch")
        counter=0
        for counter,row in enumerate(reader,1):
            eco=row["eco"]
            if (len(eco)!=3 or eco[0].lower()!=filename[0] or
                    not eco[1:].isdigit() or not row["name"] or not row["pgn"]):
                raise ValueError("Malformed source row "+filename+":"+str(counter))
            rid=sha_bytes((SOURCE_REVISION+"|"+filename+"|"+str(counter)+"|"+
                        eco+"|"+row["name"]+"|"+row["pgn"]).encode())[:20]
            records.append({
                "record_id":"LC-"+rid, "source_filename":filename,
                "source_line":counter+1, "eco":eco,
                "name":row["name"], "pgn_source":row["pgn"],
            })
        if counter!=expected:
            raise RuntimeError("Unexpected source count "+filename+": "+str(counter))
    if len(records)!=3865:
        raise RuntimeError("Full opening record count changed")
    return records,meta

def key(board):
    """Canonical chess state; omit clocks but NEVER castling or legal EP."""
    return " ".join(board.fen(en_passant="legal").split()[:4])

def group_for(eco):
    return (ord(eco[0])-ord("A"))*2 + (1 if int(eco[1:])>=50 else 0)

def add_node(nodes,board,history):
    k=key(board)
    if k not in nodes:
        nodes[k]={
          "key":k,"example_fen":board.fen(en_passant="legal"),
          "histories":set(),"record_ids":set(),
          "named_terminals":set(),
          "outgoing":set(),
        }
    nodes[k]["histories"].add(tuple(history))
    return k

def parse_record(row,nodes,edges):
    """Use the python-chess PGN reader, then independently check each legal ply."""
    game=chess.pgn.read_game(io.StringIO(row["pgn_source"]+" *"))
    if game is None or game.errors:
        raise ValueError("PGN rejected for "+row["record_id"]+": "+str(game.errors if game else None))
    moves=list(game.mainline_moves())
    if not moves:
        raise ValueError("No moves in "+row["record_id"])
    board=chess.Board()
    path_uci=[]
    path_san=[]
    steps=[]
    book=group_for(row["eco"])
    for ply,move in enumerate(moves,1):
        before=board.copy(stack=False)
        start=add_node(nodes,before,path_uci)
        if move not in board.legal_moves:
            raise ValueError("Illegal source PGN move "+row["record_id"]+" ply "+str(ply))
        san=board.san(move)
        moved=board.piece_at(move.from_square)
        capture=board.is_capture(move)
        castle=board.is_castling(move)
        board.push(move)
        if not board.is_valid():
            raise ValueError("Invalid derived board at "+row["record_id"])
        after=add_node(nodes,board,path_uci+[move.uci()])
        end_state=board.fen(en_passant="legal")
        eid="ED-"+sha_bytes((start+"|"+move.uci()).encode())[:20]
        if eid not in edges:
            edges[eid]={
                "edge_id":eid,"from_key":start,"to_key":after,
                "move_uci":move.uci(),"move_san":san,
                "source_record_ids":set(),
            }
        elif (edges[eid]["from_key"]!=start or edges[eid]["to_key"]!=after or
              edges[eid]["move_uci"]!=move.uci()):
            raise RuntimeError("Graph edge hash collision")
        edges[eid]["source_record_ids"].add(row["record_id"])
        nodes[start]["record_ids"].add(row["record_id"])
        nodes[start]["outgoing"].add(eid)
        nodes[after]["record_ids"].add(row["record_id"])
        candidate={
            "id":"OP-"+sha_bytes((row["record_id"]+"|"+str(ply)).encode())[:20],
            "book":book+1,"eco":row["eco"],
            "target_opening":row["name"],
            "source_record_id":row["record_id"],
            "source_file":row["source_filename"],"source_line":row["source_line"],
            "ply":ply,"total_plies":len(moves),
            "route_prefix_san":list(path_san),
            "route_prefix_uci":list(path_uci),
            "fen":before.fen(en_passant="legal"),"key":start,
            "side_to_move":"White" if before.turn else "Black",
            "catalogued_next_san":san,"catalogued_next_uci":move.uci(),
            "edge_id":eid,
            "after_fen":end_state,
            "after_key":after,
            "observed": {
                "piece":chess.piece_name(moved.piece_type),
                "from":chess.square_name(move.from_square),
                "to":chess.square_name(move.to_square),
                "is_capture":capture,
                "is_castle":castle,
                "is_promotion":bool(move.promotion),
                "gives_check":board.is_check(),
            },
            "verification":{
                "legal_replay":True,"named_source":"pinned-CC0",
                "engine":"not_run","human_editorial":"pending",
            },
        }
        steps.append(candidate)
        path_uci.append(move.uci())
        path_san.append(san)
    final_key=key(board)
    nodes[final_key]["named_terminals"].add((row["eco"],row["name"]))
    row["terminal_fen"]=board.fen(en_passant="legal")
    row["terminal_key"]=final_key
    row["mainline_uci"]=path_uci
    row["mainline_san"]=path_san
    row["plies"]=len(moves)
    for pos,s in enumerate(steps):
        s["remaining_san"]=path_san[pos:]
        s["remaining_uci"]=path_uci[pos:]
        s["terminal_fen"]=row["terminal_fen"]
        s["terminal_key"]=final_key
        s["is_named_terminal_move"]=pos==len(steps)-1
    return steps

def graph_and_candidates(records):
    nodes={}
    edges={}
    by_book=[[] for _ in BOOKS]
    counts=[0]*len(BOOKS)
    for row in records:
        try:
            steps=parse_record(row,nodes,edges)
        except Exception as e:
            raise RuntimeError("Could not parse exact source row "+
                row["record_id"]+" / "+row["name"]+": "+str(e)) from e
        book=group_for(row["eco"])
        counts[book]+=1
        by_book[book].append((row,steps))
    if counts != [650,173,621,160,827,423,474,170,220,147]:
        raise RuntimeError("Pinned ECO distribution mismatch "+str(counts))
    return nodes,edges,by_book,counts

def select(by_book,target):
    if target<1: raise ValueError("Invalid requested exercise count")
    result=[]
    for index,bucket in enumerate(by_book):
        # Rotate over source names rather than fill with near-identical
        # early-move prefixes from the most prolific or longest single line.
        ordered=sorted(bucket,key=lambda pair:(pair[0]["eco"],pair[0]["name"],pair[0]["record_id"]))
        streams=[list(reversed(steps)) for _,steps in ordered]
        taken=[]
        depth=0
        while len(taken)<target:
            progress=False
            for stream in streams:
                if depth<len(stream):
                    taken.append(stream[depth])
                    progress=True
                    if len(taken)==target: break
            if not progress: break
            depth+=1
        if len(taken)!=target:
            raise RuntimeError("Book "+str(index+1)+" has only "+
                str(len(taken))+" route moments; wanted "+str(target))
        result.append(taken)
    return result

def attach_context(selected,nodes,edges):
    for group in selected:
        for p in group:
            n=nodes[p["key"]]
            recorded={edges[eid]["move_uci"] for eid in n["outgoing"]}
            p["catalogued_outgoing_uci"]=sorted(recorded)
            p["documented_continuation_count"]=len(recorded)
            p["node_route_count"]=len(n["record_ids"])
            p["node_history_count"]=len(n["histories"])
            p["named_terminal_at_current_state"]=[
                {"eco":eco,"name":name}
                for eco,name in sorted(n["named_terminals"])
            ]
            p["source_next_is_best_move"]="not established"

def evaluate_sample(selected,engine_path,depth,per_book,qa):
    if not engine_path or per_book<=0:
        qa["engine_reviewed"]=0
        qa["engine_agreeing"]=0
        return
    import chess.engine
    qa["engine_binary_sha256"]=sha_file(engine_path)
    qa["engine_path"]=engine_path
    qa["engine_depth_requested"]=depth
    qa["engine_multipv"]=2
    qa["engine_threads"]=1
    qa["engine_hash_mb"]=64
    qa["engine_reviewed"]=0
    qa["engine_agreeing"]=0
    qa["engine_disagreements"]=[]
    with chess.engine.SimpleEngine.popen_uci(engine_path) as eng:
        cfg={}
        if "Threads" in eng.options: cfg["Threads"]=1
        if "Hash" in eng.options: cfg["Hash"]=64
        if cfg: eng.configure(cfg)
        qa["engine_identity"]=eng.id
        for book,group in enumerate(selected,1):
            k=min(per_book,len(group))
            indices=sorted(set(min(len(group)-1,(i*len(group)+len(group)//2)//k)
                               for i in range(k)))
            for index in indices:
                p=group[index]
                board=chess.Board(p["fen"])
                infos=eng.analyse(board,chess.engine.Limit(depth=depth),multipv=2)
                if not isinstance(infos,list): infos=[infos]
                best=(infos[0]["pv"][0].uci() if infos and infos[0].get("pv")
                      else None)
                agreeing=best==p["catalogued_next_uci"]
                evidence={
                    "engine_best_uci":best,
                    "source_next_uci":p["catalogued_next_uci"],
                    "agrees_with_source":agreeing,
                    "depth_reported":infos[0].get("depth") if infos else None,
                    "depth_requested":depth,
                    "candidates":[z["pv"][0].uci() for z in infos if z.get("pv")],
                    "score_pov_active":str(infos[0]["score"].pov(board.turn))
                        if infos and infos[0].get("score") else None,
                }
                p["engine_evidence"]=evidence
                p["verification"]["engine"]="sampled_depth_"+str(depth)
                qa["engine_reviewed"]+=1
                if agreeing: qa["engine_agreeing"]+=1
                else: qa["engine_disagreements"].append({
                    "book":book,"route_id":p["id"],"evidence":evidence})
    qa["engine_does_not_certify_source_as_optimal"]=True

def compute_qa(records,nodes,edges,buckets,selected,source,meta):
    all_candidate_count=sum(sum(len(steps) for _,steps in group) for group in buckets)
    chosen=[p for group in selected for p in group]
    qa={
        "source_repository":meta["source_repository"],
        "source_revision":meta["revision"],"source_licenses":"CC0",
        "source_files":meta["files"],"total_source_rows":len(records),
        "source_rows_by_book":[len(x) for x in buckets],
        "all_source_route_moments":all_candidate_count,
        "selected_by_book":[len(g) for g in selected],
        "selected_route_moments":len(chosen),
        "selected_unique_route_ids":len({p["id"] for p in chosen}),
        "selected_unique_position_keys":len({p["key"] for p in chosen}),
        "selected_unique_position_move_edges":len({p["edge_id"] for p in chosen}),
        "graph_position_nodes":len(nodes),
        "graph_directed_edges":len(edges),
        "graph_nodes_reached_by_distinct_route_histories":
            sum(len(n["histories"])>1 for n in nodes.values()),
        "graph_nodes_with_multiple_documented_continuations":
            sum(len(n["outgoing"])>1 for n in nodes.values()),
        "graph_named_terminals":sum(bool(n["named_terminals"]) for n in nodes.values()),
        "all_records_legally_replayed":len(records),
        "selected_fen_and_next_uci_legally_replayed":len(chosen),
        "source_move_is_uniquely_best":"NOT CLAIMED",
        "editorially_reviewed":0,"publication_ready":False,
        "distribution_status":"computational draft",
        "source_dir":str(source),
        "completed_at_utc":datetime.now(timezone.utc).isoformat(),
    }
    return qa

def write_jsonl(path,items):
    with Path(path).open("w",encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item,ensure_ascii=False,sort_keys=True)+"\n")

def format_san(history,start_ply=0):
    if not history: return "(initial position)"
    # Number moves according to the complete original route, even in
    # partial continuation displays. UCI arrays remain canonical data.
    return " ".join(
        (str((start_ply+i)//2+1)+
         ("." if (start_ply+i)%2==0 else "...")+san)
        for i,san in enumerate(history)
    )

def explain(p):
    t=p["observed"]
    desc=(
      "This is a **source-recorded continuation**, not a proved unique or best move. "
      +"The "+t["piece"]+" moves from "+t["from"]+" to "+t["to"]+". "
    )
    if t["is_capture"]: desc+="It is a capture. "
    if t["is_castle"]: desc+="The move castles the king and rook. "
    if t["is_promotion"]: desc+="It promotes a pawn. "
    if t["gives_check"]: desc+="It gives check in the resulting position. "
    desc+=("The same canonical board position is reached by "+
           str(p["node_history_count"])+" distinct route histories in the "
           "entire source graph, with "+str(p["documented_continuation_count"])+
           " distinct named-source next moves. "
           "These figures describe the curated catalogue, not every legal or strong move.")
    return desc

def publish(records,nodes,edges,selected,qa,source_dir,out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    copy=out/"pinned_lichess_source"
    copy.mkdir(exist_ok=True)
    for name in list(EXPECTED_ROWS)+["README.md","COPYING.txt","source_manifest.json"]:
        shutil.copy2(Path(source_dir)/name,copy/name)
    copy=out/"editorial_sources"
    copy.mkdir(exist_ok=True)
    base=Path(__file__).resolve().parents[1]
    for rel in ("README.md","BOOK_EDITORIAL_NOTES.md","SOURCES_AND_METHOD.md",
                "editorial/THEORY_OF_OPENINGS.md"):
        shutil.copy2(base/rel,copy/Path(rel).name)
    write_jsonl(out/"named_openings.jsonl",records)
    write_jsonl(out/"opening_graph.jsonl",[
        {"key":k,"example_fen":n["example_fen"],
         "route_histories":len(n["histories"]),
         "source_records":len(n["record_ids"]),
         "documented_next_moves":len(n["outgoing"]),
         "named_terminals":[{"eco":eco,"name":name}
                            for eco,name in sorted(n["named_terminals"])]}
        for k,n in sorted(nodes.items())
    ])
    write_jsonl(out/"opening_edges.jsonl",[
        {"edge_id":e["edge_id"],"from_key":e["from_key"],
         "to_key":e["to_key"],"move_san":e["move_san"],
         "move_uci":e["move_uci"],"source_record_ids":sorted(e["source_record_ids"])}
        for e in sorted(edges.values(),key=lambda z:z["edge_id"])
    ])
    for index,group in enumerate(selected):
        title=BOOKS[index][1]
        folder=out/("book-"+str(index+1).zfill(2)+"-"+BOOKS[index][0].lower())
        folder.mkdir(exist_ok=True)
        write_jsonl(folder/"route_moments.jsonl",group)
        with (folder/"problems.md").open("w",encoding="utf8") as q, \
             (folder/"solutions.md").open("w",encoding="utf8") as a, \
             (folder/"route_moments.pgn").open("w",encoding="utf8") as pg:
            q.write("# Volume III, Book "+str(index+1)+": "+title+
                " — Exercises\n\n**Question:** reconstruct one CC0-catalogued "
                "move on the way to the named opening; this is not a search "
                "for a uniquely optimal move.\n\n")
            a.write("# Volume III, Book "+str(index+1)+": "+title+
                " — Answers\n\nEach printed next move is a legal catalogue "
                "continuation. Neither uniqueness nor modern engine "
                "optimality is implied. Review qa_manifest.json.\n\n")
            for j,p in enumerate(group,1):
                pre=("## "+str(j).zfill(4)+" — "+p["id"]+
                    "\n\n**"+p["side_to_move"]+" to move** · ECO "+
                    p["eco"]+" · Target named opening: **"+p["target_opening"]+
                    "**\n\nSource route so far: "+format_san(p["route_prefix_san"])+
                    "\n\nFEN: "+p["fen"]+"\n\n")
                q.write(pre+"Write the next move **on this named source line**. "
                    "Do not assume it is forced or the only playable move.\n\n---\n\n")
                a.write(pre+"**Catalogue continuation (SAN/UCI):** "+
                    p["catalogued_next_san"]+" / "+p["catalogued_next_uci"]+
                    "\n\nContinuation toward target: "+
                    format_san(p["remaining_san"],p["ply"]-1)+
                    "\n\n**Computed observation:** "+explain(p)+
                    "\n\n**Verification:** source-line legal=yes; engine="+
                    p["verification"]["engine"]+
                    "; causal editorial=unreviewed.\n\n---\n\n")
                game=chess.pgn.Game()
                board=chess.Board(p["fen"])
                game.setup(board)
                game.headers["Event"]="Chess Codex III route-context exercise"
                game.headers["Site"]="lichess-org/chess-openings CC0"
                game.headers["Round"]="?"
                game.headers["White"]="White"
                game.headers["Black"]="Black"
                game.headers["Result"]="*"
                game.headers["ECO"]=p["eco"]
                game.headers["Opening"]=p["target_opening"]
                game.headers["RouteId"]=p["id"]
                node=game
                for uci in p["remaining_uci"]:
                    move=chess.Move.from_uci(uci)
                    if move not in board.legal_moves:
                        raise RuntimeError("Exported continuation lost legality")
                    node=node.add_variation(move)
                    board.push(move)
                print(game,file=pg,end="\n\n")
    (out/"qa_manifest.json").write_text(
       json.dumps(qa,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf8")

def checksums(out):
    out=Path(out)
    lines=[]
    for file in sorted(out.rglob("*")):
        if not file.is_file() or file.name=="SHA256SUMS": continue
        lines.append(sha_file(file)+"  "+str(file.relative_to(out)))
    (out/"SHA256SUMS").write_text("\n".join(lines)+"\n",encoding="utf8")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-dir",required=True)
    ap.add_argument("--target-per-book",type=int,default=1000)
    ap.add_argument("--out",default="games/chess/build/openings-full")
    ap.add_argument("--engine")
    ap.add_argument("--depth",type=int,default=12)
    ap.add_argument("--engine-per-book",type=int,default=10)
    args=ap.parse_args()
    if args.target_per_book<1 or args.depth<1 or args.engine_per_book<0:
        ap.error("Counts and depth invalid")
    records,meta=source_snapshot(args.source_dir)
    nodes,edges,buckets,_=graph_and_candidates(records)
    selected=select(buckets,args.target_per_book)
    attach_context(selected,nodes,edges)
    qa=compute_qa(records,nodes,edges,buckets,selected,args.source_dir,meta)
    evaluate_sample(selected,args.engine,args.depth,args.engine_per_book,qa)
    publish(records,nodes,edges,selected,qa,args.source_dir,args.out)
    from print_openings import render_editions
    render_editions(selected,args.out)
    checksums(args.out)
    print(json.dumps({
        "source_records":qa["total_source_rows"],
        "all_source_route_moments":qa["all_source_route_moments"],
        "selected_route_moments":qa["selected_route_moments"],
        "distinct_selected_board_states":qa["selected_unique_position_keys"],
        "distinct_selected_graph_edges":qa["selected_unique_position_move_edges"],
        "engine_sample":qa["engine_reviewed"],
        "publication_ready":False
    },indent=2))

if __name__=="__main__":
    main()
