"use strict";
function campaign(source,E,P,verify){
 const cases=[
 ["wrong-lane-shift","(i&7)*3","(i&7)*2"],
 ["drop-high-memo-lane","lo+hi*SHIFT","lo"],
 ["drop-low-memo-lane","lo+hi*SHIFT","hi"],
 ["wrong-pawn-direction","P:[[-1,1],[1,1]]","P:[[-1,-1],[1,-1]]"],
 ["ignore-blockers","||(occ&between[p][a*16+t])",""],
 ["ignore-king","(keep&&pieceAt(lo,hi,t)===1)","false"],
 ["clear-victim-occupancy","occ^(1<<a)","occ^(1<<t)"],
 ["wrong-piece-count","n-1","n-2"],
 ["drop-child-count","wins+=child.wins","wins=child.wins"],
 ["drop-probability-child","probability+=child.p","probability=child.p"],
 ["ignore-budget","if(++visited>budget)throw limit;","if(false)throw limit;"]
 ];
 const load=s=>{const m={exports:{}};new Function("module",s)(m);return m.exports(E);};
 verify(load(source),P);
 const results=[];
 for(const [name,from,to] of cases){
  if(!source.includes(from))throw Error("missing mutation anchor "+name);
  let mutated;try{mutated=load(source.replaceAll(from,to));}catch(e){results.push({name,status:"invalid",reason:e.message});continue;}
  try{verify(mutated,P);results.push({name,status:"survived"});}
  catch(e){results.push({name,status:"killed",reason:String(e.message||e).slice(0,160)});}
 }
 return {killed:results.filter(x=>x.status==="killed").length,total:results.length,results};
}
module.exports=campaign;
if(typeof require==="function"&&require.main===module){
 const fs=require("node:fs"),path=require("node:path"),E=require("../engine.js"),P=require("../progress.js");
 const r=campaign(fs.readFileSync(path.join(__dirname,"bitboard.cjs"),"utf8"),E,P,require("../property-suite.cjs"));
 console.log(JSON.stringify(r,null,2));if(r.killed!==r.total)process.exitCode=1;
}
