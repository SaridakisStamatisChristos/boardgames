'use strict';
const test=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process');
const E=require('./engine'),F=require('./advanced'),U=require('./ultra'),S=require('./solve'),P=require('./proof_number'),L=require('./lab'),R=require('./research'),G=require('./league');
const start=E.initial(),mid=m=>`${m.kind}:${m.from}:${m.to}`,set=ms=>ms.map(mid).sort();
const corpus=require('./independent-campaign17/corpus.json');
const opts={depth:2,ms:60000};
const run=(file,args=[],cwd=__dirname)=>cp.spawnSync(process.execPath,[path.join(__dirname,file),...args],{cwd,encoding:'utf8',timeout:45000,maxBuffer:16e6});
function good(q){A.equal(q.error,undefined);A.equal(q.status,0,q.stderr);return JSON.parse(q.stdout);}
function tmp(fn){let d=fs.mkdtempSync(path.join(os.tmpdir(),'km18-contract-'));try{return fn(d,(n,x)=>{let p=path.join(d,n);fs.writeFileSync(p,JSON.stringify(x));return p;});}finally{fs.rmSync(d,{recursive:true,force:true});}}
test('contract: canonical board validation, route identity, blockers and exact reference history',()=>{
 A.deepEqual(E.state(start.blocks.map(x=>x.slice().reverse()),start.balls),start);
 for(const a of [[[],start.balls],[start.blocks,[]],[start.blocks,{}],[start.blocks,start.balls,2],[start.blocks,start.balls,0,'other']])A.throws(()=>E.state(...a));
 let s=E.state([[0,14,16,30,40],[7,10,20,45,55]],[0,55],0,'straight');
 A.throws(()=>E.normalize(s,{kind:'pass',from:0,to:14,path:[0,14]}),/Blocked or invalid pass/);
 for(const m of [{kind:'pass',from:3,to:2,path:'bad'},{kind:'pass',from:2,to:1,path:[3,1]},{kind:'pass',from:3,to:1,path:[3,2]},{kind:'pass',from:3,to:3,path:[3,2,3]},{kind:'pass',from:3,to:3,path:[3]}])A.throws(()=>E.normalize(start,m),/Illegal pass route/);
 for(const tableSize of [0,99,250001,1.5,NaN])A.throws(()=>E.search(start,{tableSize,depth:1}),/Invalid table size/);
 const key=E.key(start);let r=E.search(start,{depth:2,history:[key,key,key]});A.equal(r.move,null);A.equal(r.score,0);
 const now=performance.now,old=Date.now;try{Object.defineProperty(performance,'now',{configurable:true,value:()=>100});Date.now=()=>{throw Error('Wall clock used despite monotonic clock')};r=E.search(start,{depth:1,ms:1000});A.equal(r.elapsed,0);A.equal(r.depth,1);}finally{Object.defineProperty(performance,'now',{configurable:true,value:now});Date.now=old;}
});
test('contract: independent corpus rules, canonical indices and exact searches',()=>{
 for(let i=0;i<corpus.length;i+=73){let x=corpus[i],s=x.s;A.deepEqual(set(E.legal(s)),set(x.js));A.deepEqual(set(F.fastLegal(s)),set(x.forge));A.deepEqual(set(U.nativeLegal(s)),set(x.native));A.equal(E.evaluate(s),x.eval);A.equal(F.score(s),x.eval);A.equal(U.nativeEval(s),x.nativeEval);A.deepEqual(E.state(s.blocks.map(b=>b.slice().reverse()),s.balls,s.turn,s.geometry),s);A.deepEqual(P.indexPosition(P.positionIndex(s)),s);const flip=y=>y-y%7+6-y%7,q=E.state(s.blocks.map(b=>b.map(flip)),s.balls.map(flip),s.turn,s.geometry);A.equal(P.symmetryIndex(s),P.symmetryIndex(q));}
 for(const x of corpus.filter(x=>x.searches).slice(0,12)){for(const [f,k] of [[E.search,'classic'],[F.search,'forge'],[U.nativeSearch,'native']]){let r=f(x.s,{depth:x.requestedDepth,ms:60000});A.equal(r.score+0,x.searches[k].score+0);A(r.depth===x.requestedDepth||Math.abs(r.score)>99000);A(E.normalize(x.s,r.move));}}
});
test('contract: Forge neural forward calculation and monotonic elapsed telemetry',()=>{
 let m=require('./model.json'),f=Array.from({length:12},(_,i)=>(i-5)/2),raw=sign=>Math.tanh(m.bias+m.hidden.reduce((z,w,j)=>z+m.output[j]*Math.tanh(w[12]+f.reduce((a,x,i)=>a+w[i]*x/F.SCALES[i]*sign,0)),0));A(Math.abs(F.neural(m,f)-(raw(1)-raw(-1))/2)<1e-12);
 for(const x of [null,{...m,version:0},{...m,hidden:null},{...m,output:[]},{...m,bias:Infinity}])A.throws(()=>F.validateModel(x),/Invalid neural model/);
 const now=performance.now;try{Object.defineProperty(performance,'now',{configurable:true,value:()=>100});const r=F.search(start,{depth:1,ms:1000});A.equal(r.elapsed,0);A.equal(r.depth,1);}finally{Object.defineProperty(performance,'now',{configurable:true,value:now});}
});
test('contract: native adapter, model features, policy prediction and deterministic MCTS behavior',()=>{
 const m=require('./policy-model.json');for(const x of [null,{...m,p:[]},{...m,pb:[]},{...m,p:null},{...m,vb:Infinity}])A.throws(()=>U.validatePolicyModel(x),/Invalid policy model/);
 for(const weights of [[],[1,2,3,4,101],[1,2,3,4,1.5],null]){if(weights!==null)A.throws(()=>U.nativeEval(start,0,weights),/Invalid graph weights/);}
 A.throws(()=>U.nativeSearch(start,{history:['bad']}));A(U.nativeSearch(start,{depth:1,history:[E.key(start)]}).move);A.throws(()=>U.search(start,{engine:'bad'}),/Unknown engine/);
 const s=E.initial('straight',1),coord=x=>55-x,expected=[...s.blocks[1].map(coord),...s.blocks[0].map(x=>56+coord(x)),112+coord(s.balls[1]),168+coord(s.balls[0])];A.deepEqual(U.active(s),expected);
 const ms=E.legal(s),h=m.b.map((b,j)=>Math.max(0,Math.min(1,b+expected.reduce((a,x)=>a+m.w[x][j],0)))),v=Math.tanh(m.vb+h.reduce((a,x,j)=>a+x*m.v[j],0)),logits=m.pb.map((b,k)=>b+h.reduce((a,x,j)=>a+x*m.p[j][k],0)),raw=ms.map(a=>logits[coord(a.from)]+logits[56+coord(a.to)]+logits[112+ +(a.kind==='pass')]),mx=Math.max(...raw),prob=raw.map(x=>Math.exp(x-mx)),sum=prob.reduce((a,b)=>a+b,0),q=U.predict(s,ms,m);A(Math.abs(q.value-v)<1e-12);A(q.priors.every((x,i)=>Math.abs(x-prob[i]/sum)<1e-12));
 const win=E.state([[0,8,16,49,51],[1,2,3,4,55]],[0,55],0),w=U.search(win,{engine:'mcts',simulations:1,ms:60000});A.equal(w.score,E.MATE-1);A.equal(E.outcome(E.apply(win,w.move)).winner,0);
 for(const x of require('./evidence/campaign18/mcts-contract.json')){let r=U.search(x.state,{engine:'mcts',simulations:48,ms:60000});A.deepEqual({move:r.move,score:r.score,depth:r.depth,nodes:r.nodes,pv:r.pv,visits:r.visits},x.expected);}
 A.equal(U.search(start,{engine:'native',depth:1,ms:60000}).backend,'WebAssembly');
});
test('contract: proof solvers, shortest/longest certified policy and symmetry',()=>{
 const certs=require('./independent-campaign17/tactical-certificates.json');for(const item of certs){const c=item.cert||item.certificate||item;A(S.verify(c));}
 const s=E.state([[0,8,16,49,51],[1,2,3,4,55]],[0,55],0),c=P.proofNumber(s,{depth:2,nodes:10000});A.equal(c.result,'win');A(S.verify(c));A.equal(P.proofNumber(start,{depth:4,nodes:1}).result,'unknown');const terminal=E.apply(s,E.legal(s).find(m=>m.kind==='pass'&&E.goal(0,m.to))),tb=S.retrograde(terminal,{limit:1,exportTable:true});A.equal(S.probe(terminal,tb).value,'loss');A.throws(()=>S.probe(terminal,{...tb,entries:{[E.key(terminal)]:'win'}}));
 const q=P.positionIndex(start);A.deepEqual(P.indexPosition(q),start);A.equal(P.symmetryIndex(start),P.symmetryIndex(E.state(start.blocks.map(b=>b.map(x=>x-x%7+6-x%7)),start.balls.map(x=>x-x%7+6-x%7),0,'queen')));
});
test('contract: laboratory and tournament budgets, deterministic prefixes and truthful result counts',()=>{
 for(const blend of [-.01,1.01,Infinity])A.throws(()=>L.play({plies:1,agents:[{blend},{}]}),/Invalid blend/);
 for(const f of [Array(11).fill(0),[...Array(11).fill(0),NaN]])A.throws(()=>L.fit([{f,y:1}],{epochs:1,width:1}),/Invalid training inputs/);
 A(F.validateModel(L.fit([{f:Array(12).fill(0),y:1}],{epochs:1,width:1})));
 let g=L.play({seed:321,plies:1,depth:1,randomOpening:4});A.equal(g.reason,'ply cap');A.equal(g.moves.length,1);A.equal(g.positions.length,2);
 for(const a of [[0,1,1],[-1,1,1],[1000001,1,1],[1,1,0]])A.throws(()=>R.generate(...a),/Invalid game count/);
 A.throws(()=>R.play({agents:['native'],plies:1}),/Invalid experiment/);A.throws(()=>R.play({depth:33,plies:1}),/Invalid experiment/);
 let d=R.duel('native','native',{pairs:1,depth:1,plies:5,ms:60000,retainGames:true});A.equal(d.results.length,2);A.equal(d.wins+d.losses+d.draws+d.capped,2);A(d.results.every(x=>x.plies===x.game.moves.length));
 let plan=R.planOpenings(1,3700),fake={...plan[0]},summary={pairs:1,wins:2,losses:0,draws:0,capped:0,results:[{...fake,side:0,winner:0,reason:'goal'},{...fake,side:1,winner:1,reason:'goal'}]};A.equal(G.promotionSummary(summary).reason,undefined);let bad=structuredClone(summary);bad.results[1].seed++;A.match(G.promotionSummary(bad).reason,/Invalid paired/);
});
test('contract: atomic output flush and lossless file identity metadata',()=>tmp((d)=>{
 const I=require('./io_guard'),p=path.join(d,'file'),source=path.join(d,'source');fs.writeFileSync(source,'source');let oldWrite=fs.writeFileSync,oldStat=fs.statSync,flush=false,bigint=false;
 try{fs.writeFileSync=(f,data,o)=>{if(path.basename(f)==='output')flush=o.flush===true;return oldWrite(f,data,o);};fs.statSync=(f,o)=>{if(f===source)bigint=o?.bigint===true;return oldStat(f,o);};I.assertDistinctOutput(p,source);I.atomicWrite(p,'output');A(flush);A(bigint);A.equal(fs.readFileSync(p,'utf8'),'output');}finally{fs.writeFileSync=oldWrite;fs.statSync=oldStat;}
}));
test('contract: CLI numeric errors, defaults, raw-state parallel, timed output and retrograde artifacts',()=>tmp((d,put)=>{
 let raw=put('raw.json',start),match=put('match.json',{version:1,geometry:'queen',first:0,moves:[],settings:{drawRule:true}}),one=put('one.json',[require('./evidence/ultra-games.json').find(x=>x.reason==='goal')]);
 for(const [f,args] of [['cli.js',['search','0']],['ultra_cli.js',['search','native','0']],['ultra_cli.js',['search','bad','1','1000']],['cli.js',['train',one]]]){let q=run(f,args,d);A.notEqual(q.status,0);}
 for(const f of ['cli.js','ultra_cli.js']){let a=good(run(f,['parallel','1','10000','1',raw],d));A.equal(a.complete,true);A.notEqual(a.parallel,false);let b=good(run(f,['parallel','1','10000','1',match],d));A.equal(b.parallel,false);A.equal(b.complete,true);}
 let table=path.join(d,'table.json'),r=good(run('cli.js',['retrograde','1',raw,table],d));A.equal(r.states,1);A(!Object.hasOwn(r,'entries'));A(Object.hasOwn(JSON.parse(fs.readFileSync(table)),'entries'));
 let out=path.join(d,'duel.json'),q=good(run('ultra_cli.js',['timed-duel','native','native','1','1','321',out],d));A.equal(q.timed,true);A.deepEqual(JSON.parse(fs.readFileSync(out)),q);
}));
