'use strict';
// Final directed lane: execution-trace invariants and explicit fault injection.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const root=__dirname, names=['engine.js','advanced.js','ultra.js'];
const orig=Object.fromEntries(names.map(n=>[n,fs.readFileSync(path.join(root,'evidence/campaign19/baseline-core',n),'utf8')]));
const current=Object.fromEntries(names.map(n=>[n,fs.readFileSync(path.join(root,n),'utf8')]));
const out=path.resolve(process.env.KM_RESOLUTION_OUT??path.join(root,'evidence/campaign21')), jobs=JSON.parse(fs.readFileSync(path.join(root,'evidence/campaign20/unresolved-mutations.json'),'utf8'));
const model=fs.readFileSync(path.join(root,'model.json'),'utf8'),policy=fs.readFileSync(path.join(root,'policy-model.json'),'utf8'),wasm=fs.readFileSync(path.join(root,'native/knight.wasm'));
function inject(s,n){
 if(n==='engine.js'){
  s=s.replace('return {validateSearchOptions,','return {__test:{KN,priority},validateSearchOptions,').replace('return {searchSnapshot,','return {__test:{KN,priority},searchSnapshot,');
  const mark='.map(x=>x[0]);for(let m of order){check();';if(!s.includes(mark))throw Error('root-order anchor missing');
  s=s.replace(mark,'.map(x=>x[0]);if(globalThis.__checkOrder){for(let j=1;j<order.length;j++)if(priority(s,order[j-1],best)<priority(s,order[j],best))throw Error("contract: root order violates descending priority");}for(let m of order){check();');
 }else if(n==='advanced.js'){
  s=s.replace('const pack=s=>({blocks:', 'const pack=s=>(globalThis.__packCalls++,{blocks:');
  const mark=' function neg(q,d,a,b,ply){';if(!s.includes(mark))throw Error('neg trace anchor');
  s=s.replace(mark,` function neg(q,d,a,b,ply){if(!globalThis.__trace)return negBody(q,d,a,b,ply);let t={k:exact(q),d,a,b,ply,children:[]},parent=globalThis.__frames.at(-1);if(parent)parent.children.push(t);globalThis.__frames.push(t);try{t.value=negBody(q,d,a,b,ply);return t.value;}finally{globalThis.__frames.pop();globalThis.__traces.push(t);}}
 function negBody(q,d,a,b,ply){`);
  const pvmark='let q=step(s,best);for(let i=1;i<d;i++)';if(!s.includes(pvmark))throw Error('stale PV anchor');
  s=s.replace(pvmark,'let q=step(s,best);if(globalThis.__stalePV&&d===3){let e=tt.get(exact(q));if(!e)throw Error("fault injection: missing cached position");tt.set(exact(q),{...e,depth:e.depth+1});}for(let i=1;i<d;i++)');
  const ins=' for(let d=1;d<=depthMax;d++)';if(!s.includes(ins))throw Error('inspection anchor');s=s.replace(ins,' if(globalThis.__inspect)return {check,STOP,neg,tt,killers,hist,stats:()=>({nodes,hits,cutoffs,researches})};\n'+ins);
 }else{
  s=s.replace('n=x.km_legal();','n=x.km_legal();if(globalThis.__nativeError)n=-1;');
  s=s.replace('c.s=E.apply(n.s,c.move);','c.s=globalThis.__cacheApply(c.s,n.s,c.move,E);');
  s=s.replace(' expand(root,base);',' if(globalThis.__inspect)return {safeMove};\n expand(root,base);');
 }
 return s;
}
function suite(g,E,F,U){
 const assert=(b,m)=>{if(!b)throw Error('contract: '+m)},eq=(a,b,m)=>assert(JSON.stringify(a)===JSON.stringify(b),m+' actual='+JSON.stringify(a)+' expected='+JSON.stringify(b)),reject=(f,msg)=>{let e;try{f()}catch(x){e=x}assert(e&&String(e.message).includes(msg),'expected '+msg+' got '+(e?.message??'none'))};const start=E.initial(),opts={depth:3,nodes:100000,ms:60000};
 const lose=E.state([[6,13,14,38,51],[3,11,15,21,23]],[38,11],0,'queen'), mate=E.state([[0,8,16,49,51],[1,2,3,4,55]],[0,55],0);
 const inspect=(engine,s=start,o={})=>{globalThis.__inspect=true;try{return engine.search(s,{...opts,...o})}finally{globalThis.__inspect=false}};
 if(g==='classic-order'){
  // Deliberately pin the enumeration policy, separately from legal-set correctness.
  const offsets=[[1,2],[2,1],[-1,2],[-2,1],[1,-2],[2,-1],[-1,-2],[-2,-1]];for(let i=0;i<56;i++){let x=i%7,y=Math.floor(i/7);let expected=offsets.map(([dx,dy])=>[x+dx,y+dy]).filter(([a,b])=>a>=0&&a<7&&b>=0&&b<8).map(([a,b])=>7*b+a);eq(E.__test.KN[i],expected,'stable knight enumeration policy');}
  globalThis.__checkOrder=true;for(const s of [start,mate,lose])E.search(s,opts);
 }else if(g==='forge-pack'){
  let p=F.pack(start);globalThis.__packCalls=0;F.fastFeatures(p);eq(globalThis.__packCalls,0,'avoid repacking an already packed position');
 }else if(g==='forge-deadline'){
  globalThis.__time=100;let c=inspect(F,start,{ms:1});c.check();globalThis.__time=101;try{c.check();assert(false,'expired deadline')}catch(e){assert(e===c.STOP,'deadline sentinel');}
 }else if(g==='forge-trace'){
  // Validate actual execution traces: depth, ply, first/full windows, null windows and fail-soft re-search.
  for(const pvs of [true,false]){globalThis.__trace=true;globalThis.__frames=[];globalThis.__traces=[];for(const s of [start,lose])F.search(s,{...opts,pvs});globalThis.__trace=false;let hasResearch=0,hasNull=0,hasCut=0;
   for(const t of globalThis.__traces){let alpha=t.a,beta=t.b,first=true;for(let i=0;i<t.children.length;){let c=t.children[i++];eq(c.d,t.d-1,'recursive depth decrement');eq(c.ply,t.ply+1,'recursive ply increment');let full=first||!pvs;eq([c.a,c.b],full?[-beta,-alpha]:[-alpha-1,-alpha],'PVS window contract');let z=-c.value;if(!full){hasNull++;if(z>alpha&&z<beta){let e=t.children[i++];assert(e,'missing PVS re-search');eq(e.k,c.k,'same child re-search');eq([e.a,e.b,e.d,e.ply],[-beta,-alpha,t.d-1,t.ply+1],'full re-search window and ply');z=-e.value;hasResearch++;}}first=false;alpha=Math.max(alpha,z);if(alpha>=beta){hasCut++;eq(i,t.children.length,'stop at cutoff');break;}}}
   if(pvs){assert(hasNull>0,'nonvacuous null-window trace');assert(hasResearch>0,'nonvacuous re-search trace');}assert(hasCut>0,'nonvacuous cutoff trace');
  }
  let c=inspect(F),q=F.pack(start),a=-200000,b=-199999,ply=3;c.neg(q,2,a,b,ply);let id=c.killers[ply],k=start.turn+id;eq(c.hist.get(k),4,'first history bonus');c.tt.clear();c.neg(q,2,a,b,ply);eq(c.killers[ply],id,'same cutoff witness');eq(c.hist.get(k),8,'cumulative history bonus');
 }else if(g==='forge-stale'){
  let normal=F.search(start,opts);eq(normal.pv.length,3,'normal depth-three PV');globalThis.__stalePV=true;let fault=F.search(start,opts);eq(fault.score,normal.score,'stale PV fault does not alter search value');eq(fault.pv.length,1,'stale-depth cache entry is not used in PV');
 }else if(g==='ultra-native-guard'){
  globalThis.__nativeError=true;reject(()=>U.nativeLegal(start),'Invalid position');
 }else if(g==='ultra-mcts'){
  const m={version:1,width:1,w:Array.from({length:225},()=>[0]),b:[1],v:[.5],vb:0,p:[Array(114).fill(0)],pb:Array(114).fill(0)};
  const o={ms:60000,simulations:100,policyModel:m};globalThis.__inspect=true;let c=U.mcts(lose,{...o,history:[E.key(lose)]});globalThis.__inspect=false;for(const a of E.legal(lose))eq(c.safeMove(lose,a),false,'history without a repeated child does not make an unsafe move safe');
  let win=E.legal(mate).find(m=>m.kind==='pass'&&E.goal(0,m.to));eq(c.safeMove(mate,win),true,'winning transition is safe');
  let q=E.apply(lose,E.legal(lose)[0]),oppWin=E.legal(q).find(m=>m.kind==='pass'&&E.goal(q.turn,m.to)),t=E.apply(q,oppWin),k=E.key(lose);let a=U.mcts(lose,{...o,history:[k]}),b=U.mcts(lose,{...o,history:[E.key(t),E.key(t),k]});eq(b.visits,a.visits,'terminal adjudication precedes repetition');eq(b.score,a.score,'terminal score precedence');
  globalThis.__time=100;performance.now=()=>globalThis.__time++;let z=U.mcts(start,{...o,ms:1});eq(z.nodes,0,'deadline before first simulation');assert(Number.isFinite(z.score)&&z.score===0,'finite zero-simulation score');
 }
}
function group(i){if([3,4,83].includes(i))return 'classic-order';if(i===103)return 'forge-pack';if(i===111)return 'forge-deadline';if([167,170,172,173,178].includes(i))return 'forge-trace';if([186,187].includes(i))return 'forge-stale';if(i===198)return 'ultra-native-guard';if([222,225,245,247,250].includes(i))return 'ultra-mcts';return null;}
function run(sources,file,mut,g,timeout=10000){let ctx=vm.createContext({__model:JSON.parse(model),__policy:JSON.parse(policy),__wasm:wasm,__time:100,__packCalls:0,__frames:[],__traces:[],__cacheApply:(old,s,m,E)=>{if(old!==null)throw Error('contract: cached MCTS child must not be reconstructed');return E.apply(s,m)},Buffer,__dirname:root});let phase='setup';try{
 const codes=['let module={exports:{}},ref=null,forge=null,ultra=null;const performance={now:()=>globalThis.__time};Date.now=()=>globalThis.__time;function require(n){if(n==="./engine")return ref;if(n==="./advanced")return forge;if(n==="./model.json")return __model;if(n==="./policy-model.json")return __policy;if(n==="node:fs")return {readFileSync:()=>__wasm};if(n==="node:path")return {join:(...a)=>a.join("/")};throw Error("Unknown module "+n);}'];for(const n of names){codes.push(inject(n===file?mut:sources[n],n));codes.push(n==='engine.js'?'ref=module.exports;module={exports:{}};':n==='advanced.js'?'forge=module.exports;module={exports:{}};':'ultra=module.exports;');}
 phase='load';new vm.Script(codes.join('\n'),{filename:'probe-modules.js'}).runInContext(ctx,{timeout});phase='test';new vm.Script('('+suite.toString()+')('+JSON.stringify(g)+',ref,forge,ultra)',{filename:'final-contract.js'}).runInContext(ctx,{timeout});return {result:'survived'};
 }catch(e){return {result:e.code==='ERR_SCRIPT_EXECUTION_TIMEOUT'?'timeout':phase==='setup'?'harness-error':phase==='load'&&e.name==='SyntaxError'?'invalid-mutant':'killed',phase,error:String(e.message||e)};}}
const r=fs.readFileSync(path.join(out,'directed-results.jsonl'),'utf8').trim().split('\n').map(JSON.parse),p=fs.readFileSync(path.join(out,'precision-results.jsonl'),'utf8').trim().split('\n').map(JSON.parse),killed=new Set([...r,...p].filter(x=>x.result==='killed').map(x=>x.index)),selected=r.filter(x=>!killed.has(x.index)&&group(x.index));
const cal={};for(const g of new Set(selected.map(x=>group(x.index)))){cal[g]={historical:run(orig,null,null,g,20000),current:run(current,null,null,g,20000)};console.log(g,cal[g]);}fs.writeFileSync(path.join(out,'final-calibration.json'),JSON.stringify(cal,null,2));if(process.argv.includes('--calibrate'))process.exit(0);
const results=[];for(const x of selected){let i=x.index,m=jobs[i].mutation,s=orig[m.file],g=group(i);if(crypto.createHash('sha256').update(s).digest('hex')!==m.source_sha256||s.slice(m.start,m.end)!==m.original)throw Error('source drift');let result=cal[g].historical.result!=='survived'||cal[g].current.result!=='survived'?{result:'uncalibrated'}:run(orig,m.file,s.slice(0,m.start)+m.text+s.slice(m.end),g);results.push({index:i,group:g,...m,...result});}fs.writeFileSync(path.join(out,'final-results.jsonl'),results.map(x=>JSON.stringify(x)).join('\n')+'\n');console.log(results.map(x=>[x.index,x.result,x.error]));
