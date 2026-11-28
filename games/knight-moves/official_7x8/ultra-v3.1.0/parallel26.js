/* Exact root-partition search. No shared mutable WASM memory. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory(require('./ultra'));else root.KnightParallel=factory(root.KnightEngine);})(globalThis,function(E){
'use strict';
const same=(a,b)=>a&&b&&a.kind===b.kind&&a.from===b.from&&a.to===b.to;
const nativeCode=m=>(m.kind==='pass'?4096:0)+64*m.from+m.to;
const code=m=>(m.kind==='pass'?0:4096)+64*m.from+m.to;
const now=()=>performance.now();
function validate(s,o){s=E.state(s.blocks,s.balls,s.turn,s.geometry);let depth=o.depth??5,ms=o.ms??1000,workers=o.workers??4,mode=o.nativeMode??0;if(!Number.isInteger(depth)||depth<1||depth>32||!Number.isFinite(ms)||ms<1||ms>600000||!Number.isInteger(workers)||workers<1||workers>8||![0,1,4].includes(mode)||o.nodes!==undefined)throw Error('Invalid parallel search options');if(o.strategy!==undefined&&!['full','scout'].includes(o.strategy))throw Error('Invalid partition strategy');let history=E.historyKeys(o.history);if(history)history=history.slice();let graphWeights=o.graphWeights??[5,-9,-12,8,-5];if(!Array.isArray(graphWeights)||graphWeights.length!==5||[...graphWeights].some(v=>!Number.isInteger(v)||Math.abs(v)>100))throw Error('Invalid graph weights');return {s,depth,ms,workers,mode,history,graphWeights:graphWeights.slice()};}
function workerHandler(q){try{if(!q||!Number.isSafeInteger(q.id))throw Error('Invalid task identity');const {s,options}=q;const budget=Math.min(options.ms,Math.floor(q.deadline-(performance.timeOrigin+now())));if(budget<1)throw Error('Task deadline expired');return {id:q.id,result:E.nativeSearch(s,{...options,ms:budget})};}catch(e){return {id:q?.id,error:String(e.message||e)};}}
// A transport is a worker with send, subscribe, close; one outstanding task per worker.
function endpoint(transport){let pending=null,closed=false,seq=0;function fail(err){if(!pending)return;let p=pending;pending=null;p.reject(err instanceof Error?err:Error(String(err)));}transport.subscribe(msg=>{if(!pending)return;if(msg?.id!==pending.id){fail(Error('Invalid parallel task identity'));return;}if(msg.error){fail(Error(String(msg.error)));return;}let p=pending;pending=null;p.resolve(msg.result);},fail);return {task(s,options,deadline){if(closed||pending)return Promise.reject(Error('Worker unavailable'));return new Promise((resolve,reject)=>{let id=++seq;pending={id,resolve,reject};try{transport.send({id,s,options,deadline});}catch(e){fail(e);}});},close(){if(closed)return;closed=true;fail(Error('Worker closed'));try{transport.close();}catch{}}};}
function checked(s,r,moves,d){if(!r||!Number.isInteger(r.depth)||r.depth<0||r.depth>d||!Number.isSafeInteger(r.nodes)||r.nodes<0||!Number.isSafeInteger(r.score)||Math.abs(r.score)>E.MATE||typeof r.stopped!=='boolean'||!Array.isArray(r.pv)||r.pv.length>32||!r.move||!moves.some(m=>same(m,r.move))||!r.pv.length||!same(r.pv[0],r.move))throw Error('Invalid parallel search reply');let q=s;const pv=r.pv.map(m=>{let n=E.normalize(q,m);q=E.apply(q,n);return n;});return {...r,move:E.normalize(s,r.move),pv};}
async function search(s,opts={},makeTransport){const t=now(),v=validate(s,opts);s=v.s;const root=E.legal(s).sort((a,b)=>code(a)-code(b));const o=E.outcome(s),key=E.key(s),reps=v.history?v.history.filter(k=>k===key).length+(v.history.at(-1)!==key?1:0):0;
 if(o||reps>=3)return {move:null,score:o?(o.winner===s.turn?E.MATE:-E.MATE):0,depth:0,nodes:0,elapsed:now()-t,pv:[],backend:'Parallel WASM',complete:true,workers:0};
 if(typeof makeTransport!=='function')throw Error('Missing worker transport');const signal=opts.signal;if(signal?.aborted)throw Error('Search cancelled');
 const count=Math.min(v.workers,root.length),pool=[];let timer,abort,total=0,last={move:root[0],score:0,depth:0,pv:[root[0]]},reason='deadline',used=0;const deadline=t+v.ms;
 const result=(complete)=>({...last,nodes:total,elapsed:now()-t,backend:used>1?`Parallel WASM (${used} workers)`:'WebAssembly (parallel fallback)',workers:used,complete,stopped:!complete,reason});
 const stop=new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Search deadline')),Math.max(0,deadline-now()));abort=()=>reject(Error('Search cancelled'));signal?.addEventListener('abort',abort,{once:true});});
 // Install a handler immediately, even if worker creation throws before the first race.
 stop.catch(()=>{});
 const make=()=>{let w=endpoint(makeTransport());pool.push(w);return w;};
 const preferred=[];
 const options=(depth,partition,lower)=>({depth,ms:Math.max(1,Math.min(600000,Math.floor(deadline-now()))),nativeMode:v.mode,history:v.history,graphWeights:v.graphWeights,keepCache:true,partition,preferred:preferred[partition[0]],lower});
 const task=async(w,d,p,n,lower)=>{let r=checked(s,await w.task(s,options(d,[p,n],lower),performance.timeOrigin+deadline-Math.min(30,v.ms/10)),root.filter((_,i)=>i%n===p),d);total+=r.nodes;return r;};
 const proven=r=>r.depth>0&&Math.abs(r.score)>99000&&!r.stopped;
 const full=(r,d)=>!r.stopped&&(r.depth===d||proven(r));
 const report=()=>opts.onProgress?.(E.searchSnapshot(result(false)));
 try{
   // Short searches and one-worker requests avoid the partition barrier.
   if(count===1||v.ms<400){used=1;let r=await Promise.race([task(make(),v.depth,0,1),stop]);last=r;reason=full(r,v.depth)?'completed':'deadline';return result(full(r,v.depth));}
   for(let i=0;i<count;i++)make();used=count;
   // Complete depth barriers: never choose from a partially completed round.
   for(let d=1;d<=v.depth;d++){
     if(now()>=deadline)break;
     let rs,best;
     if(opts.strategy==='scout'){
       const principal=root.findIndex(m=>same(m,last.move))%count;
       const first=await Promise.race([task(pool[principal],d,principal,count),stop]);if(!full(first,d))break;
       rs=await Promise.race([Promise.all(pool.map((w,p)=>p===principal?first:task(w,d,p,count,first.score))),stop]);
       if(!rs.every(r=>full(r,d)))break;
       // Fail-low scores are only upper bounds; never choose a tie from a scout.
       best=rs.reduce((a,b)=>b.score>a.score?b:a,first);
       preferred[principal]=nativeCode(first.move);rs.forEach((r,i)=>{if(r.score>first.score)preferred[i]=nativeCode(r.move);});
     }else{
       rs=await Promise.race([Promise.all(pool.map((w,p)=>task(w,d,p,count))),stop]);
       if(!rs.every(r=>full(r,d)))break;rs.forEach((r,i)=>preferred[i]=nativeCode(r.move));
       best=rs.reduce((a,b)=>b.score>a.score||b.score===a.score&&code(b.move)<code(a.move)?b:a);
     }last={...best,depth:d};report();
     if(d===v.depth||Math.abs(best.score)>99000){reason='completed';return result(true);}
   }
 }catch(e){if(signal?.aborted)throw Error('Search cancelled');if(now()<deadline&&!['Search deadline','Task deadline expired'].includes(e.message)){
   reason='worker failure';for(const w of pool)w.close();pool.length=0;
   // A fresh serial worker can recover; if it also fails keep the last certified result.
   try{used=1;let r=await Promise.race([task(make(),v.depth,0,1),stop]);if(r.depth>=last.depth)last=r;if(full(r,v.depth)){reason='serial recovery';return result(true);}}catch(err){if(signal?.aborted)throw Error('Search cancelled');}
 }}finally{clearTimeout(timer);signal?.removeEventListener('abort',abort);for(const w of pool)w.close();}
 if(reason==='worker failure'&&last.depth===0)throw Error('Parallel and serial recovery failed');
 return result(false);
}
function browserTransport(source){let url=URL.createObjectURL(new Blob([source,'\nself.onmessage=e=>self.postMessage(KnightParallel.workerHandler(e.data));'],{type:'text/javascript'})),w;try{w=new Worker(url);}finally{URL.revokeObjectURL(url);}return {send:m=>w.postMessage(m),subscribe:(message,error)=>{w.onmessage=e=>message(e.data);w.onerror=e=>error(Error(e.message||'Worker failed'));w.onmessageerror=()=>error(Error('Worker message decoding failed'));},close:()=>{w.onmessage=w.onerror=w.onmessageerror=null;w.terminate();}};}
function browserWorker(source,threads){let controller=null,closed=false;const facade={onmessage:null,onerror:null,onmessageerror:null,postMessage(q){if(closed||controller)throw Error('Parallel worker unavailable');controller=new AbortController();const current=controller,send=(type,data)=>{if(!closed&&controller===current)facade.onmessage?.({data:{requestId:q.requestId,type,data}});};const opts=q.options;Promise.resolve().then(async()=>{if(opts.book&&!opts.history){const entries=globalThis.KnightBook?.entries?.[E.key(q.state)];if(Array.isArray(entries))for(const e of entries){try{let move=E.normalize(q.state,e.move);return {move,score:0,depth:0,nodes:0,elapsed:0,pv:[move],book:true};}catch{}}}return search(q.state,{depth:opts.depth,ms:opts.ms,history:opts.history,workers:threads,nativeMode:0,signal:current.signal,onProgress:r=>send('progress',r)},()=>browserTransport(source));}).then(r=>{if(!closed&&controller===current){controller=null;facade.onmessage?.({data:{requestId:q.requestId,type:'done',data:r}});}},e=>{if(!closed&&controller===current){controller=null;facade.onmessage?.({data:{requestId:q.requestId,type:'error',data:String(e.message||e)}});}});},terminate(){closed=true;controller?.abort();controller=null;}};return facade;}
return {search,workerHandler,browserWorker};});
