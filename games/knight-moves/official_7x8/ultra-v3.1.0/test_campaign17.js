'use strict';
const test=require('node:test'),A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{atomicWrite}=require('./io_guard');
function tmp(fn){let d=fs.mkdtempSync(path.join(os.tmpdir(),'km17-atomic-'));try{fn(d);}finally{fs.rmSync(d,{recursive:true,force:true});}}
test('atomic outputs preserve prior artifact on short write and failed rename',()=>tmp(d=>{
 const p=path.join(d,'file.json');atomicWrite(p,'old');A.equal(fs.readFileSync(p,'utf8'),'old');fs.chmodSync(p,0o640);atomicWrite(p,'new');A.equal(fs.readFileSync(p,'utf8'),'new');A.equal(fs.statSync(p).mode&0o777,0o640);
 const write=fs.writeFileSync,rename=fs.renameSync;try{fs.writeFileSync=(f,data,opts)=>{write(f,'partial',opts);throw Object.assign(Error('disk full'),{code:'ENOSPC'});};A.throws(()=>atomicWrite(p,'newer'),/disk full/);}finally{fs.writeFileSync=write;}A.equal(fs.readFileSync(p,'utf8'),'new');A.deepEqual(fs.readdirSync(d),['file.json']);
 try{fs.renameSync=()=>{throw Error('rename failed')};A.throws(()=>atomicWrite(p,'newer'),/rename failed/);}finally{fs.renameSync=rename;}A.equal(fs.readFileSync(p,'utf8'),'new');A.deepEqual(fs.readdirSync(d),['file.json']);
 A.throws(()=>atomicWrite(d,'bad'),/regular file/);let link=path.join(d,'link');fs.symlinkSync(p,link);A.throws(()=>atomicWrite(link,'bad'),/regular file/);A(fs.lstatSync(link).isSymbolicLink());A.equal(fs.readFileSync(p,'utf8'),'new');A.throws(()=>atomicWrite(path.join(d,'missing','file'),'x'),/ENOENT/);
}));
