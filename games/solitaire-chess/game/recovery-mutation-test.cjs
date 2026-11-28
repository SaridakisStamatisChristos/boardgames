"use strict";
const fs=require("node:fs"),path=require("node:path"),verify=require("./recovery-test.cjs");
function campaign(source){
 const cases=[
 ["missing-save-pending-feedback",'if(!$("storage").textContent.includes("retained in this session"))$("storage").textContent="Saving progress…";',''],
 ["scan-cleared-census",'if(cleared[mode()].count("census")===censusCount){notice="All census puzzles are cleared.";render();return;}',''],
 ["unbounded-lock-queue","if(pendingSaves.has(k))return;",""],
 ["cleanup-aborts-cancellation","try{t.worker.terminate();}catch{/* cleanup must not prevent UI recovery */}","t.worker.terminate();"],
 ["accept-nonstring-error",'&&(e.data.ok||typeof e.data.error==="string")',''],
 ["migration-bypasses-union","for(const k of migrationWrites)persist(k);","for(const k of migrationWrites)localStorage.setItem(key(k),cleared[k].encode());"],
 ["delete-changed-legacy","if(localStorage.getItem(store)===legacyRaw)localStorage.removeItem(store);","localStorage.removeItem(store);"],
 ["accept-premature-incomplete","if(a.visited!==50000)throw Error(\"Invalid incomplete analysis result\");",""],
 ["accept-wrong-difficulty","||a.difficulty!==expected",""],
 ["accept-inconsistent-first","||(a.legalFirst>0&&(wins===0n)!==(a.winningFirst===0))",""],
 ["truncated-solver-witness","verifyWitness(board(),path,keep);",""],
 ["unproven-generation","verifyWitness(g.board,g.line,keep);",""],
 ["invalid-analysis","verifyAnalysis(a);",""],
 ["no-save-retry","||dirty.has(mode())",""],
 ["ignore-stale-snapshot","if(cleared[k].encode()!==e.newValue)persist(k);","if(changed)persist(k);"],
 ["redundant-write","if(previous!==encoded)localStorage.setItem","localStorage.setItem"],
 ["accept-stale-worker","if(task!==current)return;",""],
 ["retroactive-assistance",'if(E.state(board(),keep)!=="won")assisted=true;',"assisted=true;"],
 ["retain-obsolete-redo","frames=frames.slice(0,cursor+1);",""],
 ["ignore-rule-reset",'keep=$("keep").checked;load(at);','keep=$("keep").checked;render();']
 ];
 verify(source);
 const results=[];
 for(const [name,from,to] of cases){
  if(!source.includes(from))throw Error("Missing mutation anchor "+name);
  const changed=source.replace(from,to);
  // A syntax error is not a successful behavioral kill.
  try{new Function(changed);}catch(e){results.push({name,status:"invalid",reason:e.message});continue;}
  try{verify(changed);results.push({name,status:"survived"});}
  catch(e){results.push({name,status:"killed",reason:String(e.message||e).slice(0,200)});}
 }
 return {results,killed:results.filter(x=>x.status==="killed").length,total:results.length};
}
module.exports=campaign;
if(require.main===module){
 const result=campaign(fs.readFileSync(path.join(__dirname,"ui.js"),"utf8"));
 console.log(JSON.stringify(result,null,2));if(result.killed!==result.total)process.exitCode=1;
}
