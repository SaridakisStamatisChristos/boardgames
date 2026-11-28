'use strict';
// Exact nominal index (including holes for simultaneous goals); all arithmetic is
// integral and below 2^53. No bitwise operators on the full position ID.
const E=require('./engine'),Q=require('./quotient40');
const C=Array.from({length:57},()=>Array(6).fill(0));
for(let n=0;n<=56;n++){C[n][0]=1;for(let k=1;k<=Math.min(n,5);k++)C[n][k]=(C[n-1]?.[k]??0)+C[n-1][k-1];}
const A=C[56][5],B=C[51][5],PER_VARIANT=A*B*50,SIZE=PER_VARIANT*2;
function combinationRank(xs,n){
 if(!Number.isInteger(n)||n<5||n>56||!Array.isArray(xs)||xs.length!==5||xs.some((x,i)=>!Number.isInteger(x)||x<0||x>=n||(i&&x<=xs[i-1])))throw Error('Invalid combination');
 return xs.reduce((sum,x,i)=>sum+C[x][i+1],0);
}
function combinationUnrank(r,n){
 if(!Number.isInteger(n)||n<5||n>56||!Number.isSafeInteger(r)||r<0||r>=C[n][5])throw Error('Invalid combination index');
 const xs=Array(5);let x=n-1;
 for(let k=5;k>=1;k--){while(C[x][k]>r)x--;xs[k-1]=x;r-=C[x][k];x--;}
 return xs;
}
function encode(input){
 const s=E.state(input.blocks,input.balls,input.turn,input.geometry);
 const [w,b]=s.blocks,rel=b.map(x=>x-w.filter(y=>y<x).length);
 const placement=combinationRank(w,56)*B+combinationRank(rel,51);
 return (((placement*5+w.indexOf(s.balls[0]))*5+b.indexOf(s.balls[1]))*2+s.turn)+(s.geometry==='straight'?PER_VARIANT:0);
}
function decodeNominal(id){
 if(!Number.isSafeInteger(id)||id<0||id>=SIZE)throw Error('Invalid packed position ID');
 const geometry=id>=PER_VARIANT?'straight':'queen';let r=id%PER_VARIANT;
 const turn=r%2;r=Math.floor(r/2);const bi=r%5;r=Math.floor(r/5);const wi=r%5;r=Math.floor(r/5);
 const w=combinationUnrank(Math.floor(r/B),56),relative=combinationUnrank(r%B,51);
 const remaining=Array.from({length:56},(_,i)=>i).filter(x=>!w.includes(x)),b=relative.map(x=>remaining[x]);
 return {blocks:[w,b],balls:[w[wi],b[bi]],turn,geometry};
}
function decode(id){const s=decodeNominal(id);return E.state(s.blocks,s.balls,s.turn,s.geometry);}
function canonicalId(s){return encode(Q.canonical(s).s);}
// 50 bits, seven bytes little endian. Reject noncanonical high bits by range check.
// Buffer.writeUIntLE supports at most six bytes: encode the high byte separately.
function pack(id){decodeNominal(id);const b=Buffer.alloc(7),low=2**48;b.writeUIntLE(id%low,0,6);b[6]=Math.floor(id/low);return b;}
function unpack(b){if(!Buffer.isBuffer(b)||b.length!==7)throw Error('Invalid packed bytes');const id=b.readUIntLE(0,6)+b[6]*2**48;decodeNominal(id);return id;}
module.exports={combinationRank,combinationUnrank,encode,decode,decodeNominal,canonicalId,pack,unpack,PER_VARIANT,SIZE};
