(function(root){'use strict';
const STORAGE_KEY='quixo-ultra.academy.v1';
function key(b,p){const s=[];for(let flip=0;flip<2;flip++)for(let rot=0;rot<4;rot++){let a=Array(25);for(let i=0;i<25;i++){let r=i/5|0,c=i%5;if(flip)c=4-c;for(let j=0;j<rot;j++)[r,c]=[c,4-r];a[r*5+c]=b[i]===p?1:b[i]===0?0:2;}s.push(a.join(''));}return s.sort()[0];}
function metadata(p){return {key:key(p.board,p.turn),tier:({1:'Foundation',3:'Intermediate',5:'Advanced'})[p.plies]};}
const valid=k=>typeof k==='string'&&k.length===25&&/^[012]+$/.test(k);
function decode(raw){try{if(typeof raw!=='string'||raw.length>1000000)return new Set();const d=JSON.parse(raw);if(d?.version!==1||!Array.isArray(d.solved))return new Set();return new Set(d.solved.filter(valid));}catch{return new Set();}}
function encode(solved){return JSON.stringify({version:1,solved:[...solved].sort()});}
function open(storage){let solved=new Set(),persistent=true;try{solved=decode(storage.getItem(STORAGE_KEY));}catch{persistent=false;}return {has:k=>solved.has(k),count:catalog=>catalog.filter(p=>solved.has(p.key)).length,mark(k){if(!valid(k))throw Error('Invalid puzzle key');solved.add(k);try{for(const x of decode(storage.getItem(STORAGE_KEY)))solved.add(x);storage.setItem(STORAGE_KEY,encode(solved));persistent=true;}catch{persistent=false;}},get persistent(){return persistent;}};}
const api={key,metadata,decode,encode,open,STORAGE_KEY};if(typeof module==='object'&&module.exports)module.exports=api;else root.QuixoAcademy=api;
})(globalThis);
