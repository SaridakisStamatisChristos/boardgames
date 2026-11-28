"use strict";
// Experimental solver: 16-bit occupancy and two 24-bit lanes of 3-bit piece codes.
// Each key lo + hi*2^24 is exact (48 bits). Ordering is identical to engine.js.
(function(root){
function makeBitboard(E){
 const pieces=".KQRBNP",SHIFT=16777216;
 const bitIndex=x=>31-Math.clz32(x),shift=i=>(i&7)*3;
 const attacks=Array.from({length:7},()=>new Uint16Array(16));
 const between=Array.from({length:7},()=>new Uint16Array(256));
 const rays={Q:[[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]],R:[[-1,0],[0,-1],[0,1],[1,0]],B:[[-1,-1],[-1,1],[1,-1],[1,1]]};
 const jumps={K:rays.Q,N:[[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]],P:[[-1,1],[1,1]]};
 for(let p=1;p<7;p++)for(let a=0;a<16;a++){
  const name=pieces[p];
  for(const [dx,dy] of rays[name]||jumps[name]){
   let mask=0;
   for(let x=a%4+dx,y=(a>>2)+dy;x>=0&&x<4&&y>=0&&y<4;x+=dx,y+=dy){
    const t=y*4+x;attacks[p][a]|=1<<t;between[p][a*16+t]=mask;
    mask|=1<<t;if(!rays[name])break;
   }
  }
 }
 function pack(b){E.validate(b);let lo=0,hi=0,occ=0,n=0;
  for(let i=0;i<16;i++){const p=pieces.indexOf(b[i]);if(!p)continue;
   occ|=1<<i;n++;if(i<8)lo|=p<<shift(i);else hi|=p<<shift(i);}
  return [lo,hi,occ,n];
 }
 const pieceAt=(lo,hi,i)=>((i<8?lo:hi)>>>shift(i))&7;
 function capture(lo,hi,a,t,p){const clear=7<<shift(a),dest=7<<shift(t),value=p<<shift(t);
  if(a<8)lo&=~clear;else hi&=~clear;
  if(t<8)lo=(lo&~dest)|value;else hi=(hi&~dest)|value;
  return [lo,hi];
 }
 function movesRaw(lo,hi,occ,keep){
  const out=[];
  for(let sources=occ;sources; sources&=sources-1){
   const a=bitIndex(sources&-sources),p=pieceAt(lo,hi,a);
   for(let targets=occ&attacks[p][a];targets;targets&=targets-1){
    const t=bitIndex(targets&-targets);
    if((keep&&pieceAt(lo,hi,t)===1)||(occ&between[p][a*16+t]))continue;
    out.push([a,t]);
   }
  }return out;
 }
 function moves(b,keep=false){const [lo,hi,occ]=pack(b);return movesRaw(lo,hi,occ,keep);}
 function solve(b,keep=false,budget=Infinity){
  const start=pack(b);if(budget!==Infinity&&(!Number.isSafeInteger(budget)||budget<1))throw Error("Invalid search budget");
  const failed=new Set();let visited=0;
  function visit(lo,hi,occ,n){
   if(n===1)return [];
   const key=lo+hi*SHIFT;if(failed.has(key))return null;
   if(++visited>budget)throw Error("Search budget reached; result unknown");
   for(let sources=occ;sources;sources&=sources-1){
    const a=bitIndex(sources&-sources),p=pieceAt(lo,hi,a);
    for(let targets=occ&attacks[p][a];targets;targets&=targets-1){
     const t=bitIndex(targets&-targets);
     if((keep&&pieceAt(lo,hi,t)===1)||(occ&between[p][a*16+t]))continue;
     const [l,h]=capture(lo,hi,a,t,p),tail=visit(l,h,occ^(1<<a),n-1);
     if(tail!==null)return [[a,t],...tail];
    }
   }
   failed.add(key);return null;
  }return visit(...start);
 }
 function analyze(b,keep=false,budget=50000){
  const start=pack(b);if(!Number.isSafeInteger(budget)||budget<1)throw Error("Invalid analysis budget");
  const memo=new Map(),limit=Symbol("budget");let visited=0;
  function visit(lo,hi,occ,n){
   const key=lo+hi*SHIFT;if(memo.has(key))return memo.get(key);
   if(++visited>budget)throw limit;
   if(n===1){const result={wins:1n,leaves:1n,p:1,legal:0,winning:0};memo.set(key,result);return result;}
   let wins=0n,leaves=0n,probability=0,legal=0,winning=0;
   for(let sources=occ;sources;sources&=sources-1){
    const a=bitIndex(sources&-sources),p=pieceAt(lo,hi,a);
    for(let targets=occ&attacks[p][a];targets;targets&=targets-1){
     const t=bitIndex(targets&-targets);
     if((keep&&pieceAt(lo,hi,t)===1)||(occ&between[p][a*16+t]))continue;
     const [l,h]=capture(lo,hi,a,t,p),child=visit(l,h,occ^(1<<a),n-1);
     legal++;if(child.wins>0n)winning++;wins+=child.wins;leaves+=child.leaves;probability+=child.p;
    }
   }
   const result={wins,leaves:legal?leaves:1n,p:legal?probability/legal:0,legal,winning};memo.set(key,result);return result;
  }
  try{
   const root=visit(...start),chance=root.p;
   return {complete:true,solutions:root.wins.toString(),terminalPaths:root.leaves.toString(),legalFirst:root.legal,winningFirst:root.winning,visited,randomWinProbability:chance,
    difficulty:root.wins===0n?"Unsolvable":chance>=0.5?"Forgiving":chance>=0.1?"Moderate":chance>=0.01?"Demanding":"Severe"};
  }catch(e){if(e!==limit)throw e;return {complete:false,visited:budget,legalFirst:movesRaw(...start.slice(0,3),keep).length};}
 }
 return Object.freeze({...E,moves,solve,analyze,searchBackend:"bitboard"});
}
if(typeof module==="object"&&module.exports)module.exports=makeBitboard;
else root.CaptureEngine=makeBitboard(root.CaptureEngine);
})(globalThis);
