'use strict';
const fs=require('node:fs'),R=require('./reduction40'),{atomicWrite,assertDistinctOutput}=require('./io_guard');
try{
 const [cmd,input,output,depth='4',budget='10000']=process.argv.slice(2);
 const q=JSON.parse(fs.readFileSync(input,'utf8'));
 if(cmd==='verify')console.log(JSON.stringify({result:q.result,verified:R.verify(q)}));
 else if(cmd==='prove'){
  const c=R.prove(q,{depth:Number(depth),nodes:Number(budget)});
  R.verify(c);
  atomicWrite(assertDistinctOutput(output,input),JSON.stringify(c));
  console.log(JSON.stringify({result:c.result,visited:c.visited,hits:c.hits,discarded:c.discarded,proofNodes:c.entries.length}));
 }else throw Error('Usage: reduction_cli40.js prove INPUT OUTPUT [DEPTH] [BUDGET] | verify FILE');
}catch(e){console.error(e.message);process.exitCode=1;}
