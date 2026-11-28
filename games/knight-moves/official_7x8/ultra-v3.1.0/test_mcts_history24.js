'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),E=require('./ultra'),{randomState}=require('./test_history24');
// Load the exact archived implementation in a separate module context with
// the same game rules and policy. All comparisons use completed simulations.
const oldModule={exports:{}};vm.runInNewContext(fs.readFileSync('evidence/history24/baseline-ultra.js','utf8'),{module:oldModule,require,globalThis:{},__dirname,performance,WebAssembly,Int32Array,Uint8Array});const old=oldModule.exports;
const canonical=r=>{const {elapsed,...rest}=r;return JSON.parse(JSON.stringify(rest));};
let count=0;for(let g of ['queen','straight']){let s=E.initial(g);const q=E.apply(s,E.legal(s)[0]),r=E.apply(s,E.legal(s)[1]);let hs=[undefined,[],[E.key(s)],[E.key(q),E.key(q),E.key(s)],[E.key(s),E.key(s),E.key(s)]];for(let n of [1,32,128,512])for(let h of hs){let opts={simulations:n,ms:60000,history:h};assert.deepEqual(canonical(E.mcts(s,opts)),canonical(old.mcts(s,opts)));count++;}let long=[];for(let i=0;i<10000;i++){try{long.push(E.key(randomState(g)));}catch{i--;}}long.push(E.key(s));const opts={simulations:256,ms:60000,history:long};assert.deepEqual(canonical(E.mcts(s,opts)),canonical(old.mcts(s,opts)));count++;}
console.log(`PASS: ${count} deterministic MCTS comparisons, including 10001-entry histories`);
