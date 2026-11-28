/* Explicit bounded startup contract: nonterminating mutated geometry is an assertion
 * failure inside the VM, not an outer runner timeout. No production code is rewritten. */
const {test}=require('node:test'), a=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
for(const [file,api] of [['engine.js','Quixo'],['bitboard.js','QuixoBits']])test(`${file} initializes finite geometry within the startup bound`,()=>{
 const ctx=vm.createContext({});const src=fs.readFileSync(path.join(__dirname,file),'utf8');
 a.doesNotThrow(()=>vm.runInContext(src,ctx,{timeout:500}));
 a.equal(ctx[api].legalMoves(Array(25).fill(0),1).length,44);
});
