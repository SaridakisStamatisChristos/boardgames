/* Compact, monotonic clear tracking; one storage key per rule/collection. */
(function(root){
function makeProgress(){
 const N=408390,bytes=Math.ceil(N/8);
 function index(id){
  if(typeof id!=="string")return -1;
  let m=/^CA-(\d{4,5})$/.exec(id);
  if(m){let n=Number(m[1]);return n>=1&&n<=28000?n-1:-1;}
  m=/^4-(\d{6})$/.exec(id);
  if(m){let n=Number(m[1]);return n>=1&&n<=380390?27999+n:-1;}
  return -1;
 }
 function create(){
  const data=new Uint8Array(bytes);let atlas=0,census=0;
  function addIndex(i){if(i<0||i>=N)return false;const mask=1<<(i%8),byte=i>>3;if(data[byte]&mask)return false;data[byte]|=mask;if(i<28000)atlas++;else census++;return true;}
  return {
   add:id=>addIndex(index(id)),
   has:id=>{const i=index(id);return i>=0&&!!(data[i>>3]&(1<<(i%8)));},
   count:lib=>lib==="atlas"?atlas:census,
   encode:()=>Array.from(data,x=>x.toString(16).padStart(2,"0")).join(""),
   merge:s=>{if(typeof s!=="string"||s.length!==bytes*2||!/^[0-9a-f]+$/.test(s))return false;
     let changed=false;
     for(let j=0;j<bytes;j++){const v=parseInt(s.slice(j*2,j*2+2),16)&~data[j];if(v)for(let k=0;k<8;k++)if(v&(1<<k))changed=addIndex(j*8+k)||changed;}
     return changed;
   }
  };
 }
 return {create,index};
}
const P=makeProgress();if(typeof module==="object"&&module.exports)module.exports=P;else root.CaptureProgress=P;
})(globalThis);
