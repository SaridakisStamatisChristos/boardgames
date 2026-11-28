"use strict";
(function(){
const E=globalThis.CaptureEngine,$=id=>document.getElementById(id);
const cards=JSON.parse($("catalog").textContent);
const census=$("census").textContent, censusCount=census.length/16;
if(!Number.isInteger(censusCount)||![0,380390].includes(censusCount))throw Error("Invalid census data");
let library="atlas",custom=null,draft=null;
const size=()=>library==="atlas"?cards.length:library==="census"?censusCount:0;
const censusId=i=>"4-"+String(i+1).padStart(6,"0");
const record=i=>library==="atlas"?cards[i]:library==="census"?{id:censusId(i),n:4,fen:E.fen(census.slice(i*16,i*16+16))}:custom;
const clearAnalysis=()=>$("analysis").textContent="";
$("library").querySelector('[value="census"]').disabled=!censusCount;
const glyph={K:"♚",Q:"♛",R:"♜",B:"♝",N:"♞",P:"♟︎",".":""},names={K:"king",Q:"queen",R:"rook",B:"bishop",N:"knight",P:"pawn",".":"empty"};
let at=0,frames=[],cursor=0,selected=null,hintMove=null,assisted=false,notice="",keep=true;
const P=globalThis.CaptureProgress;
const store="capture-atlas-v1-clears",key=k=>"capture-atlas-v2-"+k,cleared={classic:P.create(),king:P.create()};
const mode=()=>keep?"king":"classic";
const dirty=new Set(),pendingSaves=new Set();
let legacy=null,legacyRaw=null;
try{legacyRaw=localStorage.getItem(store);legacy=JSON.parse(legacyRaw||"null");}
catch{$("storage").textContent="Legacy progress could not be read; playing still works.";}
let migrationOK=true;const migrationWrites=[];
for(const k of Object.keys(cleared)){
 let readOK=true;
 try{cleared[k].merge(localStorage.getItem(key(k)));}
 catch{readOK=false;migrationOK=false;$("storage").textContent="Progress storage unavailable or damaged; playing still works.";}
 if(Array.isArray(legacy?.[k])){
  for(const id of legacy[k])if(cleared[k].add(id))dirty.add(k);
  if(dirty.has(k)&&readOK)migrationWrites.push(k);
 }
}
function finishMigration(){
 if(!migrationOK||dirty.size||!legacy||typeof legacy!=="object"||(!Array.isArray(legacy.king)&&!Array.isArray(legacy.classic)))return;
 try{
  // Do not remove a changed legacy record from an older tab.
  if(localStorage.getItem(store)===legacyRaw)localStorage.removeItem(store);
  legacy=null;
 }catch{$("storage").textContent="Legacy backup retained.";}
}
const saveFailure=()=>{$("storage").textContent="Progress could not be saved; retained in this session.";};
function renderClears(){ $("clears").textContent=library==="custom"?"—":cleared[mode()].count(library)+" / "+size(); }
function persist(k=mode()){
 dirty.add(k);
 if(pendingSaves.has(k))return;
 pendingSaves.add(k);
 if(!$("storage").textContent.includes("retained in this session"))$("storage").textContent="Saving progress…";
 const save=()=>{
  pendingSaves.delete(k);
  try{
   const previous=localStorage.getItem(key(k));
   if(cleared[k].merge(previous))renderClears();
   const encoded=cleared[k].encode();if(previous!==encoded)localStorage.setItem(key(k),encoded);
   dirty.delete(k);if(!dirty.size)$("storage").textContent="Progress saved.";
   finishMigration();
  }catch{saveFailure();}
 };
 // Web Locks serialize read/merge/write among tabs in supporting origins.
 // File origins and older browsers may not support the API; retain best-effort saving.
 try{
  if(globalThis.navigator?.locks?.request){
   globalThis.navigator.locks.request("capture-atlas-progress-"+k,save).catch(save);
  }else save();
 }catch{save();}
}
globalThis.addEventListener("storage",e=>{
 for(const k of Object.keys(cleared))if(e.key===key(k)&&typeof e.newValue==="string"){
  const changed=cleared[k].merge(e.newValue);
  if(changed)renderClears();
  // Reconcile stale/subset writes too, not only events containing new bits.
  if(cleared[k].encode()!==e.newValue)persist(k);
 }
});
// Export the session union (including unsaved clears). Import is monotonic,
// validates both modes before changing either, and uses the ordinary save path.
$("exportProgress").onclick=()=>{
 let url,link;
 try{
  for(const k of Object.keys(cleared)){
   try{if(cleared[k].merge(localStorage.getItem(key(k))))renderClears();}catch{}
  }
  const payload=P.exportBackup(cleared.classic.encode(),cleared.king.encode());
  url=URL.createObjectURL(new Blob([payload],{type:"application/json"}));
  link=document.createElement("a");link.href=url;link.download="capture-atlas-progress.json";document.body.append(link);link.click();
  $("backupStatus").textContent="Progress backup prepared.";
 }catch{$("backupStatus").textContent="Could not export progress.";}
 finally{if(link)link.remove();if(url)setTimeout(()=>URL.revokeObjectURL(url),1000);}
};
$("importProgress").onchange=async()=>{
 const input=$("importProgress"),file=input.files?.[0];input.value="";
 if(!file)return;
 try{
  if(file.size>P.maxBackupBytes)throw Error("Oversized backup");
  const backup=P.readBackup(await file.text());
  let added=0;
  for(const k of Object.keys(cleared)){
   const before=cleared[k].count("atlas")+cleared[k].count("census");
   const changed=cleared[k].merge(backup[k]);
   added+=cleared[k].count("atlas")+cleared[k].count("census")-before;
   if(changed||dirty.has(k))persist(k);
  }
  renderClears();
  $("backupStatus").textContent="Imported "+added+" new clears; existing progress preserved.";
 }catch{$("backupStatus").textContent="Invalid or incompatible progress backup; nothing imported.";}
};
let task=null;
function cancelTask(){
 if(!task)return;
 const t=task;task=null;clearTimeout(t.timer);
 try{t.worker.terminate();}catch{/* cleanup must not prevent UI recovery */}
 try{URL.revokeObjectURL(t.url);}catch{/* URL cleanup is best effort */}
}
function work(kind,callback,extra={}){
 cancelTask();let url,worker;
 try{
  url=URL.createObjectURL(new Blob([$("engine-source").textContent,"\n",$("worker-source").textContent],{type:"text/javascript"}));
  worker=new Worker(url);
 }catch(e){if(url)try{URL.revokeObjectURL(url);}catch{}notice="Background calculation unavailable in this browser.";render();return;}
 const current={worker,url,timer:null};task=current;
 const finish=(answer)=>{
  if(task!==current)return;
  cancelTask();notice="";
  try{if(answer.ok)callback(answer.result);else{notice=answer.error||"Calculation failed";render();}}
  catch{notice="Invalid calculation result.";render();}
 };
 worker.onmessage=e=>finish(e.data&&typeof e.data.ok==="boolean"&&(e.data.ok||typeof e.data.error==="string")?e.data:{ok:false,error:"Malformed calculation result."});worker.onmessageerror=()=>finish({ok:false,error:"Calculation result could not be decoded."});worker.onerror=()=>finish({ok:false,error:"Background calculation failed."});
 current.timer=setTimeout(()=>finish({ok:false,error:"Calculation time limit reached; result unknown."}),15000);
 notice="Calculating…";render();try{worker.postMessage({kind,board:board(),keep,...extra});}catch{finish({ok:false,error:"Unable to send calculation request."});}
}
function board(){return frames[cursor].board;}
function verifyWitness(start,line,rule){
 E.validate(start);
 if(!Array.isArray(line)||line.length!==E.count(start)-1)throw Error("Invalid witness length");
 let b=start;
 for(const m of line){
  if(!Array.isArray(m)||m.length!==2)throw Error("Invalid witness move");
  b=E.apply(b,m[0],m[1],rule);
 }
 if(E.count(b)!==1||(rule&&start.includes("K")&&!b.includes("K")))throw Error("Invalid witness terminal");
}
function verifyAnalysis(a){
 if(!a||typeof a.complete!=="boolean"||!Number.isInteger(a.visited)||a.visited<1||a.visited>50000||a.legalFirst!==E.moves(board(),keep).length)throw Error("Invalid analysis result");
 if(!a.complete){if(a.visited!==50000)throw Error("Invalid incomplete analysis result");return;}
 if(typeof a.solutions!=="string"||!/^\d{1,40}$/.test(a.solutions)||typeof a.terminalPaths!=="string"||!/^\d{1,40}$/.test(a.terminalPaths)||BigInt(a.solutions)>BigInt(a.terminalPaths)||BigInt(a.terminalPaths)<1n||!Number.isInteger(a.winningFirst)||a.winningFirst<0||a.winningFirst>a.legalFirst||!Number.isFinite(a.randomWinProbability)||a.randomWinProbability<0||a.randomWinProbability>1+1e-12||!["Unsolvable","Forgiving","Moderate","Demanding","Severe"].includes(a.difficulty))throw Error("Invalid analysis result");
 const wins=BigInt(a.solutions),leaves=BigInt(a.terminalPaths),p=a.randomWinProbability;
 const expected=wins===0n?"Unsolvable":p>=0.5?"Forgiving":p>=0.1?"Moderate":p>=0.01?"Demanding":"Severe";
 if((wins===0n)!==(p===0)||a.difficulty!==expected||(a.legalFirst>0&&(wins===0n)!==(a.winningFirst===0))||BigInt(a.winningFirst)>wins||(wins===leaves&&Math.abs(p-1)>1e-12))throw Error("Inconsistent analysis result");
 if(a.legalFirst===0&&(a.visited!==1||leaves!==1n||wins!==(E.count(board())===1?1n:0n)))throw Error("Invalid terminal analysis result");
}
function pool(){const tier=Number($("tier").value);return library==="atlas"?cards.map((c,i)=>i).filter(i=>!tier||cards[i].n===tier):Array.from({length:size()},(_,i)=>i);}
function switchLibrary(next){
 if(next==="census"&&!censusCount)return;
 library=next;$("library").value=next;$("tier").value="0";draft=null;
 if(next==="custom"&&!custom)custom={id:"Custom",n:cards[0].n,fen:cards[0].fen};
 load(0);
}
function startCustom(b){E.validate(b);custom={id:"Custom",n:E.count(b),fen:E.fen(b)};switchLibrary("custom");}
function edit(b){cancelTask();draft=b;$("fen").value=b.match(/.{4}/g).reverse().join("/");selected=null;hintMove=null;notice="Place pieces on squares or import a layout.";clearAnalysis();render();}
function finish(b){try{E.validate(b);if(E.count(b)<2)throw Error("Place at least two pieces");startCustom(b);}catch(e){notice=e.message;render();}}

function load(i){if(!Number.isInteger(i)||i<0||(library!=="custom"&&i>=size())||!record(i))return;cancelTask();at=i;$("jump").value=at+1;draft=null;clearAnalysis();frames=[{board:E.parse(record(i).fen),move:""}];cursor=0;selected=null;hintMove=null;assisted=false;notice="";render();}
function play(a,t){cancelTask();const b=board();if(!E.legal(b,a,t,keep))return;frames=frames.slice(0,cursor+1);frames.push({board:E.apply(b,a,t,keep),move:b[a]+" "+E.sq(a)+" × "+E.sq(t)});cursor++;selected=null;hintMove=null;notice="";clearAnalysis();if(E.state(board(),keep)==="won"&&!assisted&&library!=="custom"){if(cleared[mode()].add(record(at).id)||dirty.has(mode()))persist();}render();}
function click(i){cancelTask();if(draft!==null){const b=[...draft];b[i]=$("piece").value;draft=b.join("");$("fen").value=draft.match(/.{4}/g).reverse().join("/");notice="Editing layout";render();return;}if(E.state(board(),keep)!=="playing")return;const b=board();notice="";hintMove=null;if(selected!==null&&E.legal(b,selected,i,keep)){play(selected,i);return;}selected=b[i]==="."||selected===i?null:i;render(); }
function navigate(d){if(library==="custom")return;if(library==="census"){load((at+d+censusCount)%censusCount);return;}const p=pool(),pos=p.indexOf(at);if(pos===-1)load(d>0?p[0]:p[p.length-1]);else load(p[(pos+d+p.length)%p.length]);}
function advise(step){
 if(task||E.state(board(),keep)!=="playing")return;
 assisted=true;clearAnalysis();
 work("solve",path=>{
  if(path===null){notice="No winning continuation from this position. Undo or restart.";hintMove=null;render();return;}
  verifyWitness(board(),path,keep);
  if(step)play(...path[0]);else{hintMove=path[0];selected=path[0][0];notice="Hint: "+E.sq(path[0][0])+" → "+E.sq(path[0][1]);render();}
 });
}
function render(){
 const editing=draft!==null,b=editing?draft:board(),c=record(at),state=editing?"editing":E.state(b,keep),targets=editing||selected===null?[]:E.moves(b,keep).filter(m=>m[0]===selected).map(m=>m[1]);
 $("card").textContent=editing?"Board editor":c.id;$("tierLabel").textContent=(editing?E.count(b):c.n)+" pieces";$("jump").max=size();$("left").textContent=E.count(b);
 renderClears();
 $("editor").hidden=!editing;
 for(const id of ["prev","next","random","unsolved","go","jump"])$(id).disabled=editing||library==="custom";
 $("tier").disabled=editing||library!=="atlas";$("library").disabled=editing;$("keep").disabled=editing;$("restart").disabled=editing;$("edit").disabled=editing;$("blank").disabled=editing;$("analyze").disabled=editing||!!task;$("generate").disabled=editing||!!task;$("generateN").disabled=editing||!!task;$("cancelWork").hidden=!task;
 const el=$("board"),focused=el.contains(document.activeElement)?document.activeElement.dataset.square:null;el.replaceChildren();for(let rank=3;rank>=0;rank--)for(let file=0;file<4;file++){const i=rank*4+file,btn=document.createElement("button");btn.type="button";btn.dataset.square=String(i);btn.className="square "+((rank+file)%2?"light":"dark")+(i===selected?" selected":"")+(targets.includes(i)?" target":"")+(hintMove?.includes(i)?" hint":"");btn.setAttribute("aria-label",E.sq(i)+", "+names[b[i]]+(targets.includes(i)?", legal capture":""));btn.setAttribute("aria-pressed",String(i===selected));btn.disabled=!editing&&state!=="playing";btn.append(document.createTextNode(glyph[b[i]]));const coord=document.createElement("span");coord.className="coord";coord.textContent=E.sq(i);btn.append(coord);btn.addEventListener("click",()=>click(i));el.append(btn);}
 if(focused!=null&&(editing||state==="playing"))el.querySelector('[data-square="'+focused+'"]')?.focus({preventScroll:true});
 $("status").textContent=notice||(state==="won"?(assisted?"Solved with assistance.":library==="custom"?"Solved!":"Solved! Unassisted clear recorded."):state==="stuck"?"No legal captures remain. Undo or restart.":selected!==null?targets.length+" legal capture"+(targets.length===1?"":"s"):"Select a piece to highlight its legal captures.");
 $("undo").disabled=editing||cursor===0;$("redo").disabled=editing||cursor===frames.length-1;$("hint").disabled=$("step").disabled=state!=="playing"||!!task;$("history").replaceChildren();for(const f of frames.slice(1,cursor+1)){const li=document.createElement("li");li.textContent=f.move;$("history").append(li);}
}
function travel(n){cancelTask();clearAnalysis();cursor+=n;selected=null;hintMove=null;notice="";render();}
$("undo").onclick=()=>{if(cursor>0)travel(-1)};$("redo").onclick=()=>{if(cursor<frames.length-1)travel(1)};$("restart").onclick=()=>load(at);$("hint").onclick=()=>advise(false);$("step").onclick=()=>advise(true);
$("prev").onclick=()=>navigate(-1);$("next").onclick=()=>navigate(1);$("random").onclick=()=>{if(library==="census"){if(censusCount>1)load((at+1+Math.floor(Math.random()*(censusCount-1)))%censusCount);return;}const p=pool().filter(i=>i!==at);if(p.length)load(p[Math.floor(Math.random()*p.length)]);};
$("unsolved").onclick=()=>{if(library==="census"){if(cleared[mode()].count("census")===censusCount){notice="All census puzzles are cleared.";render();return;}for(let n=1;n<=censusCount;n++){const i=(at+n)%censusCount;if(!cleared[mode()].has(censusId(i))){load(i);return;}}notice="All census puzzles are cleared.";render();return;}const p=pool(),start=p.indexOf(at);for(let n=1;n<=p.length;n++){const i=p[(start+n)%p.length];if(!cleared[mode()].has(record(i).id)){load(i);return;}}notice="All puzzles in this filter are cleared.";render();};
$("go").onclick=()=>{const n=$("jump").valueAsNumber;if(!Number.isInteger(n)||n<1||n>size()){notice="Enter a card number from 1 to "+size();render();return;}$("tier").value="0";load(n-1);};$("jump").addEventListener("keydown",e=>{if(e.key==="Enter")$("go").click();});
$("tier").onchange=()=>{const p=pool();if(!p.includes(at))load(p[0]);else render();};$("keep").onchange=()=>{keep=$("keep").checked;load(at);};
$("library").onchange=()=>switchLibrary($("library").value);
$("edit").onclick=()=>edit(board());$("blank").onclick=()=>edit(".".repeat(16));
$("finishEdit").onclick=()=>finish(draft);$("cancelEdit").onclick=()=>{draft=null;notice="";render();};
$("import").onclick=()=>{try{finish(E.parse($("fen").value.trim()));}catch(e){notice=e.message;render();}};
$("generate").onclick=()=>{if(task)return;const n=Number($("generateN").value);clearAnalysis();work("generate",g=>{if(g!==null){E.validate(g.board);if(E.count(g.board)!==n)throw Error("Invalid generated count");verifyWitness(g.board,g.line,keep);startCustom(g.board);}else{notice="No layout found within generation limit; try again.";render();}},{n});};
$("analyze").onclick=()=>{if(task)return;if(E.state(board(),keep)!=="won")assisted=true;clearAnalysis();work("analyze",a=>{verifyAnalysis(a);$("analysis").textContent=a.complete?
 "Winning sequences: "+a.solutions+" · Winning first moves: "+a.winningFirst+"/"+a.legalFirst+" · Random-play win chance: "+(a.randomWinProbability*100).toPrecision(3)+"% · Structural difficulty: "+a.difficulty+" · States: "+a.visited:
 "Analysis budget reached ("+a.visited+" states). Exact count unavailable.";render();});};
$("cancelWork").onclick=()=>{cancelTask();notice="Calculation cancelled.";render();};
$("library").value="atlas";$("tier").value="0";$("keep").checked=true;
load(0);
// Reuse the serialized read/merge/write path for startup migration as well.
for(const k of migrationWrites)persist(k);
finishMigration();
})();
