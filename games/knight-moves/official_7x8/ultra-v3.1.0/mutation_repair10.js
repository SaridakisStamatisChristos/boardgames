'use strict';
// Targeted, non-equivalent semantic mutants. Each is tested in an isolated temp tree.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process'),assert=require('node:assert/strict');
const cases=[
 ['arbitrary-angle-pass','engine.js',"s.geometry==='queen'?line.queen:","s.geometry==='queen'?true:",'exhaustive isolated'],
 ['ignore-enemy-blocker','engine.js','&&!line.cells.some(x=>s.blocks[other(p)].includes(x))','','exhaustive isolated'],
 ['ignore-prior-root-repetition','engine.js',"if(opts.history.at(-1)!==key(s))history.set(key(s),(history.get(key(s))||0)+1);",'', 'exact search frontier'],
 ['ignore-hard-node-limit','engine.js','if(nodes>=nodeLimit)throw STOP;nodes++;','nodes++;','exact search frontier'],
 ['wrong-terminal-mate-distance','advanced.js','return v===null?null:v===q.turn?MATE-ply:-MATE+ply;','return v===null?null:v===q.turn?MATE:-MATE;','exact search frontier'],
 ['ignore-proof-extras','solve.js','&&seen.size===Object.keys(c.entries).length','','proof certificate'],
 ['missing-pns-frontier-is-loss','proof_number.js',"root.n===0?'loss':'unknown'","root.n===0?'loss':'loss'",'proof certificate'],
 ['opening-dedup-disabled','research.js','if(!seen.has(opening))break;','break;','ordinary paired tournaments'],
 ['wrong-tournament-opening-identity','research.js','let planned=openingPlan[i];','let planned=openingPlan[0];','ordinary paired tournaments'],
 ['ignore-decision-trajectory','league.js',"if(actual.moves.length!==rec.moves.length||actual.winner!==rec.winner||actual.reason!==rec.reason||actual.moves.some((m,j)=>id(m)!==id(rec.moves[j])))throw Error('Model decision replay mismatch at game '+i);",'','model decision replay'],
 ['ignore-model-digest','league.js',"if(gate.modelDigests?.candidate!==digest(candidate)||gate.modelDigests?.baseline!==digest(baseline))throw Error('Model digest mismatch');",'','model decision replay'],
 ['ignore-timed-gate','league.js','||g.timed!==false','','model decision replay'],
 ['ignore-later-training-positions','league.js','for(const s of g.positions){','for(const s of g.positions.slice(4,5)){','gate excludes later','test_repair8.js'],
 ['ignore-draw-in-replay','engine.js',"if(counts&&(counts.get(key(s))||0)>=3)throw Error('Move after repetition draw');",'','shared replay stops','test_repair8.js'],
 ['allow-undisclosed-unequal-time','research.js',"if(timed&&!equalTimeBudget&&!allowUnequalTime)throw Error('Unequal timed budgets require allowUnequalTime');",'','timed experiments reject','test_repair8.js'],
 ['ignore-file-aliases','io_guard.js',"if(src===dest||ss&&ds&&ss.dev===ds.dev&&ss.ino===ds.ino)throw Error('Output path aliases input: '+source);",'','CLI output alias guards','test_repair8.js'],
 ['discard-match-history-in-cli-search','cli.js','return E.search(s,{...o,history});','return E.search(s,o);','CLI search respects','test_repair8.js'],
];
cases.push(
 ['undefined-profile-overrides','research.js','let o={...a,depth:a.depth===undefined?depth:a.depth,ms:a.ms===undefined?ms:a.ms};','let o={depth,ms,...a};','undefined profile fields','test_repair9.js'],
 ['noncanonical-book-lookup','lab.js','s=E.state(s.blocks,s.balls,s.turn,s.geometry);let entries=b.entries[E.key(s)];','let entries=b.entries[E.key(s)];','opening book canonicalizes','test_repair9.js'],
 ['ignore-gate-per-engine-controls','league.js',"if(['timeControls','requestedMs','equalTimeBudget'].some(k=>Object.hasOwn(g,k)))",'if(false)','model decision replay rejects contradictory','test_repair9.js'],
 ['discard-ultra-cli-history','ultra_cli.js',"ms:n(2,1000,600000),history});","ms:n(2,1000,600000)});",'Ultra CLI accepts match exports','test_repair9.js'],
);
cases.push(
 ['ignore-mcts-node-cap','ultra.js','const budget=Math.min(simulations,opts.nodes??Infinity);','const budget=simulations;','MCTS respects hard node limits','test_repair10.js'],
 ['ignore-effective-mcts-target','research.js','q.nodes<Math.min(a.simulations??5000,a.nodes??Infinity)','q.nodes<(a.simulations??5000)','deterministic self-play recognizes','test_repair10.js'],
 ['ignore-fractional-native-deadline','research.js','o.ms=Math.floor(o.ms);','','fractional native deadlines','test_repair10.js'],
);
let result=[];const dir=fs.mkdtempSync(path.join(os.tmpdir(),'km-mutation-'));try{
 for(const f of ['io_guard.js','cli.js','engine.js','advanced.js','ultra.js','lab.js','research.js','league.js','proof_number.js','solve.js','parallel.js','native_parallel.js','ultra_cli.js','model.json','policy-model.json','opening-book.json','test_repair7.js','test_repair8.js','test_repair9.js','test_repair10.js','evidence/combined-games.json','native/knight.wasm','native/knight-native','evidence/repair6/gate-smoke.json','evidence/repair6/uniform-test-model.json']){const dest=path.join(dir,f);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.copyFileSync(path.join(__dirname,f),dest);if(f.endsWith('knight-native'))fs.chmodSync(dest,0o755);}
 const run=(pattern,testFile)=>cp.spawnSync(process.execPath,['--test','--test-name-pattern',pattern,testFile],{cwd:dir,encoding:'utf8',timeout:30000,maxBuffer:2e6});
 for(const [name,file,before,after,pattern,testFile='test_repair7.js'] of cases){const p=path.join(dir,file),original=fs.readFileSync(p,'utf8');assert.equal(original.split(before).length,2,name+' anchor must occur exactly once');let control=run(pattern,testFile);assert.equal(control.status,0,control.stdout+control.stderr);fs.writeFileSync(p,original.replace(before,after));let mutant=run(pattern,testFile);fs.writeFileSync(p,original);let failed=/not ok \d+ - /.test(mutant.stdout)&&/AssertionError|ERR_ASSERTION|Proof number certificate failed|Invalid opening plan|Missing proof witness|MCTS deadline interrupted deterministic experiment/.test(mutant.stdout);let expectedControlFailure=name==='undefined-profile-overrides'&&/not ok \d+ - /.test(mutant.stdout)&&/Unequal timed budgets require allowUnequalTime/.test(mutant.stdout);let state=mutant.status===0?'SURVIVED':mutant.status===1&&(failed||expectedControlFailure)?'KILLED':'ERROR';result.push({name,file,pattern,state,status:mutant.status,stdout:mutant.stdout,stderr:mutant.stderr,error:mutant.error?.message});console.log(name,state);}
}finally{fs.rmSync(dir,{recursive:true,force:true});}
const summary={mutants:result.length,killed:result.filter(r=>r.state==='KILLED').length,survived:result.filter(r=>r.state==='SURVIVED').length,errors:result.filter(r=>r.state==='ERROR').length,results:result};fs.writeFileSync(process.argv[2]||'mutation-results.json',JSON.stringify(summary,null,2));if(summary.survived||summary.errors)process.exitCode=1;
