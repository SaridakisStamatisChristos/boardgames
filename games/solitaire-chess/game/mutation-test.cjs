"use strict";
// Targeted, non-equivalent semantic mutants. A syntax error is not a kill.
function campaign(engine,progress,verify){
 const cases=[
 ["engine","allow-empty-target",'||b[t]==="."',''],
 // Removing the redundant self-check is equivalent: all six piece geometries reject zero displacement.
 ["engine","reject-a1-captures","||a===t","||a===t||a===0"],
 ["engine","ignore-king-policy",'||(keepKing&&b[t]==="K")',''],
 ["engine","knight-geometry","x*y===2","x*y===1"],
 ["engine","pawn-direction","dy===1","dy===-1"],
 ["engine","king-distance","Math.max(x,y)===1","Math.max(x,y)<=2"],
 ["engine","queen-no-diagonal","if(!diag&&!straight)return false","if(!straight)return false"],
 ["engine","rook-diagonal","case \"R\":if(!straight)","case \"R\":if(!straight&&!diag)"],
 ["engine","bishop-straight","case \"B\":if(!diag)","case \"B\":if(!diag&&!straight)"],
 ["engine","ignore-blocker",'if(b[i]!==".")return false;','if(false)return false;'],
 ["engine","preserve-source",'next[a]=".";',''],
 ["engine","swap-victim",'next[t]=next[a];','next[t]=next[t];'],
 ["engine","invent-win","memo.set(s,null);return null;","memo.set(s,[]);return [];"],
 ["engine","reject-win","if(count(s)===1)return [];","if(count(s)===1)return null;"],
 ["engine","terminal-classification",'"playing":"stuck"','"stuck":"playing"'],
 ["engine","count-only-one","wins+=child.wins;","wins=child.wins;"],
 ["engine","drop-terminal-paths","leaves+=child.leaves;","leaves=child.leaves;"],
 ["engine","probability-drop-child","probability+=child.p;","probability=child.p;"],
 ["engine","probability-not-normalized","/options.length:0","/1:0"],
 ["engine","winning-first-inverted",'.wins>0n).length','.wins===0n).length'],
 ["engine","generator-witness-order","line.unshift(chosen.move)","line.push(chosen.move)"],
 ["engine","remove-inventory-check",'if([...b].filter(x=>x===p).length>limits[p])','if(false)'],
 ["engine","ignore-solver-budget","if(++visited>budget)throw Error","if(false)throw Error"],
 ["engine","ignore-analysis-budget","if(++visited>budget)throw limit;","if(false)throw limit;"],
 ["progress","alias-census-start","27999+n","27998+n"],
 ["progress","drop-idempotence","if(data[byte]&mask)return false;",""],
 ["progress","wrong-census-count","else census++;","else atlas++;"],
 ["progress","discard-merge","&~data[j]","&0"],
 ["progress","accept-out-of-range","n<=380390","n<=380391"],
 ["engine","unsafe-solver-budget","!Number.isSafeInteger(budget)","!Number.isInteger(budget)"],
 ["engine","unbounded-generator-retries","||attempts>10000",""],
 ["engine","wrong-replay-mover",'if(b[a]!==match[1])throw Error("Wrong moving piece");',''],
 ["engine","incomplete-replay-accepted",'if(count(b)!==1)throw Error("Incomplete solution");',''],
 ["engine","reject-terminal-empty-replay",'if(count(b)===1&&sequence.trim()==="")return b;',''],
 ["progress","accept-invalid-hex","||!/^[0-9a-f]+$/.test(s)",""],
 ["progress","accept-padding-bits","||i>=N",""]
 ];
 const load=s=>{const m={exports:{}};new Function("module",s)(m);return m.exports;};
 const baseline=verify(load(engine),load(progress));
 const results=[];
 for(const [which,name,from,to] of cases){
  const source=which==="engine"?engine:progress;
  if(!source.includes(from))throw Error("Missing mutation anchor: "+name);
  const changed=source.replace(from,to);
  let mutated;
  try{mutated=load(changed);}catch(e){results.push({name,status:"invalid",reason:e.message});continue;}
  try{verify(which==="engine"?mutated:load(engine),which==="progress"?mutated:load(progress));results.push({name,status:"survived"});}
  catch(e){results.push({name,status:"killed",reason:String(e.message||e).slice(0,200)});}
 }
 return {baseline,excludedEquivalent:[{name:"allow-self-capture",reason:"Every piece geometry independently rejects zero displacement; confirmed surviving initial run."}],results,killed:results.filter(x=>x.status==="killed").length,total:results.length};
}
if(typeof module==="object")module.exports=campaign;
if(typeof require==="function"&&require.main===module){
 const fs=require("node:fs"),path=require("node:path"),read=p=>fs.readFileSync(path.join(__dirname,p),"utf8");
 const r=campaign(read("engine.js"),read("progress.js"),(E,P)=>{const stats=require("./property-suite.cjs")(E,P);require("./boundary-test.cjs")(E,P);return stats;});
 console.log(JSON.stringify(r,null,2));
 if(r.killed!==r.total)process.exitCode=1;
}
