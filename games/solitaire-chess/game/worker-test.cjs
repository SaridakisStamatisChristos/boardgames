"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),E=require("./engine.js");
function verify(source,E){
 const messages=[],self={postMessage:r=>messages.push(r)};
 new Function("self","globalThis",source)(self,{CaptureEngine:E});
 function send(data){const before=messages.length;self.onmessage({data});assert.equal(messages.length,before+1);return messages.at(-1);}
 const board="RK..............";
 for(const data of [null,undefined,[],42,"solve",{}, {kind:"solve",board,keep:"false"},{kind:"solve",board,keep:0},{kind:"solve",board},{kind:"unknown",keep:false},{kind:"solve",board:"R",keep:true},{kind:"generate",n:11,keep:false}]){
  const r=send(data);assert.equal(r.ok,false);assert.equal(typeof r.error,"string");
 }
 for(const keep of [false,true]){
  const r=send({kind:"solve",board,keep});assert.equal(r.ok,true);let b=board;for(const m of r.result)b=E.apply(b,...m,keep);assert.equal(E.count(b),1);if(keep)assert(b.includes("K"));
  const a=send({kind:"analyze",board,keep});assert.equal(a.ok,true);assert.equal(a.result.solutions,keep?"1":"2");
  const g=send({kind:"generate",n:4,keep});assert.equal(g.ok,true);assert.equal(E.count(g.result.board),4);let v=g.result.board;for(const m of g.result.line)v=E.apply(v,...m,keep);assert.equal(E.count(v),1);
 }
 const terminal=send({kind:"solve",board:"K...............",keep:true});assert.deepEqual(terminal.result,[]);
 const stuck=send({kind:"solve",board:"P..P............",keep:true});assert.equal(stuck.result,null);
 return messages.length;
}
module.exports=verify;
if(require.main===module)console.log("PASS worker protocol",verify(fs.readFileSync(path.join(__dirname,"worker.js"),"utf8"),E));
