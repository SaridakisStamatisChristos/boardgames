"use strict";
const assert=require("node:assert/strict"),E=require("./engine.js"),P=require("./progress.js");
function verify(E,P){
 const b=E.parse(".Q../..N./..../.KP."),single="K...............",rook="R...P...........";
 for(let i=0;i<16;i++)assert.equal(E.index(E.sq(i)),i);
 for(const i of [-1,16,NaN,Infinity,1.5,"1",null])assert.throws(()=>E.sq(i),/square/);
 for(const s of [null,1,"a0","e1","a11","a1\n","A1"])assert.throws(()=>E.index(s),/square/);
 for(const fen of [null,1,"..../..../..../....","..../..../..../KK..","..../..../..../X...","..../..../..../K...\n"])assert.throws(()=>E.parse(fen));
 for(const input of [null,{},[],3,"","R","R...............\n","X...............","RRR.............","................"])assert.throws(()=>E.validate(input));
 assert.equal(E.replay(single," \n"),single);
 for(const seq of [null,{},42,"R a1-a2","B a1xa2","R a1xa3","R a1xa2;R a2xa3"])assert.throws(()=>E.replay(rook,seq));
 assert.throws(()=>E.replay(b,"Q b4xc3",true),/Incomplete/);
 assert.equal(E.replay(rook,"R a1xa2"),"....R...........");
 for(const bad of [0,-1,1.5,NaN,"2",null,Number.MAX_SAFE_INTEGER+1]){
  assert.throws(()=>E.solve(single,true,bad),/budget/);assert.throws(()=>E.analyze(single,true,bad),/budget/);
 }
 assert.throws(()=>E.analyze(single,true,Infinity),/budget/);
 for(const n of [0,1,11,2.1,NaN,"2",null])assert.throws(()=>E.generate(n),/parameters/);
 for(const attempts of [0,-1,1.5,NaN,Infinity,10001,"2",null])assert.throws(()=>E.generate(2,true,()=>0,attempts),/parameters/);
 for(const rng of [null,42,()=>null,()=>"0",()=>NaN,()=>-1,()=>1,()=>Infinity])assert.throws(()=>E.generate(2,true,rng),/random/i);
 const g=E.generate(2);assert(g&&g.line.length===1);
 assert.equal(E.solve(single).length,0);
 assert.equal(E.state(single),"won");
 assert.equal(E.analyze(single).solutions,"1");
 assert.equal(E.legal(rook,0,4),true);assert.equal(E.legal(rook,4,0),false);
 assert.equal(E.legal(rook,1,4),false);
 assert.equal(E.legal(rook,0,0),false);
 const p=P.create(),q=P.create();
 for(const id of [null,{},1,"","CA-0000","CA-28001","4-000000","4-380391","CA-1","4-1","unknown"]){
  assert.equal(P.index(id),-1);assert.equal(p.add(id),false);assert.equal(p.has(id),false);
 }
 assert.equal(P.index("CA-0001"),0);assert.equal(P.index("CA-00001"),0);assert.equal(P.index("CA-28000"),27999);
 assert.equal(P.index("4-000001"),28000);assert.equal(P.index("4-380390"),408389);
 for(const id of ["CA-0001","CA-28000","4-000001","4-380390"]){assert.equal(p.has(id),false);assert.equal(p.add(id),true);assert.equal(p.has(id),true);assert.equal(p.add(id),false);}
 assert.equal(p.count("atlas"),2);assert.equal(p.count("census"),2);
 assert(q.merge(p.encode()));assert(!q.merge(p.encode()));assert.equal(q.encode(),p.encode());
 assert.equal(q.merge("bad"),false);
 const invalid=P.create(),empty=invalid.encode();assert.equal(invalid.merge("01x"+empty.slice(3)),false);assert.equal(invalid.encode(),empty);
 // Padding bits outside the actual domain must never become phantom clears.
 const padding=P.create();const raw=padding.encode();assert.equal(padding.merge(raw.slice(0,-2)+"c0"),false);
 assert.equal(padding.count("atlas"),0);assert.equal(padding.count("census"),0);assert.equal(padding.encode(),raw);
 return true;
}
module.exports=verify;
if(require.main===module){verify(E,P);console.log("PASS: core boundary contracts, replay completeness, generator inputs, progress ID and bitmap padding");}
