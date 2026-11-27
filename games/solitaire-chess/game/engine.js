/* Capture Atlas pure capture engine. */
(function(root){const engine=(function makeEngine(){
  "use strict";
  const limits={K:1,Q:1,R:2,B:2,N:2,P:2};
  const validIndex=i=>Number.isInteger(i)&&i>=0&&i<16;
  const count=b=>[...b].filter(x=>x!==".").length;
  function validate(b){
    if(typeof b!=="string"||! /^[.KQRBNP]{16}$/.test(b)||count(b)<1)throw Error("Invalid board");
    for(const p of Object.keys(limits))if([...b].filter(x=>x===p).length>limits[p])throw Error("Inventory exceeded");
    return b;
  }
  function parse(fen){
    if(typeof fen!=="string"||! /^[.KQRBNP]{4}(\/[.KQRBNP]{4}){3}$/.test(fen))throw Error("Invalid layout");
    return validate(fen.split("/").reverse().join(""));
  }
  const sq=i=>{if(!validIndex(i))throw Error("Invalid square");return "abcd"[i%4]+(1+Math.floor(i/4));};
  const index=s=>{if(typeof s!=="string"||! /^[a-d][1-4]$/.test(s))throw Error("Invalid square");return (Number(s[1])-1)*4+"abcd".indexOf(s[0]);};
  function legal(b,a,t,keepKing=false){
    if(!validIndex(a)||!validIndex(t)||a===t||b[a]==="."||b[t]==="."||(keepKing&&b[t]==="K"))return false;
    const dx=t%4-a%4,dy=Math.floor(t/4)-Math.floor(a/4),x=Math.abs(dx),y=Math.abs(dy);
    const diag=x===y&&x>0,straight=(x===0)!==(y===0);
    switch(b[a]){
      case "N":return x*y===2;
      case "P":return x===1&&dy===1;
      case "K":return Math.max(x,y)===1;
      case "Q":if(!diag&&!straight)return false;break;
      case "R":if(!straight)return false;break;
      case "B":if(!diag)return false;break;
      default:return false;
    }
    const step=Math.sign(dx)+4*Math.sign(dy);
    for(let i=a+step;i!==t;i+=step)if(b[i]!==".")return false;
    return true;
  }
  function moves(b,keepKing=false){
    validate(b);const out=[];
    for(let a=0;a<16;a++)if(b[a]!==".")for(let t=0;t<16;t++)if(legal(b,a,t,keepKing))out.push([a,t]);
    return out;
  }
  function apply(b,a,t,keepKing=false){
    validate(b);if(!legal(b,a,t,keepKing))throw Error("Illegal capture");
    const next=[...b];next[t]=next[a];next[a]=".";return next.join("");
  }
  function solve(b,keepKing=false){
    validate(b);const memo=new Map();
    function visit(s){
      if(count(s)===1)return [];
      if(memo.has(s))return memo.get(s);
      for(const m of moves(s,keepKing)){const tail=visit(apply(s,...m,keepKing));if(tail!==null){const result=[m,...tail];memo.set(s,result);return result;}}
      memo.set(s,null);return null;
    }
    return visit(b);
  }
  function state(b,keepKing=false){validate(b);return count(b)===1?"won":moves(b,keepKing).length?"playing":"stuck";}
  function replay(b,sequence,keepKing=false){
    validate(b);
    for(const step of sequence.split(/\s*;\s*/)){
      const match=/^([KQRBNP]) ([a-d][1-4])x([a-d][1-4])$/.exec(step);
      if(!match)throw Error("Bad solution syntax");
      const a=index(match[2]),t=index(match[3]);if(b[a]!==match[1])throw Error("Wrong moving piece");
      b=apply(b,a,t,keepKing);
    }
    if(count(b)!==1)throw Error("Incomplete solution");return b;
  }
  return Object.freeze({parse,validate,count,sq,index,legal,moves,apply,solve,state,replay});
})();if(typeof module==='object'&&module.exports)module.exports=engine;else root.CaptureEngine=engine;})(globalThis);
