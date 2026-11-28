'use strict';
const {Worker,isMainThread,parentPort}=require('node:worker_threads'),P=require('./parallel26');
if(!isMainThread)parentPort.on('message',q=>parentPort.postMessage(P.workerHandler(q)));
function transport(){const w=new Worker(__filename);return {send:q=>w.postMessage(q),subscribe:(message,error)=>{w.on('message',message);w.on('error',error);w.on('messageerror',error);w.on('exit',code=>error(Error('Worker exited '+code)));},close:()=>{w.terminate().catch(()=>{});}};}
module.exports={parallel:(s,opts)=>P.search(s,opts,transport)};
