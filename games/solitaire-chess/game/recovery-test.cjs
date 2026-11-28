"use strict";
// Deterministic UI boundary fault injection; real browser coverage remains separate.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),E=require("./engine.js"),P=require("./progress.js");
function verify(source){
class El{
 constructor(){this.value="";this.textContent="";this.dataset={};this.children=[];this.handlers={};}
 querySelector(){return new El()} contains(){return false} replaceChildren(){this.children=[]}
 append(...x){this.children.push(...x)} setAttribute(){} addEventListener(k,v){this.handlers[k]=v}
}
function harness(initial=[],initialFailure=false,readFailure=null,afterRead=null,options={}){
 const els=new Map(),$=id=>{if(!els.has(id))els.set(id,new El());return els.get(id)};
 $("catalog").textContent=JSON.stringify([{id:"CA-0001",n:4,fen:".Q../..N./..../.KP."},{id:"CA-0002",n:4,fen:".B../..Q./...R/.N.."}]);
 $("census").textContent=options.census||"";
 const values=new Map(initial),workers=[],timers=[];let event,fail=initialFailure,writes=0;
 class W{constructor(){workers.push(this)}postMessage(m){this.msg=m}terminate(){this.dead=true;if(options.terminateFailure)throw Error('terminate failed');}}
 new Function("globalThis","document","localStorage","Worker","URL","Blob","setTimeout","clearTimeout",source)(
  {CaptureEngine:E,CaptureProgress:options.progress||P,navigator:options.navigator,addEventListener:(k,fn)=>event=fn},
  {getElementById:$,createElement:()=>new El(),createTextNode:x=>x,activeElement:null},
  {getItem:k=>{if(k===readFailure){readFailure=null;throw Error('read failure');}const result=values.get(k)||null;if(afterRead)afterRead(k,values);return result;},setItem:(k,v)=>{writes++;if(fail)throw Error("quota");values.set(k,v)},removeItem:k=>values.delete(k)},
  W,{createObjectURL:()=>"fake",revokeObjectURL(){if(options.revokeFailure)throw Error("revoke failed");}},class{},fn=>{timers.push(fn);return timers.length},()=>{});
 return {$,values,workers,timers,fail:v=>{fail=v},writes:()=>writes,event:e=>event(e),
  reply:result=>workers.at(-1).onmessage({data:{ok:true,result}}),
  click:s=>$("board").children.find(x=>x.dataset.square===String(E.index(s))).handlers.click(),
  win(){for(const s of ["b4","c3","c3","c1","b1","c1"])this.click(s)}};
}
const h=harness(),$=h.$,key="capture-atlas-v2-king";
$("step").onclick();h.reply([[13,10]]);assert.equal($("left").textContent,4);assert.match($("status").textContent,/Invalid calculation result/);
$("generateN").value="4";$("generate").onclick();h.reply({board:"P..P........B..B",line:[]});assert.equal($("card").textContent,"CA-0001");assert.match($("status").textContent,/Invalid calculation result/);
$("analyze").onclick();h.reply({complete:true,visited:1,legalFirst:2,solutions:"999",terminalPaths:"1",winningFirst:2,randomWinProbability:1,difficulty:"Forgiving"});assert.equal($("analysis").textContent,"");assert.match($("status").textContent,/Invalid calculation result/);
$("restart").onclick();h.fail(true);h.win();assert.equal(h.writes(),1);assert(!h.values.has(key));
h.fail(false);$("restart").onclick();h.win();assert(h.values.has(key));assert.match($("storage").textContent,/Progress saved/);
const before=h.writes(),empty=P.create().encode();h.values.set(key,empty);h.event({key,newValue:empty});assert.equal(h.writes(),before+1);const check=P.create();check.merge(h.values.get(key));assert(check.has("CA-0001"));
// Analysis of a completed puzzle must not retroactively change its clear status.
$("analyze").onclick();h.reply(E.analyze("..K.............",true));assert.match($("status").textContent,/Solved!/);assert(!$("status").textContent.includes("assistance"));
// Identical storage events must not create feedback writes.
h.event({key,newValue:h.values.get(key)});assert.equal(h.writes(),before+1);
// An obsolete event may arrive after storage is already reconciled.
h.event({key,newValue:empty});assert.equal(h.writes(),before+1);
// Timeout is deterministic; a late response must not mutate the replacement board.
$("restart").onclick();$("step").onclick();const late=h.workers.at(-1);h.timers.at(-1)();assert(late.dead);assert.match($("status").textContent,/unknown/);
late.onmessage({data:{ok:true,result:[[13,10],[10,2],[1,2]]}});assert.equal($("left").textContent,4);
// Correct complete response still applies one move.
$("step").onclick();h.reply([[13,10],[10,2],[1,2]]);assert.equal($("left").textContent,3);
$("undo").onclick();assert.equal($("left").textContent,4);$("redo").onclick();assert.equal($("left").textContent,3);
// Branching after undo must discard the future; toggling rules must reset the attempt.
$("undo").onclick();h.click("b1");h.click("c1");assert.equal($("left").textContent,3);assert.equal($("redo").disabled,true);
$("keep").checked=false;$("keep").onchange();assert.equal($("left").textContent,4);assert.equal($("undo").disabled,true);assert.equal($("redo").disabled,true);
// A failed migration write in one rule mode must not hide the other mode.
const legacyKey="capture-atlas-v1-clears",legacy=JSON.stringify({classic:["CA-0002"],king:["CA-0001"]});
const migrated=harness([[legacyKey,legacy]],true),m=migrated.$;
assert.equal(m("clears").textContent,"1 / 2");assert(migrated.values.has(legacyKey));
m("keep").checked=false;m("keep").onchange();assert.equal(m("clears").textContent,"1 / 2");
migrated.fail(false);m("keep").checked=true;m("keep").onchange();migrated.win();
const restored=P.create();restored.merge(migrated.values.get("capture-atlas-v2-king"));assert(restored.has("CA-0001"));
// A transient read failure must never overwrite a previously saved bitmap.
const old=P.create();old.add("CA-0001");
const readFailed=harness([[legacyKey,JSON.stringify({classic:["CA-0002"]})],["capture-atlas-v2-classic",old.encode()]],false,"capture-atlas-v2-classic");
const snapshot=P.create();snapshot.merge(readFailed.values.get("capture-atlas-v2-classic"));
assert(snapshot.has("CA-0001"),"migration destroyed existing progress after read failure");
assert(readFailed.values.has(legacyKey),"legacy backup removed before safe migration");
readFailed.$("keep").checked=false;readFailed.$("keep").onchange();readFailed.win();
const recovered=P.create();recovered.merge(readFailed.values.get("capture-atlas-v2-classic"));
assert(recovered.has("CA-0001")&&recovered.has("CA-0002"),"retry must recover union");
// A write by another tab between startup read and migration save must survive.
const concurrent=P.create();concurrent.add("CA-0001");let changed=false;
const interleaved=harness([[legacyKey,JSON.stringify({classic:["CA-0002"]})]],false,null,(k,v)=>{
 if(k==="capture-atlas-v2-classic"&&!changed){changed=true;v.set(k,concurrent.encode());}
});
const union=P.create();union.merge(interleaved.values.get("capture-atlas-v2-classic"));assert(union.has("CA-0001")&&union.has("CA-0002"),"migration must re-read current snapshot");
// Do not delete a legacy record that an older tab updated during migration.
const newer=JSON.stringify({classic:["CA-0002"],king:["CA-0001"]});let legacyChanged=false;
const concurrentLegacy=harness([[legacyKey,JSON.stringify({classic:["CA-0002"]})]],false,null,(k,v)=>{
 if(k==="capture-atlas-v2-classic"&&!legacyChanged){legacyChanged=true;v.set(legacyKey,newer);}
});
assert.equal(concurrentLegacy.values.get(legacyKey),newer);
const invalid=harness(),u=invalid.$;
for(const result of [
 {complete:false,visited:1,legalFirst:2},
 {complete:true,visited:5,legalFirst:2,winningFirst:0,solutions:"1",terminalPaths:"2",randomWinProbability:0.5,difficulty:"Forgiving"},
 {complete:true,visited:5,legalFirst:2,winningFirst:1,solutions:"1",terminalPaths:"2",randomWinProbability:0.5,difficulty:"Severe"},
 {complete:true,visited:5,legalFirst:2,winningFirst:1,solutions:"1",terminalPaths:"1",randomWinProbability:0.5,difficulty:"Forgiving"}
]){
 u("analyze").onclick();invalid.reply(result);assert.equal(u("analysis").textContent,"");assert.match(u("status").textContent,/Invalid calculation result/);
}
u("analyze").onclick();invalid.reply(E.analyze(E.parse(".Q../..N./..../.KP."),true));assert.match(u("analysis").textContent,/Winning sequences:/);
// Cleanup errors must not strand controls in the busy state.
const cleanup=harness([],false,null,null,{terminateFailure:true,revokeFailure:true}),c=cleanup.$;
c("hint").onclick();c("cancelWork").onclick();assert.equal(c("cancelWork").hidden,true);
assert.match(c("status").textContent,/cancelled/);
c("step").onclick();cleanup.reply([[13,10],[10,2],[1,2]]);assert.equal(c("left").textContent,3);
c("restart").onclick();c("hint").onclick();cleanup.workers.at(-1).onmessage({data:{ok:false,error:{unexpected:true}}});assert.match(c("status").textContent,/Malformed/);
// Hold a lock while a burst of stale storage events arrives.
const queue=[],navigator={locks:{request:(name,fn)=>{queue.push(fn);return {catch(){}};}}};
const burst=harness([],false,null,null,{navigator});burst.win();assert.equal(queue.length,1);assert.match(burst.$("storage").textContent,/Saving progress/);
for(let j=0;j<20;j++)burst.event({key,newValue:empty});
assert.equal(queue.length,1,"only one pending lock per mode");
queue.shift()();assert.equal(burst.writes(),1);assert.match(burst.$("storage").textContent,/Progress saved/);
const saved=P.create();saved.merge(burst.values.get(key));assert(saved.has("CA-0001"));
burst.event({key,newValue:empty});assert.equal(queue.length,1);queue.shift()();assert.equal(burst.writes(),1);
// When the entire census is cleared, navigation must not probe 380,390 IDs.
let probes=0;const tracked={create(){const p=P.create();return {...p,has(id){probes++;return p.has(id);}};}};
const full=P.create();full.merge("f".repeat(full.encode().length));
const census=harness([[key,full.encode()]],false,null,null,{progress:tracked,census:"RK..............".repeat(380390)});
census.$("library").value="census";census.$("library").onchange();census.$("unsolved").onclick();
assert.equal(probes,0,"fully cleared census must short-circuit");assert.match(census.$("status").textContent,/All census puzzles/);
return true;
}
module.exports=verify;
if(require.main===module){
 verify(fs.readFileSync(path.join(__dirname,"ui.js"),"utf8"));
 console.log("PASS: complete witness validation, malformed analysis, quota recovery, stale snapshot repair, idempotent storage events, worker timeout, late response isolation, undo/redo, branching, rule reset");
}
