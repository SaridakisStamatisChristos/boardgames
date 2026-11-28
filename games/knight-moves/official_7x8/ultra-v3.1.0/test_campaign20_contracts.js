'use strict';
// Complementary public-contract tests. Also executable against the pinned historical sources.
function contracts(E,F,U){
 const check=(v,m)=>{if(!v)throw Error('contract20: '+m)},eq=(a,b,m)=>check(JSON.stringify(a)===JSON.stringify(b),m),reject=(f,m)=>{let ok=false;try{f()}catch{ok=true}check(ok,m)},close=(a,b,m)=>check(Math.abs(a-b)<1e-10,m),copy=x=>JSON.parse(JSON.stringify(x));
 const start=E.initial(),k=E.key(start),opts={depth:2,ms:60000,nodes:100000};
 for(let x=0;x<56;x++){eq(E.sq(x%7,Math.floor(x/7)),x,'square inverse');eq(E.name(x),'ABCDEFG'[x%7]+(1+Math.floor(x/7)),'coordinate name');}
 eq(E.moveText({kind:'block',from:1,to:16}),'B1 → C3','block text');eq(E.moveText({kind:'pass',from:3,to:1,path:[3,2,1]}),'D1 ↝ C1 ↝ B1','pass text');
 const g=E.state([[0,8,16,49,51],[1,2,3,4,55]],[0,55],0);
 for(const a of [-1,1,55])for(const b of [0,8,16])eq(E.canPass(g,0,a,b),false,'foreign source');for(const b of [-1,1,55])eq(E.canPass(g,0,0,b),false,'foreign target');
 eq(E.passTargets(g,0,[0,49]),[],'goal stops route');
 // Deliberately invalid geometry cannot enable arbitrary pass lines.
 eq(E.canPass({...g,geometry:'invalid'},0,0,8),false,'invalid geometry edge');
 const invalid=[null,{},'x',[k,1],[k+':extra'],[k.replace('queen','diagonal')],[k.replace(':0:',':00:')],[k.replace('1,2,3,4,5','01,2,3,4,5')],Array(10002).fill(k)];
 const badHistory=invalid.slice(1);
 for(const h of badHistory){reject(()=>E.historyKeys(h),'historyKeys invalid');reject(()=>E.search(start,{...opts,history:h}),'reference history invalid');if(F)reject(()=>F.search(start,{...opts,history:h}),'Forge history invalid');if(U){reject(()=>U.nativeSearch(start,{...opts,history:h}),'native history invalid');reject(()=>U.mcts(start,{...opts,history:h,simulations:1}),'MCTS history invalid');}}
 for(const tableSize of [0,99,1000001,Infinity,NaN,100.5]){reject(()=>E.search(start,{...opts,tableSize}),'Classic table size');if(F)reject(()=>F.search(start,{...opts,tableSize}),'Forge table size');}
 const pass=E.legal(start).find(m=>m.kind==='pass');const fn=Object.assign(()=>{},pass);reject(()=>E.normalize(start,fn),'function is not a move object');
 const arrayPath={...pass,path:'3,2'};reject(()=>E.normalize(start,arrayPath),'pass path string');
 for(const geometry of ['queen','straight'])for(const first of [0,1]){
  const s=E.initial(geometry,first);for(const move of E.legal(s)){let q=E.apply(s,move);eq(q.turn,1-first,'turn toggles');eq(q.geometry,geometry,'geometry stays');}
 }
 if(F){
  const m={version:1,hidden:[Array(13).fill(.1),Array(13).fill(-.2)],output:[.3,-.4],bias:.15};
  const f=[2,-3,1,4,-5,2,1,-1,1,2,-1,3],sc=[7,7,7,35,32,10,3,4,1,5,5,4];
  const raw=sign=>Math.tanh(m.bias+m.hidden.reduce((acc,h,j)=>acc+m.output[j]*Math.tanh(h[12]+h.slice(0,12).reduce((a,v,i)=>a+sign*v*f[i]/sc[i],0)),0));
  close(F.neural(m,f),(raw(1)-raw(-1))/2,'independent neural arithmetic');
  for(const bad of [null,{}, {...m,version:2},{...m,hidden:null},{...m,hidden:[]},{...m,hidden:Array(129).fill(m.hidden[0]),output:Array(129).fill(0)},{...m,output:null},{...m,output:[0]}, {...m,hidden:[null,m.hidden[1]]},{...m,hidden:[[0],m.hidden[1]]},{...m,hidden:[Array(13).fill(Infinity),m.hidden[1]]},{...m,hidden:[Array(13).fill(101),m.hidden[1]]},{...m,hidden:[Array(13).fill(0),Array(13)]},{...m,output:[NaN,0]},{...m,output:[101,0]},{...m,output:Array(2)},{...m,bias:NaN},{...m,bias:101}])reject(()=>F.validateModel(bad),'bad model');
  F.validateModel({...m,bias:100});F.validateModel({...m,bias:-100});F.validateModel({...m,output:[100,-100],hidden:[Array(13).fill(100),Array(13).fill(-100)]});
  for(const q of [start,g,E.initial('straight',1)]){let feats=F.fastFeatures(q),w=Array.from({length:12},(_,i)=>i-4),nn=F.neural(m,feats);for(const blend of [0,.25,1])eq(F.score(q,w,m,blend),Math.max(-90000,Math.min(90000,Math.round((1-blend)*feats.reduce((a,x,i)=>a+x*w[i],0)+blend*800*nn))),'score blend');}
  // The result is checked against a distinct unpruned depth-two oracle using the frozen model.
  const w=[2,3,4,5,6,7,8,9,10,11,12,13];
  function value(q,d,ply){let o=E.outcome(q);if(o)return o.winner===q.turn?100000-ply:-100000+ply;let ms=E.legal(q);if(ms.some(x=>x.kind==='pass'&&E.goal(q.turn,x.to)))return 100000-ply-1;if(!d){const x=F.fastFeatures(q);return Math.round(x.reduce((a,v,i)=>a+v*w[i],0)*.7+240*F.neural(m,x));}return Math.max(...ms.map(x=>-value(E.apply(q,x),d-1,ply+1)));}
  for(const q of [start,E.initial('straight',1)]){let v=value(q,2,0),expected=F.search(q,{...opts,weights:w,model:m,blend:.3,pvs:false}),actual=F.search(q,{...opts,weights:w,model:m,blend:.3});eq(expected.score,v,'custom evaluator minimax');eq(actual.score,v,'PVS custom evaluator minimax');eq(-value(E.apply(q,actual.move),1,1),v,'custom evaluator best move');}
  const normal=F.search(start,{...opts,model:m,blend:1}),hybrid=F.search(start,{...opts,hybrid:true,blend:1});eq(hybrid.score,F.search(start,{...opts,model:F.defaultModel,blend:1}).score,'hybrid model dispatch');check(Number.isInteger(normal.score),'neural integer');
 }
 if(U){
  const model={version:1,width:1,w:Array.from({length:225},(_,i)=>[(i%7-3)*.01]),b:[.25],v:[.7],vb:-.2,p:[Array.from({length:114},(_,i)=>(i%9-4)*.03)],pb:Array.from({length:114},(_,i)=>(i%5-2)*.02)};
  for(const q of [start,E.initial('straight',1)]){let coords=x=>q.turn?55-x:x,idx=[...q.blocks[q.turn].map(coords),...q.blocks[1-q.turn].map(x=>56+coords(x)),112+coords(q.balls[q.turn]),168+coords(q.balls[1-q.turn]),...(q.geometry==='queen'?[224]:[])];eq(U.active(q),idx,'active features');let h=Math.max(0,Math.min(1,.25+idx.reduce((a,i)=>a+model.w[i][0],0))),ms=E.legal(q).slice(0,5),r=U.predict(q,ms,model),logit=i=>model.pb[i]+h*model.p[0][i],raw=ms.map(a=>Math.exp(logit(coords(a.from))+logit(56+coords(a.to))+logit(112+Number(a.kind==='pass')))),sum=raw.reduce((a,b)=>a+b,0);close(r.value,Math.tanh(-.2+.7*h),'policy value');for(let i=0;i<raw.length;i++)close(r.priors[i],raw[i]/sum,'policy prior');}
  for(const bad of [null,{}, {...model,version:2},{...model,width:0},{...model,width:129},{...model,w:null},{...model,w:[]},{...model,w:Array(225).fill([Infinity])},{...model,b:[100]},{...model,v:[-100]},{...model,vb:100},{...model,p:null},{...model,p:[]},{...model,p:[Array(114)]},{...model,pb:Array(114).fill(100)}])reject(()=>U.validatePolicyModel(bad),'bad policy model');
  for(const mode of [false,true,0,1,2,3,4])check(Number.isInteger(U.nativeEval(start,mode)),'native eval mode');eq(U.nativeEval(start,true),U.nativeEval(start,1),'boolean native mode');for(const mode of [-1,5,1.5,'1',null])reject(()=>U.nativeEval(start,mode),'bad native mode');
  for(const graphWeights of [[],[0,0,0,0,101],[0,0,0,0,1.5],Array(5)])reject(()=>U.nativeSearch(start,{...opts,graphWeights}),'graph weights');
  // All legal moves are unsafe in some positions. The shield must not remove all moves.
  const q=E.state([[17,19,20,36,40],[1,7,11,13,52]],[19,13],0,'queen');let z=U.mcts(q,{simulations:12,ms:60000,policyModel:model});check(z.move&&E.normalize(q,z.move),'all-unsafe root still legal');eq(z.nodes,12,'MCTS budget');
  for(const bad of [{ms:0},{ms:Infinity},{simulations:0},{simulations:50001},{simulations:1.5},{nodes:0},{nodes:1.5},{nodes:Infinity}])reject(()=>U.mcts(start,bad),'MCTS bad budget');
 }
}
if(typeof module==='object'&&module.exports){module.exports=contracts;if(require.main===module){let E=require('./engine'),F=require('./advanced'),U=require('./ultra');for(const [a,b] of [[null,null],[F,null],[F,U]])contracts(E,a,b);console.log('campaign20 contracts passed');}}
