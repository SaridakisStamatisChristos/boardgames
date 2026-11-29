/* Experimental restrained cycle policies, derived from frozen cycle.js 420c3b25. */
(function installGuarded(root){'use strict';
const B=typeof module==='object'&&module.exports?require('../bitboard.js'):root.QuixoBits;
const M=1000000, INF=2000000, other=p=>3-p;
const transforms=Array.from({length:8},(_,s)=>Array.from({length:25},(_,i)=>{let r=i/5|0,c=i%5;if(s>=4)c=4-c;for(let j=0;j<s%4;j++)[r,c]=[c,4-r];return r*5+c;}));
const inverses=transforms.map(t=>{const a=[];t.forEach((v,i)=>a[v]=i);return a;});
const rows=transforms.map(t=>Array.from({length:5},(_,r)=>Array.from({length:32},(_,v)=>{let m=0;for(let c=0;c<5;c++)if(v&(1<<c))m|=1<<t[5*r+c];return m;})));
function transform(mask,s){const t=rows[s];return t[0][mask&31]|t[1][mask>>>5&31]|t[2][mask>>>10&31]|t[3][mask>>>15&31]|t[4][mask>>>20&31];}
function canonical(x,o,p,symmetry=true){if(p===2)[x,o]=[o,x];let key=B.key(x,o),s=0;if(symmetry)for(let i=1;i<8;i++){const k=B.key(transform(x,i),transform(o,i));if(k<key){key=k;s=i;}}return {key,s};}
const code=(f,t)=>25*f+t, moveCode=m=>code(m.from,m.to), mapCode=(m,t)=>code(t[m/25|0],t[m%25]);
const encodeMate=(v,ply)=>v>M-100?v+ply:v< -M+100?v-ply:v;
const decodeMate=(v,ply)=>v>M-100?v-ply:v< -M+100?v+ply:v;
const POLICIES=Object.freeze({
  all:Object.freeze({table:1,symmetry:1,pvs:1,ordering:1}),
  shallow:Object.freeze({table:1,symmetry:2,pvs:2,ordering:2}),
  selective:Object.freeze({table:2,symmetry:3,pvs:3,ordering:2}),
  conservative:Object.freeze({table:2,symmetry:4,pvs:4,ordering:3}),
  none:Object.freeze({table:9,symmetry:9,pvs:9,ordering:9}),
});
// A key namespace prevents mixing a noncanonical orientation and canonical orientation.
const NAMESPACE=2**50;
// Exact board identity plus side-to-move; no symmetry/color folding of history.
const stateKey=(x,o,p)=>2*B.key(x,o)+(p-1);
const MODES=Object.freeze(['cycle','threshold','guarded']);
// Prior-iteration signal is a heuristic, not a proof of current-depth advantage.
function penalty(mode,visits,priorScore,priorDepth){
 if(mode==='cycle')return visits;
 if(mode==='guarded'&&!(priorDepth>0&&priorScore>0))return 0;
 return Math.max(0,visits-1);
}
function bestMove(board,p,{depth=5,budget=45000,tableSize=32768,policy='shallow',history=[],mode='guarded'}={}){
 if(!MODES.includes(mode))throw Error('Invalid cycle mode');
 if(!Array.isArray(history)||history.length>1024)throw Error('Invalid history');
 const occurrences=new Map();
 for(const h of history){
   if(!h||typeof h!=='object')throw Error('Invalid history position');
   const [u,v]=B.pack(h.board,h.turn),k=stateKey(u,v,h.turn);
   occurrences.set(k,(occurrences.get(k)||0)+1);
 }
 if(!Object.hasOwn(POLICIES,policy))throw Error('Invalid adaptive policy');
 const thresholds=POLICIES[policy];
 const [x,o]=B.pack(board,p);if(!Number.isInteger(depth)||depth<1||depth>8||!Number.isSafeInteger(budget)||budget<1||!Number.isInteger(tableSize)||tableSize<0||tableSize>262144)throw Error('Invalid search options');if(B.win(x,o,p))return null;
 const tt=new Map(), killers=Array.from({length:depth+1},()=>[-1,-1]),hist=new Int32Array(2*625), STOP=Symbol('budget');let nodes=0,complete=0,hits=0,cutoffs=0,researches=0;
 function children(x,o,p,preferred=-1,ply=0,ordering=false){const seen=new Set(),out=[];for(const m of B.moves(x,o,p)){const [u,v]=B.shift(x,o,p,m),k=B.key(u,v);if(seen.has(k))continue;seen.add(k);const w=B.win(u,v,p),c=moveCode(m),score=w?(w===p?M:-M):B.evaluateMasks(u,v,p);let rank=score;if(!w&&ordering){if(c===preferred)rank+=100000;else if(c===killers[ply][0])rank+=3000;else if(c===killers[ply][1])rank+=2000;rank+=Math.min(1000,hist[(p-1)*625+c]);}out.push({m,x:u,o:v,w,score,rank});}return out.sort((a,b)=>b.rank-a.rank);}
 function put(k,e){if(!tableSize)return;const old=tt.get(k);if(old&&old.d>e.d)return;if(old&&old.d===e.d&&old.flag==='exact'&&e.flag!=='exact')return;if(!old&&tt.size>=tableSize)tt.delete(tt.keys().next().value);tt.set(k,e);}
 function search(x,o,p,d,alpha,beta,ply){if(nodes>=budget)throw STOP;nodes++;if(!d)return B.evaluateMasks(x,o,p);
   const useTable=tableSize>0&&d>=thresholds.table;
   const symmetry=d>=thresholds.symmetry, pvs=d>=thresholds.pvs, ordering=d>=thresholds.ordering;
   let key=0,s=0,e;
   if(useTable){const c=canonical(x,o,p,symmetry);key=c.key+(symmetry?NAMESPACE:0);s=c.s;e=tt.get(key);}
   let preferred=-1;
   if(e){preferred=e.move<0?-1:mapCode(e.move,inverses[s]);if(e.d===d){hits++;const val=decodeMate(e.value,ply);if(e.flag==='exact'||(e.flag==='lower'&&val>=beta)||(e.flag==='upper'&&val<=alpha)){cutoffs++;return val;}}}
   const a0=alpha,b0=beta;let best=-INF,pick=-1,first=true;
   for(const c of children(x,o,p,preferred,ply,ordering)){let v;if(c.w)v=c.w===p?M-ply:-M+ply;else if(pvs&&!first){v=-search(c.x,c.o,other(p),d-1,-alpha-1,-alpha,ply+1);if(v>alpha&&v<beta){researches++;v=-search(c.x,c.o,other(p),d-1,-beta,-alpha,ply+1);}}else v=-search(c.x,c.o,other(p),d-1,-beta,-alpha,ply+1);
     first=false;if(v>best){best=v;pick=moveCode(c.m);}if(v>alpha)alpha=v;if(alpha>=beta){if(ordering&&!c.w){const mc=moveCode(c.m),ks=killers[ply];if(ks[0]!==mc){ks[1]=ks[0];ks[0]=mc;}const i=(p-1)*625+mc;hist[i]=Math.min(1000,hist[i]+d*d);}break;}if(best===M-ply)break;
   }
   if(best===-INF)best=0;
   if(useTable)put(key,{d,value:encodeMate(best,ply),flag:best<=a0?'upper':best>=b0?'lower':'exact',move:pick<0?-1:mapCode(pick,transforms[s])});return best;
 }
 let ordered=children(x,o,p);if(!ordered.length)return null;
 for(const c of ordered)c.visits=occurrences.get(stateKey(c.x,c.o,other(p)))||0;
 // Static fallback remains score-first, including immediate wins.
 ordered.sort((a,b)=>b.score-a.score||penalty(mode,a.visits,0,0)-penalty(mode,b.visits,0,0));
 let chosen=ordered[0],score=chosen.score,passes=[];
 function result(){return {move:{from:chosen.m.from,to:chosen.m.to},score:score===0?0:score,depth:complete,nodes,stats:{hits,cutoffs,researches,entries:tt.size},passes};}
 if(chosen.w===p){complete=1;return result();}
 for(let d=1;d<=depth;d++){try{
   // Stable root sorting only. Strict improvement replaces the incumbent;
   // equal scores keep the least-visited optimal successor encountered first.
   // Preserve the previous best/static ordering within an equal visit bucket.
   const priorScore=score,priorDepth=complete;
   ordered.sort((a,b)=>penalty(mode,a.visits,priorScore,priorDepth)-penalty(mode,b.visits,priorScore,priorDepth));
   let best=-INF,pick=ordered[0];for(const c of ordered){const v=c.w?(c.w===p?M:-M):-search(c.x,c.o,other(p),d-1,-INF,-best,1);if(v>best){best=v;pick=c;}}chosen=pick;score=best;complete=d;passes.push({depth:d,priorDepth,priorScore:priorScore===0?0:priorScore,score:best===0?0:best,move:{from:pick.m.from,to:pick.m.to},visits:pick.visits,penalty:penalty(mode,pick.visits,priorScore,priorDepth)});ordered=[pick,...ordered.filter(c=>c!==pick)];}catch(e){if(e!==STOP)throw e;break;}}
 return result();
}
const api=Object.freeze({bestMove,stateKey,penalty,MODES});if(typeof module==='object'&&module.exports)module.exports=api;else root.QuixoGuardedExperimental=api;
})(globalThis);
