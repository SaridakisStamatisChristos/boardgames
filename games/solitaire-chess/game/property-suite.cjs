"use strict";
// Independent bounded reference model. Does not use production moves/apply in its oracle.
function verify(E,P,{large=false}={}){
 function check(c,msg){if(!c)throw Error(msg);}
 function equal(a,b,msg){check(JSON.stringify(a)===JSON.stringify(b),msg+" got "+JSON.stringify(a)+" expected "+JSON.stringify(b));}
 function throws(fn,msg){let failed=false;try{fn()}catch{failed=true}check(failed,msg);}
 const types="KQRBNP",limits={K:1,Q:1,R:2,B:2,N:2,P:2};
 const rays={Q:[[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]],R:[[-1,0],[0,-1],[0,1],[1,0]],B:[[-1,-1],[-1,1],[1,-1],[1,1]]};
 const jumps={K:rays.Q,N:[[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]],P:[[-1,1],[1,1]]};
 const occupied=b=>b.split("").filter(p=>p!==".").length;
 const mirror=b=>b.match(/.{4}/g).map(r=>r.split("").reverse().join("")).join("");
 const reflect=i=>4*(i>>2)+3-i%4;
 function moves(b,keep){const out=[];for(let a=0;a<16;a++){let p=b[a];if(p===".")continue;for(const [dx,dy] of rays[p]||jumps[p])for(let x=a%4+dx,y=(a>>2)+dy;x>=0&&x<4&&y>=0&&y<4;x+=dx,y+=dy){let t=y*4+x;if(b[t]!=="."){if(!keep||b[t]!=="K")out.push([a,t]);break;}if(!rays[p])break;}}return out;}
 function apply(b,a,t){const arr=b.split("");arr[t]=arr[a];arr[a]=".";return arr.join("");}
 const sorted=ms=>ms.map(m=>m.join(":")).sort();
 function oracle(b,k,memo=new Map()){
  if(memo.has(b))return memo.get(b);
  if(occupied(b)===1)return {w:1n,l:1n,p:1,first:0};
  const ms=moves(b,k);if(!ms.length)return {w:0n,l:1n,p:0,first:0};
  let w=0n,l=0n,p=0,first=0;
  for(const [a,t] of ms){const c=oracle(apply(b,a,t),k,memo);w+=c.w;l+=c.l;p+=c.p/ms.length;if(c.w>0n)first++;}
  const result={w,l,p,first};memo.set(b,result);return result;
 }
 let seed=0x94cb21a;const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
 const sample=a=>a[Math.floor(rng()*a.length)];
 function arbitrary(n){const b=Array(16).fill("."),bag=Object.entries(limits).flatMap(([p,n])=>Array(n).fill(p));for(let i=0;i<n;i++){const a=sample(b.map((p,j)=>p==="."?j:-1).filter(j=>j>=0)),j=Math.floor(rng()*bag.length);b[a]=bag.splice(j,1)[0];}return b.join("");}
 let geometry=0,analyses=0,unsolvable=0,solvable=0;
 function probe(b,k,analyze){
  const ref=moves(b,k),got=E.moves(b,k);
  equal(sorted(got),sorted(ref),"geometry "+b+" "+k);geometry++;
  equal(sorted(E.moves(mirror(b),k)),sorted(ref.map(([a,t])=>[reflect(a),reflect(t)])),"reflection");
  for(const [a,t] of ref){equal(E.apply(b,a,t,k),apply(b,a,t),"capture result");check(occupied(E.apply(b,a,t,k))===occupied(b)-1,"piece conservation");}
  equal(E.state(b,k),occupied(b)===1?"won":ref.length?"playing":"stuck","terminal state");
  if(!analyze)return;
  const x=oracle(b,k),a=E.analyze(b,k,50000),s=E.solve(b,k);
  check(a.complete,"small analysis complete");equal(a.solutions,String(x.w),"sequence count");equal(a.terminalPaths,String(x.l),"terminal paths");equal(a.legalFirst,ref.length,"legal first");equal(a.winningFirst,x.first,"winning first");check(Math.abs(a.randomWinProbability-x.p)<1e-12,"probability");
  check((s!==null)===(x.w>0n),"solvability");
  if(s!==null){let v=b;equal(s.length,occupied(b)-1,"solution length");for(const [a,t] of s){check(moves(v,k).some(m=>m[0]===a&&m[1]===t),"witness legality");v=apply(v,a,t);}check(occupied(v)===1,"witness win");if(k&&b.includes("K"))check(v.includes("K"),"king survival");solvable++;}else unsolvable++;
  analyses++;
 }
 // Complete two-piece geometry, including all board edges and ordered types.
 for(let a=0;a<16;a++)for(let t=a+1;t<16;t++)for(const p of types)for(const q of types){
  if(p===q&&limits[p]===1)continue;const b=Array(16).fill(".");b[a]=p;b[t]=q;for(const k of [false,true])probe(b.join(""),k,large);
 }
 for(let n=1;n<=10;n++)for(let i=0;i<(large?160:12);i++){const b=arbitrary(n);equal(E.parse(E.fen(b)),b,"FEN roundtrip");for(const k of [false,true])probe(b,k,n<=5);}
 // Invalid moves and inventory; these checks are independent of archive data.
 const rook="R...P...........",single="K...............",pawn="P....R..........",king="RK..............";
 for(const b of [null,undefined,"R","R...............\n","XX..............","RRR.............","................",[]]){check(!E.legal(b,0,1),"invalid board accepted");throws(()=>E.moves(b),"invalid moves");}
 for(const i of [-1,16,NaN,Infinity,1.5,"1",null]){check(!E.legal(rook,0,i),"invalid coordinate");throws(()=>E.apply(rook,i,4),"invalid capture");}
 check(!E.legal(rook,0,0)&&!E.legal(rook,0,1),"non-capture");check(E.legal(pawn,0,5),"pawn fixture");
 check(E.legal(king,0,1,false)&&!E.legal(king,0,1,true),"king policy");
 equal(E.replay(single,""),single,"empty terminal replay");throws(()=>E.replay(rook,""),"incomplete replay");
 throws(()=>E.replay(rook,"B a1xa2"),"wrong piece");
 throws(()=>E.parse("..../..../..../K...\n"),"trailing FEN");
 const b=E.parse(".Q../..N./..../.KP.");throws(()=>E.solve(b,true,1),"solver budget");check(!E.analyze(b,true,1).complete,"analysis budget");
 for(const bad of [()=>1,()=>-1,()=>NaN,()=>Infinity,null])throws(()=>E.generate(2,false,bad,1),"bad RNG");
 for(const k of [false,true])for(let n=2;n<=10;n++)for(let i=0;i<(large?20:3);i++){
  const g=E.generate(n,k,rng);check(g,"generation");check(occupied(g.board)===n&&g.line.length===n-1,"generated count");let v=g.board;for(const [a,t] of g.line){check(moves(v,k).some(m=>m[0]===a&&m[1]===t),"generated witness");v=apply(v,a,t);}check(occupied(v)===1,"generated win");
 }
 const p=P.create(),q=P.create();
 for(const id of ["CA-0001","CA-28000","4-000001","4-380390"]){check(p.add(id),"add "+id);check(p.has(id),"has "+id);check(!p.add(id),"idempotence");}
 equal(p.count("atlas"),2,"atlas count");equal(p.count("census"),2,"census count");
 check(q.merge(p.encode()),"merge");equal(q.encode(),p.encode(),"roundtrip");check(!q.merge(p.encode()),"idempotent merge");
 for(const id of ["CA-0000","CA-28001","4-000000","4-380391","invalid",null]){check(!q.add(id),"bad ID");equal(P.index(id),-1,"invalid index");}
 return {geometry,analyses,solvable,unsolvable};
}
if(typeof module==="object")module.exports=verify;
