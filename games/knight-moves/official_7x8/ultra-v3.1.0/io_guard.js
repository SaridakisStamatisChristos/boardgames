'use strict';
// Never let an output destroy an input, including hardlink and symlink aliases.
// This is an accidental-overwrite guard, not a sandbox against concurrent filesystem changes.
const fs=require('node:fs'),path=require('node:path');
function stat(file){try{return fs.statSync(file,{bigint:true});}catch(e){if(e.code==='ENOENT')return null;throw e;}}
function assertDistinctOutput(output,...inputs){
 if(typeof output!=='string'||!output.length)throw Error('Missing output path');
 const dest=path.resolve(output),ds=stat(dest);
 for(const source of inputs){if(source===undefined||source===null)continue;const src=path.resolve(source),ss=stat(src);
  if(src===dest||ss&&ds&&ss.dev===ds.dev&&ss.ino===ds.ino)throw Error('Output path aliases input: '+source);
 }
 return output;
}
// Commit a complete output in the destination directory. A failed write must
// not truncate the previous artifact. No cross-file transaction or directory
// fsync guarantee is implied. Refuse symlinks to avoid replacing their meaning.
function atomicWrite(output,data){
 const dest=path.resolve(output);let mode=0o666;
 try{const prior=fs.lstatSync(dest);if(!prior.isFile())throw Error('Output must be a regular file: '+output);mode=prior.mode&0o777;}catch(e){if(e.code!=='ENOENT')throw e;}
 const dir=fs.mkdtempSync(path.join(path.dirname(dest),'.km-write-')),tmp=path.join(dir,'output');
 try{fs.writeFileSync(tmp,data,{flag:'wx',mode,flush:true});fs.renameSync(tmp,dest);}finally{fs.rmSync(dir,{recursive:true,force:true});}
}
module.exports={assertDistinctOutput,atomicWrite};
