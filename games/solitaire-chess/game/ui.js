"use strict";
(function(){
const E=globalThis.CaptureEngine,$=id=>document.getElementById(id);
const cards=JSON.parse($("catalog").textContent);
const glyph={K:"♚",Q:"♛",R:"♜",B:"♝",N:"♞",P:"♟︎",".":""},names={K:"king",Q:"queen",R:"rook",B:"bishop",N:"knight",P:"pawn",".":"empty"};
let at=0,frames=[],cursor=0,selected=null,hintMove=null,assisted=false,notice="",keep=true;
const validIds=new Set(cards.map(c=>c.id));
const store="capture-atlas-v1-clears",cleared={classic:new Set(),king:new Set()};
try{const saved=JSON.parse(localStorage.getItem(store)||"{}");for(const k of Object.keys(cleared))if(Array.isArray(saved[k]))for(const id of saved[k])if(typeof id==="string"&&validIds.has(id))cleared[k].add(id);}catch{ $("storage").textContent="Progress storage unavailable; playing still works."; }
const mode=()=>keep?"king":"classic";
function persist(){try{localStorage.setItem(store,JSON.stringify({classic:[...cleared.classic],king:[...cleared.king]}));}catch{$("storage").textContent="Progress is only retained in this session.";}}
function board(){return frames[cursor].board;}
function pool(){const tier=Number($("tier").value);return cards.map((c,i)=>i).filter(i=>!tier||cards[i].n===tier);}
function load(i){if(!Number.isInteger(i)||i<0||i>=cards.length)return;at=i;frames=[{board:E.parse(cards[i].fen),move:""}];cursor=0;selected=null;hintMove=null;assisted=false;notice="";render();}
function play(a,t){const b=board();if(!E.legal(b,a,t,keep))return;frames=frames.slice(0,cursor+1);frames.push({board:E.apply(b,a,t,keep),move:b[a]+" "+E.sq(a)+" × "+E.sq(t)});cursor++;selected=null;hintMove=null;notice="";if(E.state(board(),keep)==="won"&&!assisted){cleared[mode()].add(cards[at].id);persist();}render();}
function click(i){if(E.state(board(),keep)!=="playing")return;const b=board();notice="";hintMove=null;if(selected!==null&&E.legal(b,selected,i,keep)){play(selected,i);return;}selected=b[i]==="."||selected===i?null:i;render(); }
function navigate(d){const p=pool(),pos=p.indexOf(at);if(pos===-1)load(d>0?p[0]:p[p.length-1]);else load(p[(pos+d+p.length)%p.length]);}
function advise(step){if(E.state(board(),keep)!=="playing")return;assisted=true;const path=E.solve(board(),keep);if(!path){notice="No winning continuation from this position. Undo or restart.";hintMove=null;render();return;}if(step){play(...path[0]);}else{hintMove=path[0];selected=path[0][0];notice="Hint: "+E.sq(path[0][0])+" → "+E.sq(path[0][1]);render();}}
function render(){
 const b=board(),c=cards[at],state=E.state(b,keep),targets=selected===null?[]:E.moves(b,keep).filter(m=>m[0]===selected).map(m=>m[1]);$("card").textContent=c.id;$("tierLabel").textContent=c.n+" pieces";$("jump").value=at+1;$("left").textContent=E.count(b);$("clears").textContent=cleared[mode()].size+" / "+cards.length;
 const el=$("board"),focused=el.contains(document.activeElement)?document.activeElement.dataset.square:null;el.replaceChildren();for(let rank=3;rank>=0;rank--)for(let file=0;file<4;file++){const i=rank*4+file,btn=document.createElement("button");btn.type="button";btn.dataset.square=String(i);btn.className="square "+((rank+file)%2?"light":"dark")+(i===selected?" selected":"")+(targets.includes(i)?" target":"")+(hintMove?.includes(i)?" hint":"");btn.setAttribute("aria-label",E.sq(i)+", "+names[b[i]]+(targets.includes(i)?", legal capture":""));btn.setAttribute("aria-pressed",String(i===selected));btn.disabled=state!=="playing";btn.append(document.createTextNode(glyph[b[i]]));const coord=document.createElement("span");coord.className="coord";coord.textContent=E.sq(i);btn.append(coord);btn.addEventListener("click",()=>click(i));el.append(btn);}
 if(focused!=null&&state==="playing")el.querySelector('[data-square="'+focused+'"]')?.focus({preventScroll:true});
 $("status").textContent=notice||(state==="won"?(assisted?"Solved with assistance.":"Solved! Unassisted clear recorded."):state==="stuck"?"No legal captures remain. Undo or restart.":selected!==null?targets.length+" legal capture"+(targets.length===1?"":"s"):"Select a piece to highlight its legal captures.");
 $("undo").disabled=cursor===0;$("redo").disabled=cursor===frames.length-1;$("hint").disabled=$("step").disabled=state!=="playing";$("history").replaceChildren();for(const f of frames.slice(1,cursor+1)){const li=document.createElement("li");li.textContent=f.move;$("history").append(li);}
}
function travel(n){cursor+=n;selected=null;hintMove=null;notice="";render();}
$("undo").onclick=()=>{if(cursor>0)travel(-1)};$("redo").onclick=()=>{if(cursor<frames.length-1)travel(1)};$("restart").onclick=()=>load(at);$("hint").onclick=()=>advise(false);$("step").onclick=()=>advise(true);
$("prev").onclick=()=>navigate(-1);$("next").onclick=()=>navigate(1);$("random").onclick=()=>{const p=pool().filter(i=>i!==at);if(p.length)load(p[Math.floor(Math.random()*p.length)]);};
$("unsolved").onclick=()=>{const p=pool(),start=p.indexOf(at);for(let n=1;n<=p.length;n++){const i=p[(start+n)%p.length];if(!cleared[mode()].has(cards[i].id)){load(i);return;}}notice="All puzzles in this filter are cleared.";render();};
$("go").onclick=()=>{const n=$("jump").valueAsNumber;if(!Number.isInteger(n)||n<1||n>cards.length){notice="Enter a card number from 1 to "+cards.length;render();return;}$("tier").value="0";load(n-1);};$("jump").addEventListener("keydown",e=>{if(e.key==="Enter")$("go").click();});
$("tier").onchange=()=>{const p=pool();if(!p.includes(at))load(p[0]);else render();};$("keep").onchange=()=>{keep=$("keep").checked;load(at);};
load(0);
})();
