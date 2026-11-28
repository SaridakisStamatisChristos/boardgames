'use strict';
const test=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process'),E=require('./ultra'),R=require('./research'),G=require('./league'),P=require('./proof_number'),L=require('./lab'),{assertDistinctOutput}=require('./io_guard');
const model=require('./policy-model.json');
test('gate excludes later positions in completed training games, including symmetry',()=>{
 const g=require('./evidence/combined-games.json').filter(x=>x.reason!=='ply cap').find(g=>g.seed===387&&g.moves.length===39),seed=110,k=R.openingKey(seed,'queen',0);A(g);A.equal(P.symmetryIndex(g.positions[5]).toString(),k);A.notEqual(P.symmetryIndex(g.positions[4]).toString(),k);A.equal(g.reason,'goal');
 const prior=G.compare(model,model,1,1,seed,[]);A.equal(prior.openingPlan[0].opening,k);
 const q=G.compare(model,model,1,1,seed,[g]);const seen=new Set(g.positions.map(s=>P.symmetryIndex(s).toString()));A(q.openingPlan[0].seed>seed);A(!seen.has(q.openingPlan[0].opening));A(q.promotion.verifiedRecords);A(!G.promotion(prior,{excluded:seen}).verifiedRecords);
 const duplicate=structuredClone(g);for(const s of duplicate.positions){s.blocks=s.blocks.map(b=>b.slice().reverse());}const same=G.compare(model,model,1,1,seed,[duplicate,g]);A.deepEqual(same.openingPlan,q.openingPlan);
});
test('shared replay stops at threefold adjudication, permits final draw and optional no-draw games',()=>{
 for(const geometry of ['queen','straight'])for(const first of [0,1]){let s=E.initial(geometry,first),moves=[];const cycle=first?[51,2,52,3]:[2,51,3,52];for(let j=0;j<2;j++)for(const to of cycle){let m=E.legal(s).find(x=>x.kind==='pass'&&x.to===to);moves.push(m);s=E.apply(s,m);}let rec={version:1,geometry,first,moves:moves.slice(),settings:{drawRule:true}};A.equal(E.replay(rec).moves.length,8);rec.moves.push(E.legal(s)[0]);A.throws(()=>E.replay(rec),/Move after repetition draw/);A.equal(E.replay({...rec,settings:{drawRule:false}}).moves.length,9);A.equal(E.replay({...rec,settings:undefined}).moves.length,9);}
});
test('timed experiments reject undisclosed unequal limits and report actual per-agent controls',()=>{
 const c={engine:'native',ms:25,nodes:5000},b={engine:'native',ms:1},opts={pairs:1,depth:2,plies:4,ms:1,timed:true};A.throws(()=>R.duel(c,b,opts),/Unequal timed budgets/);A.throws(()=>R.duel(c,b,{...opts,allowUnequalTime:'yes'}),/Invalid tournament budget/);
 const q=R.duel(c,b,{...opts,allowUnequalTime:true});A.equal(q.equalTimeBudget,false);A.equal(q.ms,null);A.equal(q.requestedMs,1);A.deepEqual(q.timeControls,{candidate:{depth:2,ms:25,nodes:5000,simulations:null},baseline:{depth:2,ms:1,nodes:null,simulations:null}});
 const equal=R.duel('native','mcts',opts);A(equal.equalTimeBudget);A.equal(equal.timeControls.candidate.ms,1);A.equal(equal.timeControls.baseline.simulations,256);
 const untimed=R.duel(c,b,{...opts,timed:false});A(!untimed.equalTimeBudget);const common=R.duel(c,{engine:'native',ms:25},opts);A(common.equalTimeBudget);A.equal(common.ms,25);A.equal(common.requestedMs,1);
});
test('CLI output alias guards preserve inputs through literal paths, hardlinks, and symlinks',()=>{
 const d=fs.mkdtempSync(path.join(os.tmpdir(),'km8-alias-'));try{const input=path.join(d,'input.json'),hard=path.join(d,'hard.json'),sym=path.join(d,'sym.json'),out=path.join(d,'output.json');fs.writeFileSync(input,JSON.stringify(model));fs.linkSync(input,hard);fs.symlinkSync(input,sym);const before=fs.readFileSync(input);const commands=[['league.js',['generate',input,'1','1','123'],4],['league.js',['compare',input,input,'1','1','123'],5],['cli.js',['train',input],1],['cli.js',['book',input],1],['cli.js',['solve','1','100',input],3],['cli.js',['retrograde','1',input],2],['ultra_cli.js',['pns','1','100',input],3],['ultra_cli.js',['book',input,'1'],3],['research.js',['puzzles',input,'1'],3]];
 for(const [script,args] of commands)for(const dest of [input,hard,sym]){const r=cp.spawnSync(process.execPath,[script,...args,dest],{encoding:'utf8',timeout:10000});A.notEqual(r.status,0,script);A.match(r.stderr,/Output path aliases input/);A.deepEqual(fs.readFileSync(input),before);}
 A.throws(()=>assertDistinctOutput('',input),/Missing output path/);A.throws(()=>assertDistinctOutput(path.join(input,'child'),input));A.equal(assertDistinctOutput(out,input,null,undefined),out);
 const ok=cp.spawnSync(process.execPath,['league.js','generate',input,'1','1','123',out],{encoding:'utf8',timeout:10000});A.equal(ok.status,0,ok.stderr);A(Array.isArray(JSON.parse(fs.readFileSync(out))));A.deepEqual(fs.readFileSync(input),before);
 }finally{fs.rmSync(d,{recursive:true,force:true});}
});

test('CLI search respects adjudicated match histories; proof search remains board-only',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'km8-history-'));try{const file=path.join(dir,'match.json'),weights=path.join(dir,'weights.json'),cert=path.join(dir,'proof.json');fs.writeFileSync(weights,JSON.stringify(E.WEIGHTS));let s=E.initial(),moves=[];for(let i=0;i<2;i++)for(const to of [2,51,3,52]){let m=E.legal(s).find(x=>x.kind==='pass'&&x.to===to);moves.push(m);s=E.apply(s,m);}let rec={version:1,geometry:'queen',first:0,moves,settings:{drawRule:true}};fs.writeFileSync(file,JSON.stringify(rec));const run=args=>{let r=cp.spawnSync(process.execPath,['cli.js',...args],{encoding:'utf8',timeout:10000});A.equal(r.status,0,r.stderr);return JSON.parse(r.stdout);};for(const args of [['search','1','1000',file],['search-model','model.json','1','1000',file],['search-weights',weights,'1','1000',file],['parallel','1','1000','2',file]]){const r=run(args);A.equal(r.move,null);A.equal(r.score,0);if(args[0]==='parallel'){A.equal(r.parallel,false);A.equal(r.complete,true);A.match(r.fallbackReason,/Repetition-aware/);}}
 A.equal(run(['book-move','opening-book.json',file]),null);const proof=run(['solve','1','100',file,cert]);A.equal(proof.result,'unknown');A.equal(JSON.parse(fs.readFileSync(cert)).rule,'no repetition adjudication');
 fs.writeFileSync(file,JSON.stringify({...rec,moves:moves.slice(0,4)}));const live=run(['parallel','1','1000','2',file]);A(live.move);A.equal(live.parallel,false);A(E.normalize(s,live.move));
 fs.writeFileSync(file,JSON.stringify({...rec,settings:{drawRule:false}}));A(run(['search','1','1000',file]).move);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
