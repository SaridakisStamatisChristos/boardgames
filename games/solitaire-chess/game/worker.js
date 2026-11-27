"use strict";
self.onmessage=e=>{
 try{
  const {kind,board,keep,n}=e.data,E=globalThis.CaptureEngine;
  let result;
  if(kind==="solve")result=E.solve(board,keep,100000);
  else if(kind==="analyze")result=E.analyze(board,keep,50000);
  else if(kind==="generate")result=E.generate(n,keep);
  else throw Error("Unknown request");
  self.postMessage({ok:true,result});
 }catch(e){self.postMessage({ok:false,error:String(e.message||e)});}
};
