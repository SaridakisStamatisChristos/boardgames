#!/usr/bin/env python3
"""Independent cross-product segment oracle and opening-reachable move differential."""
import argparse
import random
import subprocess

W,H=7,8
KN=((1,2),(1,-2),(-1,2),(-1,-2),(2,1),(2,-1),(-2,1),(-2,-1))

def sqname(i):
    return chr(97+i%W)+str(H-i//W)

def goal(i,side):
    return i//W == (0 if side==0 else H-1)

def clear(a,b,enemy,geometry):
    ar,ac=divmod(a,W);br,bc=divmod(b,W)
    dr,dc=br-ar,bc-ac
    if geometry=="queen" and not(dr==0 or dc==0 or abs(dr)==abs(dc)):
        return False
    norm=dr*dr+dc*dc
    return all((er-ar)*dc-(ec-ac)*dr != 0 or
               not(0<(er-ar)*dr+(ec-ac)*dc<norm)
               for k in enemy for er,ec in [divmod(k,W)])

def legal(state,geometry):
    me=state["stm"]
    own,foe=state["b"][me],state["b"][1-me]
    if any(goal(state["s"][i],i) for i in (0,1)):
        return set()
    occupied=set(state["b"][0])|set(state["b"][1])
    out=set()
    for f in own:
        if f==state["s"][me]:continue
        r,c=divmod(f,W)
        for dc,dr in KN:
            rr,cc=r+dr,c+dc
            if 0<=rr<H and 0<=cc<W and rr*W+cc not in occupied:
                out.add(sqname(f)+"-"+sqname(rr*W+cc))
    def visit(cur,seen):
        for t in own:
            if t in seen or not clear(cur,t,foe,geometry):
                continue
            out.add("S>"+sqname(t))
            if not goal(t,me):
                visit(t,seen|{t})
    visit(state["s"][me],{state["s"][me]})
    return out

def encoding(state):
    board=["."]*(W*H)
    for i in (0,1):
        for k in state["b"][i]:
            board[k]="w" if i==0 else "b"
        board[state["s"][i]]="W" if i==0 else "B"
    return "/".join("".join(board[j*W:(j+1)*W]) for j in range(H))+(" w" if state["stm"]==0 else " b")

def apply(state,move):
    b=[set(v) for v in state["b"]]
    s=list(state["s"]);me=state["stm"]
    def at(name):
        return (H-int(name[1]))*W+ord(name[0])-97
    if move.startswith("S>"):
        s[me]=at(move[2:])
    else:
        a,z=move.split("-")
        b[me].remove(at(a));b[me].add(at(z))
    return {"b":b,"s":s,"stm":1-me}

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument("--binary",default="./knight_moves_km007")
    ap.add_argument("--trials",type=int,default=175)
    ap.add_argument("--seed",type=int,default=20261112)
    args=ap.parse_args()
    rng=random.Random(args.seed)
    start={"b":[set((H-1)*W+c for c in range(1,6)),set(c for c in range(1,6))],
           "s":[(H-1)*W+3,3],"stm":0}
    seen={}
    for _ in range(args.trials):
        st=start
        for j in range(rng.randrange(1,24)):
            if any(goal(st["s"][k],k) for k in (0,1)):
                break
            seen[encoding(st)]=st
            choices=sorted(legal(st,"any"))
            if not choices:
                break
            st=apply(st,rng.choice(choices))
    for text,st in seen.items():
        for geometry in ("any","queen"):
            ref=legal(st,geometry)
            actual=set(subprocess.run([args.binary,"moves","--pos",text,"--geometry",geometry],
                                       check=True,capture_output=True,text=True).stdout.splitlines())
            if ref!=actual:
                raise AssertionError((geometry,text,sorted(ref-actual),sorted(actual-ref)))
    print(f"PASS {len(seen)} distinct opening-reachable positions, {len(seen)*2} complete legal move-set comparisons")
if __name__=="__main__":
    run()
