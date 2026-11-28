"use strict";
const assert=require("node:assert/strict"),P=require("./progress.js");
function verify(P){
 const c=P.create(),k=P.create();c.add("CA-0001");c.add("4-380390");k.add("CA-28000");k.add("4-000001");
 const text=P.exportBackup(c.encode(),k.encode()),raw=JSON.parse(text);
 assert(text.length<P.maxBackupBytes);
 const b=P.readBackup(text);assert.equal(b.classic,c.encode());assert.equal(b.king,k.encode());
 const local=P.create();local.add("CA-0002");local.merge(b.classic);assert(local.has("CA-0001")&&local.has("CA-0002")&&local.has("4-380390"));assert(!local.merge(b.classic));
 const reject=x=>assert.throws(()=>P.readBackup(x));
 for(const x of [null,{},[],1,"", "x".repeat(P.maxBackupBytes+1),"null","[]","1",JSON.stringify({...raw,format:"other"}),JSON.stringify({...raw,version:2}),JSON.stringify({...raw,catalog:"other"}),JSON.stringify({...raw,extra:1}),JSON.stringify({...raw,king:undefined}),JSON.stringify({...raw,classic:"bad"}),JSON.stringify({...raw,king:"g"+raw.king.slice(1)}),JSON.stringify({...raw,king:raw.king.slice(0,-2)+"c0"})])reject(x);
 for(const x of [null,42,"","f".repeat(c.encode().length), "g"+c.encode().slice(1)]){assert.throws(()=>P.exportBackup(x,k.encode()));assert.throws(()=>P.exportBackup(c.encode(),x));}
 const full=P.create();full.merge("f".repeat(c.encode().length));
 const round=P.readBackup(P.exportBackup(full.encode(),full.encode()));
 const a=P.create();assert(a.merge(round.king));assert.equal(a.count("atlas"),28000);assert.equal(a.count("census"),380390);
 return {bytes:text.length,fullCapacity:408390,invalidImports:16};
}
module.exports=verify;
if(require.main===module)console.log("PASS portable progress",JSON.stringify(verify(P)));
