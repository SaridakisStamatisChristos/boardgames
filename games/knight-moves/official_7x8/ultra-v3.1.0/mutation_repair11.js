'use strict';
// Carry forward the earlier targeted campaign and independently restore the two defect families.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process'),A=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'mutation-results.json'),dir=fs.mkdtempSync(path.join(os.tmpdir(),'km-mutation11-'));
try{
 const old=path.join(dir,'previous.json');const previous=cp.spawnSync(process.execPath,[path.join(__dirname,'mutation_repair10.js'),old],{encoding:'utf8',timeout:120000,maxBuffer:4e6});if(previous.status!==0)throw Error(previous.stdout+'\n'+previous.stderr+'\n'+previous.error);process.stdout.write(previous.stdout);
 const summary=JSON.parse(fs.readFileSync(old,'utf8'));
 for(const f of ['cli.js','ultra_cli.js','engine.js','advanced.js','ultra.js','lab.js','research.js','league.js','solve.js','proof_number.js','parallel.js','native_parallel.js','io_guard.js','test_repair11.js','test_openings.js','model.json','policy-model.json','opening-book.json','native/knight.wasm','evidence/ultra-games.json','evidence/ultra-puzzles.json']){const dst=path.join(dir,f);fs.mkdirSync(path.dirname(dst),{recursive:true});fs.copyFileSync(path.join(__dirname,f),dst);}
 const cases=[
 ['accept-malformed-match-marker','cli.js',"if(q&&Object.hasOwn(q,'moves'))",'if(q.moves)','malformed match markers',/ERR_ASSERTION/],
 ['legacy-worker-destructure-outside-error-boundary','parallel.js',"parentPort.on('message',request=>{try{const {s,move,depth,ms}=request;","parentPort.on('message',({s,move,depth,ms})=>{try{",'real parallel worker rejects',/Cannot destructure/],
 ['native-worker-destructure-outside-error-boundary','native_parallel.js',"parentPort.on('message',request=>{try{const {s,move,depth,ms,mode}=request;","parentPort.on('message',({s,move,depth,ms,mode})=>{try{",'real parallel worker rejects',/Cannot destructure/]
 ];
 const run=pattern=>cp.spawnSync(process.execPath,['--test','--test-name-pattern',pattern,'test_repair11.js'],{cwd:dir,encoding:'utf8',timeout:15000,maxBuffer:2e6});
 for(const [name,file,before,after,pattern,expected] of cases){const p=path.join(dir,file),orig=fs.readFileSync(p,'utf8');A.equal(orig.split(before).length,2);const control=run(pattern);A.equal(control.status,0,control.stdout+control.stderr);let mutant;try{fs.writeFileSync(p,orig.replace(before,after));mutant=run(pattern);}finally{fs.writeFileSync(p,orig);}const state=mutant.status===0?'SURVIVED':mutant.status===1&&/not ok \d+ - /.test(mutant.stdout)&&expected.test(mutant.stdout)?'KILLED':'ERROR';summary.results.push({name,file,pattern,state,status:mutant.status,stdout:mutant.stdout,stderr:mutant.stderr,error:mutant.error?.message});console.log(name,state);}
 summary.mutants=summary.results.length;summary.killed=summary.results.filter(x=>x.state==='KILLED').length;summary.survived=summary.results.filter(x=>x.state==='SURVIVED').length;summary.errors=summary.results.filter(x=>x.state==='ERROR').length;fs.writeFileSync(out,JSON.stringify(summary,null,2));if(summary.survived||summary.errors)process.exitCode=1;
}finally{fs.rmSync(dir,{recursive:true,force:true});}
