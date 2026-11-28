'use strict';
// Rerun the exact surviving v3.0.13 mutations using mapped source spans and stronger behavior tests.
// A timeout, harness failure, or invalid source never counts as a killed mutant.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process'),crypto=require('node:crypto');
const root=__dirname,plan=JSON.parse(fs.readFileSync(path.join(root,process.argv[2]||'evidence/campaign14/matched-plan.json'))),out=path.resolve(root,process.argv[3]||'evidence/campaign14/matched'),concurrency=Number(process.argv[4]||3);
if(!Number.isInteger(concurrency)||concurrency<1||concurrency>8)throw Error('Invalid concurrency');fs.mkdirSync(out,{recursive:true});
const scopes={
 'engine.js':['test_campaign14.js','test_forge.js','test_repair6.js','test_campaign13.js','engine and advanced|PVS and full|all search adapters count|randomized exact engine'],
 'advanced.js':['test_campaign14.js','test_forge.js','test_repair6.js','test_campaign13.js','engine and advanced|PVS and full|all search adapters count|randomized exact engine'],
 'ultra.js':['test_campaign14.js','test_ultra.js','test_repair6.js','engine and advanced|Native legal endpoints|Native rejects malformed|Policy normalized|MCTS avoids|all search adapters count'],
 'solve.js':['test_campaign14.js','test_repair11.js','test_repair6.js','proof_number and solve|proof verification covers a real|proof verification covers exactly'],
 'proof_number.js':['test_campaign14.js','test_ultra.js','test_campaign13_coverage.js','proof_number and solve|PNS certificates|Combinatorial rank|proof verifier failure'],
 'lab.js':['test_campaign14.js','test_repair3.js','test_repair4.js','test_repair11.js','lab research league|legacy research rejects|tuning schedules|self-play fails closed'],
 'league.js':['test_campaign14.js','test_repair6.js','test_repair11.js','lab research league|strict replay gate|training and promotion'],
 'research.js':['test_campaign14.js','test_repair10.js','test_repair3.js','lab research league|deterministic self-play|all configured opponents'],
 'parallel.js':['test_campaign14.js','test_repair11.js','test_repair4.js','native_parallel and parallel|parallel worker reply|actual worker entrypoints|parallel workers cannot inject'],
 'native_parallel.js':['test_campaign14.js','test_repair11.js','test_ultra.js','test_repair4.js','native_parallel and parallel|parallel worker reply|actual worker entrypoints|Native parallel exact root|parallel workers cannot inject'],
 'cli.js':['test_campaign14.js','test_repair8.js','CLI and ultra_cli|CLI search respects'],
 'ultra_cli.js':['test_campaign14.js','test_repair9.js','CLI and ultra_cli|Ultra CLI accepts'],
 'benchmark.js':['test_campaign14.js','test_campaign13.js','benchmark programs preserve|benchmark rejects malformed telemetry|benchmark detects an inferior'],
 'benchmark_ultra.js':['test_campaign14.js','test_campaign13.js','benchmark programs preserve|benchmark rejects malformed telemetry|benchmark detects an inferior'],
 'benchmark_check.js':['test_campaign14.js','test_campaign13.js','benchmark checker rejects|move-value checker'],
};
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');for(let j of plan){if(j.unmapped)continue;let s=fs.readFileSync(path.join(root,j.file),'utf8');if(sha(s)!==j.source_sha256||s.slice(j.start,j.end)!==j.original)throw Error('Mutation plan/source mismatch: '+j.file);if(!scopes[j.file])throw Error('Missing test scope');}
function run(dir,args,ms=45000){return new Promise(resolve=>{let log='',timed=false,p=cp.spawn(process.execPath,args,{cwd:dir,stdio:['ignore','pipe','pipe'],detached:process.platform!=='win32'});let timer=setTimeout(()=>{timed=true;try{if(process.platform==='win32')p.kill('SIGKILL');else process.kill(-p.pid,'SIGKILL');}catch{}},ms);for(const stream of [p.stdout,p.stderr])stream.on('data',d=>{log=(log+d).slice(-20000)});p.once('error',e=>{clearTimeout(timer);resolve({status:null,log:String(e),timed})});p.once('close',(status,signal)=>{clearTimeout(timer);resolve({status,signal,log,timed})});});}
let i=0,rows=[];const raw=path.join(out,'results.jsonl');fs.writeFileSync(raw,'');function record(x){rows.push(x);fs.appendFileSync(raw,JSON.stringify(x)+'\n');if(rows.length%8===0)console.log(rows.length+'/'+plan.length);}
async function worker(){const dir=fs.mkdtempSync(path.join(os.tmpdir(),'km14-mut-'));try{for(const entry of fs.readdirSync(root)){if(entry==='__pycache__')continue;if(entry==='evidence'){fs.mkdirSync(path.join(dir,entry));for(const f of fs.readdirSync(path.join(root,entry))){if(f.startsWith('campaign'))continue;fs.cpSync(path.join(root,entry,f),path.join(dir,entry,f),{recursive:true});}continue;}fs.cpSync(path.join(root,entry),path.join(dir,entry),{recursive:true});}
 const base={};while(i<plan.length){const j=plan[i++];if(j.unmapped){record({...j,result:'unmapped'});continue;}let files=scopes[j.file].slice(),pattern=files.pop(),args=['--test','--test-name-pattern='+pattern,...files],tag=j.file;let f=path.join(dir,j.file),s=fs.readFileSync(f,'utf8');if(!base[tag])base[tag]=await run(dir,args,60000);if(base[tag].status!==0||!/# pass [1-9]/.test(base[tag].log)){record({...j,result:'baseline-failure',log:base[tag].log});continue;}
 try{fs.writeFileSync(f,s.slice(0,j.start)+j.text+s.slice(j.end));let syntax=await run(dir,['--check',j.file],5000);if(syntax.status!==0){record({...j,result:'invalid-mutant',log:syntax.log});continue;}let r=await run(dir,args,45000);let kind=r.timed?'timeout':r.status===0?'survived':r.status===1&&/# fail [1-9]/.test(r.log)?'killed':'infrastructure';record({...j,result:kind,log:r.log});}finally{fs.writeFileSync(f,s);}
 }
 }finally{fs.rmSync(dir,{recursive:true,force:true});}}
(async()=>{await Promise.all(Array.from({length:concurrency},worker));let counts={};for(const r of rows)counts[r.result]=(counts[r.result]||0)+1;fs.writeFileSync(path.join(out,'summary.json'),JSON.stringify({count:plan.length,counts,rows:rows.map(({log,...r})=>r)},null,2));console.log(counts);if(rows.length!==plan.length||rows.some(r=>['baseline-failure','timeout','infrastructure','unmapped'].includes(r.result)))process.exitCode=2;})().catch(e=>{console.error(e);process.exitCode=1;});
