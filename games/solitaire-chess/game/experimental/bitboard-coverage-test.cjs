"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const E=require("../engine.js"),P=require("../progress.js"),make=require("./bitboard.cjs"),B=make(E);
require("../property-suite.cjs")(B,P,{large:true});
require("../boundary-test.cjs")(B,P);
require("../resource-test.cjs")(B,P);
for(const [b,k,difficulty] of [
 ["......K...RQ..R.",true,"Forgiving"],["...R........QK.R",false,"Moderate"],
 [".KQ...B.N....B..",true,"Demanding"],[".Q..RK.....NP.B.",true,"Severe"],
 ["P..P............",false,"Unsolvable"]
]){
 const a=B.analyze(b,k);assert.equal(a.difficulty,difficulty);assert.deepEqual(a,E.analyze(b,k));
}
assert.deepEqual(B.solve("K..............."),[]);
assert.equal(B.analyze("K...............").solutions,"1");
assert.deepEqual(B.moves("RK.............."),[[0,1],[1,0]]);
assert.throws(()=>B.analyze("RK..............",false,Infinity),/budget/);
assert.throws(()=>B.solve("RK..............",false,NaN),/budget/);
// Exercise the actual browser adapter without relying on CommonJS.
const filename=path.join(__dirname,"bitboard.cjs"),context=vm.createContext({CaptureEngine:E});
vm.runInContext(fs.readFileSync(filename,"utf8"),context,{filename});
assert.equal(context.CaptureEngine.searchBackend,"bitboard");
assert.equal(JSON.stringify(context.CaptureEngine.solve("RK..............")),JSON.stringify(E.solve("RK..............")));
// An unexpected failure must propagate, not masquerade as budget exhaustion.
const clz=Math.clz32;
try{Math.clz32=()=>{throw Error("injected traversal failure");};assert.throws(()=>B.analyze("RK.............."),/injected traversal failure/);}
finally{Math.clz32=clz;}
console.log("PASS bitboard coverage contracts, all difficulty bands, browser adapter and unexpected exception propagation");
