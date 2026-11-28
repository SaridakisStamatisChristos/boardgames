"use strict";
// Deterministic UI state-machine fuzzing with an independent history/selection model.
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),E=require("./engine.js"),P=require("./progress.js");
function verify(source,rounds=12000){
 class El{
  constructor(){this.value="";this.textContent="";this.dataset={};this.children=[];this.handlers={};this.attrs={};this.disabled=false;}
  querySelector(){return new El()} contains(){return false} replaceChildren(){this.children=[]}
  append(...x){this.children.push(...x)} setAttribute(k,v){this.attrs[k]=v} addEventListener(k,v){this.handlers[k]=v}
 }
 const els=new Map(),$=id=>{if(!els.has(id))els.set(id,new El());return els.get(id)};
 const cards=[{id:"CA-0001",n:4,fen:".Q../..N./..../.KP."},{id:"CA-0002",n:4,fen:".B../..Q./...R/.N.."},{id:"CA-0003",n:4,fen:"R.../P.../..../Q..N"}];
 $("catalog").textContent=JSON.stringify(cards);$("census").textContent="";
 const values=new Map(),workers=[],timers=[];let event,fail=false;
 class W{constructor(){workers.push(this)}postMessage(m){this.msg=m}terminate(){this.dead=true}}
 new Function("globalThis","document","localStorage","Worker","URL","Blob","setTimeout","clearTimeout",source)(
  {CaptureEngine:E,CaptureProgress:P,addEventListener:(k,fn)=>event=fn},
  {getElementById:$,createElement:()=>new El(),createTextNode:x=>x,activeElement:null},
  {getItem:k=>values.get(k)||null,setItem:(k,v)=>{if(fail)throw Error("quota");values.set(k,v)},removeItem:k=>values.delete(k)},
  W,{createObjectURL:()=>"fake",revokeObjectURL(){}},class{},fn=>{timers.push(fn);return timers.length},()=>{});
 let seed=0x9ea69a3c;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n)};
 const symbols={king:"K",queen:"Q",rook:"R",bishop:"B",knight:"N",pawn:"P",empty:"."};
 const observed=()=>{const out=Array(16);for(const b of $("board").children)out[Number(b.dataset.square)]=symbols[b.attrs["aria-label"].split(", ")[1]];return out.join("");};
 const button=id=>{assert.equal($(id).disabled,false,id+" disabled");$(id).onclick();};
 const click=i=>{const b=$("board").children.find(x=>Number(x.dataset.square)===i);if(!b.disabled)b.handlers.click();};
 let at=0,keep=true,history=[E.parse(cards[0].fen)],pos=0,selected=null,assisted=false;
 const clears={king:new Set(),classic:new Set()};
 const mode=()=>keep?"king":"classic";
 const board=()=>history[pos];
 function reset(i){at=i;history=[E.parse(cards[i].fen)];pos=0;selected=null;assisted=false;}
 function move(a,t){history=history.slice(0,pos+1);history.push(E.apply(board(),a,t,keep));pos++;selected=null;if(E.count(board())===1&&!assisted)clears[mode()].add(cards[at].id);}
 function modelClick(i){if(E.state(board(),keep)!=="playing")return;if(selected!==null&&E.legal(board(),selected,i,keep)){move(selected,i);return;}selected=board()[i]==="."||selected===i?null:i;}
 let stats={click:0,capture:0,undo:0,redo:0,restart:0,navigate:0,rule:0,hint:0,step:0,cancel:0,analysis:0,editor:0,storage:0};
 for(let j=0;j<rounds;j++){
  const op=rand(16),b=board(),playing=E.state(b,keep)==="playing";
  try{
   if(op<=2){const i=rand(16);click(i);modelClick(i);stats.click++;}
   else if(op===3&&playing){const ms=E.moves(b,keep);if(ms.length){const [a,t]=ms[rand(ms.length)];if(selected!==null){click(selected);modelClick(selected);}click(a);modelClick(a);click(t);modelClick(t);stats.capture++;}}
   else if(op===4&&pos>0){button("undo");pos--;selected=null;stats.undo++;}
   else if(op===5&&pos+1<history.length){button("redo");pos++;selected=null;stats.redo++;}
   else if(op===6){button("restart");reset(at);stats.restart++;}
   else if(op===7||op===8){const d=op===7?1:-1;button(d===1?"next":"prev");reset((at+d+cards.length)%cards.length);stats.navigate++;}
   else if(op===9){keep=!keep;$("keep").checked=keep;$("keep").onchange();reset(at);stats.rule++;}
   else if((op===10||op===11)&&playing){button(op===10?"hint":"step");assisted=true;const line=E.solve(b,keep);workers.at(-1).onmessage({data:{ok:true,result:line}});if(line){if(op===10)selected=line[0][0];else move(...line[0]);}stats[op===10?"hint":"step"]++;}
   else if(op===12&&playing){button("hint");assisted=true;const w=workers.at(-1);button("cancelWork");w.onmessage({data:{ok:true,result:E.solve(b,keep)}});stats.cancel++;}
   else if(op===13){button("analyze");if(E.state(b,keep)!=="won")assisted=true;workers.at(-1).onmessage({data:{ok:true,result:E.analyze(b,keep)}});stats.analysis++;}
   else if(op===14){button("edit");$("piece").value="Q";click(rand(16));button("cancelEdit");selected=null;stats.editor++;}
   else if(op===15){const p=P.create(),id=cards[rand(cards.length)].id;p.add(id);clears[mode()].add(id);event({key:"capture-atlas-v2-"+mode(),newValue:p.encode()});stats.storage++;}
   assert.equal(observed(),board(),"board");assert.equal($("card").textContent,cards[at].id,"card");
   assert.equal($("left").textContent,E.count(board()),"piece count");assert.equal($("history").children.length,pos,"history length");
   assert.equal($("undo").disabled,pos===0,"undo");assert.equal($("redo").disabled,pos===history.length-1,"redo");
   assert.equal($("clears").textContent,clears[mode()].size+" / "+cards.length,"progress");
   for(const node of $("board").children){const i=Number(node.dataset.square);assert.equal(node.attrs["aria-pressed"],String(i===selected),"selection");}
  }catch(e){throw Error("seed 0x9ea69a3c action "+j+" op "+op+": "+e.message);}
 }
 return {rounds,stats};
}
module.exports=verify;
if(require.main===module)console.log(JSON.stringify(verify(fs.readFileSync(path.join(__dirname,"ui.js"),"utf8"))));
