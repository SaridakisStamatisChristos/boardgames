'use strict';
// Source-bound model checker. No mutation score exemptions.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const bindings={
  "app.js": "ef0afe83dfaf982226a47b035270ed71690b5f50",
  "studio-ui.js": "09227c0263647944fe7e6dde1b714c74bcc3790f",
  "tournament-ui.js": "8963f61b9e09c9402859fe0f71cde0b6c2732e8c",
  "visual.js": "dee903245580259e3a68b5a575d3b652ad850edc",
  "engine.js": "9e87efac0181f3e1cb77a519bcc7cf05ce7eb26d",
  "studio.js": "0488d0fb5efefe734241ef0e43f0aa401f3fc255",
  "puzzles.js": "21666fc1a5593e8986b506892ec12eeb297b47d4",
  "tactical.js": "4d9d8d38630697d97311bd3bbf287774c2140ef1",
  "academy.js": "ae476caec1386fbdc110ac28a4840e5724d477d5",
  "bitboard.js": "089adbe2c0877c4d0aae38b86a6d0dce41591d40",
  "advanced.js": "a1ad3bac3b6cd78b918466ffdc019430c4b6b96b",
  "index.html": "681b24a0210e6556af5f44c43b75f3c0abb02478",
  "style.css": "b7bc32cabd717cf097435c79064c32664b4e142b",
  "Quixo-Ultra.html": "a3c31a903736f9bae156c02bd1fefbe2ef58e0b6",
  "ui_ast_candidates.js": "901987d287c4c124275e55c3ad948bdb47f55b0c"
};
function verifySources(){for(const [name,sha] of Object.entries(bindings)){const b=fs.readFileSync(path.join(__dirname,name));const actual=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');assert.equal(actual,sha,'Source drift: '+name+'; re-review model before rebinding');}}
function verifyModels(){
 const ensure=(p,m)=>{if(!p)throw Error(m)};
 const key=s=>JSON.stringify(s);
 function explore(initial,events,step,invariant,observe){
  const q=initial.map(s=>[s,s]), seen=new Set(),counts={states:0,transitions:0};
  for(let i=0;i<q.length;i++){
   const [a,b]=q[i],k=key([a,b]);if(seen.has(k))continue;seen.add(k);counts.states++;
   invariant(a);invariant(b);ensure(key(observe(a))===key(observe(b)),"observable mismatch "+k);
   for(const e of events){const x=step(a,e,false),y=step(b,e,true);counts.transitions++;const next=key([x,y]);if(!seen.has(next))q.push([x,y]);}
  }return counts;
 }
 // app-70: synchronous startup; only the modeled reads occur after cancelSearch.
 function startup(mut){let animating=mut,reads=[];const trace=['academy','register','cancel','render','schedule'];for(const op of trace){if(op==='cancel')animating=false;if(op==='render'||op==='schedule')reads.push(animating)}return reads}
 ensure(key(startup(false))===key(startup(true)),"startup read differs");
 // app-78: a current job has unique ownership. A queued stale callback cannot notify.
 // A synchronous completion is the composition of attack and finish without external interleaving.
 // Branch choices overapproximate actual engine outcomes. History retains the pre-move snapshot.
 const fresh=(h)=>({h,role:'A',phase:'playing',job:'none',history:[]});
 const events=['reset1','reset3','reset5','modeExit','undo','attackContinue','attackWin','attackLose','finishReplyContinue','finishReplyWin','finishReplyLose','finishDisproven','finishUnknown','finishNoReply','finishNoop','stale','nav','preview','difficulty'];
 const finishSet=new Set(events.filter(e=>e.startsWith('finish')));
 let guardVisits=0;
 function puzzle(s,e,mut){
  let x=JSON.parse(key(s)); const push=()=>x.history.push([x.h,x.role,x.phase]);
  if(e.startsWith('reset'))return fresh(Number(e.slice(-1)));
  if(e==='modeExit')return {h:null,role:'A',phase:'outside',job:'none',history:[]};
  if(e==='undo'){if(!x.history.length)return x;x.job='none';let a=x.history.pop();while(a[1]!=='A'&&x.history.length)a=x.history.pop();[x.h,x.role,x.phase]=a;return x;}
  if(x.h===null)return x;
  if(e.startsWith('attack')&&x.role==='A'&&x.phase==='playing'&&x.job==='none'){
    push();x.h--;x.role='D';
    if(e==='attackWin')x.phase='solved';else if(e==='attackLose'||x.h<=0)x.phase='failed';
    x.job=x.phase==='playing'?'defense':'noop';return x;
  }
  if(finishSet.has(e)&&x.job==='noop'){x.job='none';return x;}
  if(finishSet.has(e)&&x.job==='defense'&&e!=='finishNoop'){
    x.job='none';if(e==='finishUnknown'){x.phase='unknown';return x;}if(e==='finishNoReply'){x.phase='failed';return x;}
    push();x.h--;x.role='A';guardVisits++;
    ensure(x.h>=1&&x.h%2===1,"defender guard reached at wrong horizon");
    if(e==='finishReplyWin')x.phase='solved';else if(e==='finishReplyLose'||e==='finishDisproven'||(mut?x.h<0:x.h<=0))x.phase='failed';
    x.job='noop';return x;
  }return x;
 }
 function pinv(s){if(s.h===null){ensure(s.phase==='outside'&&!s.history.length&&s.job==='none','outside invariant');return;}ensure(Number.isInteger(s.h)&&s.h>=0&&s.h<=5,'horizon bound');ensure(s.role==='A'?s.h%2===1:s.h%2===0,'parity');if(s.job==='defense')ensure(s.role==='D'&&s.h>=2&&s.phase==='playing','callback ownership');if(s.role==='D'&&s.phase==='playing')ensure(s.job==='defense','defender ownership');ensure(s.history.length<=5,'history bound');for(let i=0;i<s.history.length;i++){let [h,r,p]=s.history[i];ensure(h===s.h+s.history.length-i&&p==='playing'&&(r==='A'?h%2===1:h%2===0),'history invariant')}}
 const p=explore([fresh(1),fresh(3),fresh(5)],events,puzzle,pinv,s=>s);
 // studio-ui-209: track mode, selected cube and whether a previous move exists.
 // Successful play/back/import/paint/load reset selected. Failed actions leave it intact.
 // Back may leave another history entry; the retained-history case is represented by backMore.
 const studioEvents=['toggle','load','clear','import','paint','turn','back','backMore','play','rankPlay','navigate','worker','cancel','failed',...Array.from({length:25},(_,i)=>'select'+i)];
 function st(s,e){let x={...s};if(e==='toggle'){x.edit=!x.edit;x.selected=null;}else if(['clear','import','load'].includes(e)){x.edit=true;x.selected=null;x.trail=false;}else if(['paint','turn'].includes(e)){x.selected=null;x.trail=false;}else if(['back','backMore'].includes(e)&&x.trail){x.selected=null;x.trail=e==='backMore';}else if(e==='play'||e==='rankPlay'){x.edit=false;x.selected=null;x.trail=true;}else if(e.startsWith('select')&&!x.edit){const i=Number(e.slice(6));x.selected=x.selected===i?null:i;}return x;}
 let predicateChecks=0;
 const t=explore([{edit:true,selected:null,trail:false}],studioEvents,st,s=>{ensure(!s.edit||s.selected===null,'edit selection invariant');for(const w of [false,true])for(const match of [false,true]){if(match&&(w||s.selected===null))continue;ensure((s.edit||w||!match)===((s.edit&&w)||!match),'arrow predicate mismatch');predicateChecks++;}},s=>s);
 // studio-ui-10: compare final view tuple, explicitly keep the differing write traces.
 const nav=['game','studio','tournament'];let navChecks=0,traceWitness=null;
 for(const start of nav)for(const to of nav){
  function route(mut){let hidden=start!=='game',studio=start==='studio',tournament=start==='tournament',writes=[];const write=v=>{writes.push([hidden,v]);hidden=v};if(to==='studio'){tournament=false;write(true);studio=true;}else{if(to==='game')tournament=false;if(studio){studio=false;write(mut);}write(to==='tournament');if(to==='tournament')tournament=true;}return {end:[hidden,studio,tournament],writes}}
  let a=route(false),b=route(true);ensure(key(a.end)===key(b.end),'nav final mismatch');navChecks++;if(!traceWitness&&key(a.writes)!==key(b.writes))traceWitness={start,to,original:a.writes,mutated:b.writes};
 }
 ensure(traceWitness!==null,'negative control: trace distinction not found');
 // Challenge the proof premises: allow impossible zero after reply, or editing with a matched selection.
 ensure((0<=0)!==(0<0),'horizon boundary counterexample lost');
 ensure((true||false||!true)!==((true&&false)||!true),'selection counterexample lost');
 return {startupReads:startup(false),puzzle:{...p,guardVisits},studio:{...t,predicateChecks},navigation:{checks:navChecks,traceWitness},scope:"finite abstract event-transition product, not whole-JavaScript equivalence"};
}
if(require.main===module){verifySources();console.log(JSON.stringify(verifyModels(),null,2));}
module.exports={verifyModels,verifySources};
