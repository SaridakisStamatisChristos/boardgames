/* Capture Atlas pure capture engine. */
(function(root){const engine=(function makeEngine(){
  "use strict";
  const limits={K:1,Q:1,R:2,B:2,N:2,P:2};
  const validIndex=i=>Number.isInteger(i)&&i>=0&&i<16;
  const count=b=>[...b].filter(x=>x!==".").length;
  function validate(b){
    if(typeof b!=="string"||b.length!==16||! /^[.KQRBNP]{16}$/.test(b)||count(b)<1)throw Error("Invalid board");
    for(const p of Object.keys(limits))if([...b].filter(x=>x===p).length>limits[p])throw Error("Inventory exceeded");
    return b;
  }
  function parse(fen){
    if(typeof fen!=="string"||fen.length!==19||! /^[.KQRBNP]{4}(\/[.KQRBNP]{4}){3}$/.test(fen))throw Error("Invalid layout");
    return validate(fen.split("/").reverse().join(""));
  }
  const sq=i=>{if(!validIndex(i))throw Error("Invalid square");return "abcd"[i%4]+(1+Math.floor(i/4));};
  const index=s=>{if(typeof s!=="string"||! /^[a-d][1-4]$/.test(s))throw Error("Invalid square");return (Number(s[1])-1)*4+"abcd".indexOf(s[0]);};
  // Geometry is immutable and independent of occupancy. null = unreachable,
  // [] = direct capture, nonempty array = intervening squares.
  function geometry(piece,a,t){
    if(a===t)return null;
    const dx=t%4-a%4,dy=Math.floor(t/4)-Math.floor(a/4),x=Math.abs(dx),y=Math.abs(dy);
    const diag=x===y&&x>0,straight=(x===0)!==(y===0);
    switch(piece){
      case "N":return x*y===2?[]:null;
      case "P":return x===1&&dy===1?[]:null;
      case "K":return Math.max(x,y)===1?[]:null;
      case "Q":if(!diag&&!straight)return null;break;
      case "R":if(!straight)return null;break;
      case "B":if(!diag)return null;break;
      default:return null;
    }
    const step=Math.sign(dx)+4*Math.sign(dy),path=[];
    for(let i=a+step;i!==t;i+=step)path.push(i);
    return path;
  }
  const paths=Object.create(null),targets=Object.create(null);
  for(const piece of Object.keys(limits)){
    paths[piece]=Array.from({length:16},(_,a)=>Array.from({length:16},(_,t)=>geometry(piece,a,t)));
    targets[piece]=paths[piece].map(row=>row.map((path,t)=>path===null?-1:t).filter(t=>t>=0));
  }
  function legalRaw(b,a,t,keepKing=false){
    if(!validIndex(a)||!validIndex(t)||a===t||b[a]==="."||b[t]==="."||(keepKing&&b[t]==="K"))return false;
    const path=paths[b[a]][a][t];if(path===null)return false;
    for(const i of path)if(b[i]!==".")return false;
    return true;
  }
  function legal(b,a,t,keepKing=false){try{validate(b);}catch{return false;}return legalRaw(b,a,t,keepKing);}
  function movesRaw(b,keepKing=false){
    const out=[];
    for(let a=0;a<16;a++)if(b[a]!==".")for(const t of targets[b[a]][a])if(legalRaw(b,a,t,keepKing))out.push([a,t]);
    return out;
  }
  function moves(b,keepKing=false){validate(b);return movesRaw(b,keepKing);}
  function applyRaw(b,a,t){const next=[...b];next[t]=next[a];next[a]=".";return next.join("");}
  function apply(b,a,t,keepKing=false){
    validate(b);if(!legalRaw(b,a,t,keepKing))throw Error("Illegal capture");
    return applyRaw(b,a,t);
  }
  function solve(b,keepKing=false,budget=Infinity){
    validate(b);if(budget!==Infinity&&(!Number.isSafeInteger(budget)||budget<1))throw Error("Invalid search budget");const memo=new Map();let visited=0;
    function visit(s){
      if(count(s)===1)return [];
      if(memo.has(s))return memo.get(s);
      if(++visited>budget)throw Error("Search budget reached; result unknown");
      for(const m of movesRaw(s,keepKing)){const tail=visit(applyRaw(s,...m));if(tail!==null){const result=[m,...tail];memo.set(s,result);return result;}}
      memo.set(s,null);return null;
    }
    return visit(b);
  }
  function state(b,keepKing=false){validate(b);return count(b)===1?"won":moves(b,keepKing).length?"playing":"stuck";}
  function replay(b,sequence,keepKing=false){
    validate(b);
    if(typeof sequence!=="string")throw Error("Invalid solution");
    if(count(b)===1&&sequence.trim()==="")return b;
    for(const step of sequence.split(/\s*;\s*/)){
      const match=/^([KQRBNP]) ([a-d][1-4])x([a-d][1-4])$/.exec(step);
      if(!match)throw Error("Bad solution syntax");
      const a=index(match[2]),t=index(match[3]);if(b[a]!==match[1])throw Error("Wrong moving piece");
      b=apply(b,a,t,keepKing);
    }
    if(count(b)!==1)throw Error("Incomplete solution");return b;
  }
  const fen=b=>{validate(b);return b.match(/.{4}/g).reverse().join("/");};
  // Counts ordered capture sequences, not distinct terminal boards.
  // A state budget makes exhaustive analysis safe for interactive use.
  function analyze(b,keepKing=false,budget=50000){
    validate(b);if(!Number.isSafeInteger(budget)||budget<1)throw Error("Invalid analysis budget");
    const memo=new Map();let visited=0;const limit=Symbol("budget");
    function visit(s){
      if(memo.has(s))return memo.get(s);
      if(++visited>budget)throw limit;
      if(count(s)===1){memo.set(s,{wins:1n,leaves:1n,p:1});return memo.get(s);}
      let wins=0n,leaves=0n,probability=0;
      const options=movesRaw(s,keepKing);
      for(const m of options){const child=visit(applyRaw(s,...m));wins+=child.wins;leaves+=child.leaves;probability+=child.p;}
      const out={wins,leaves:options.length?leaves:1n,p:options.length?probability/options.length:0};memo.set(s,out);return out;
    }
    const options=movesRaw(b,keepKing);
    try{
      const root=visit(b),winning=options.filter(m=>memo.get(applyRaw(b,...m)).wins>0n).length;
      // Uniform legal-move probability (floating point), computed in the same DAG pass.
      const chance=root.p;
      return {complete:true,solutions:root.wins.toString(),terminalPaths:root.leaves.toString(),legalFirst:options.length,winningFirst:winning,visited,randomWinProbability:chance,
        difficulty:root.wins===0n?"Unsolvable":chance>=0.5?"Forgiving":chance>=0.1?"Moderate":chance>=0.01?"Demanding":"Severe"};
    }catch(e){if(e!==limit)throw e;return {complete:false,visited:budget,legalFirst:options.length};}
  }
  // Reverse a legal capture, introducing exactly one inventory-valid victim.
  function generate(n,keepKing=false,rng=Math.random,attempts=200){
    if(!Number.isInteger(n)||n<2||n>10||!Number.isSafeInteger(attempts)||attempts<1||attempts>10000)throw Error("Invalid generator parameters");
    if(typeof rng!=="function")throw Error("Invalid random source");
    const random=()=>{const x=rng();if(typeof x!=="number"||!Number.isFinite(x)||x<0||x>=1)throw Error("Random source must return a number in [0,1)");return x;};
    const types=Object.keys(limits),pick=a=>a[Math.floor(random()*a.length)];
    for(let trial=0;trial<attempts;trial++){
      const initial=Array(16).fill(".");initial[Math.floor(random()*16)]=pick(types);
      let b=initial.join(""),line=[];
      while(count(b)<n){
        const choices=[],available=types.filter(p=>(!keepKing||p!=="K")&&[...b].filter(x=>x===p).length<limits[p]);
        for(let t=0;t<16;t++)if(b[t]!==".")for(let a=0;a<16;a++)if(b[a]===".")for(const victim of available){
          const c=[...b];c[a]=c[t];c[t]=victim;const s=c.join("");
          if(legalRaw(s,a,t,keepKing))choices.push({board:s,move:[a,t]});
        }
        if(!choices.length)break;
        const chosen=pick(choices);b=chosen.board;line.unshift(chosen.move);
      }
      if(count(b)===n)return {board:b,line};
    }
    return null;
  }
  return Object.freeze({parse,validate,count,sq,index,legal,moves,apply,solve,state,replay,fen,analyze,generate});
})();if(typeof module==='object'&&module.exports)module.exports=engine;else root.CaptureEngine=engine;})(globalThis);
