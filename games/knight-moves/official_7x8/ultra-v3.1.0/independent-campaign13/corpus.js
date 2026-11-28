const E=require('../ultra'),L=require('../lab'),fs=require('fs');
// Fresh deterministic corpus: reachable walks and arbitrary valid occupancies, both turns/geometries.
let rng=L.rng(783620114),out=[];
for(let i=0;i<3000;i++){
 let g=i%2?'straight':'queen',turn=(i>>1)%2,s=E.initial(g,turn);
 if(i<1500){for(let j=0,n=Math.floor(rng()*75);j<n&&!E.outcome(s);j++){let m=E.legal(s);s=E.apply(s,m[Math.floor(rng()*m.length)]);}}
 else{let a=Array.from({length:56},(_,i)=>i);for(let j=55;j>0;j--){let k=Math.floor(rng()*(j+1));[a[j],a[k]]=[a[k],a[j]];}try{s=E.state([a.slice(0,5),a.slice(5,10)],[a[0],a[5]],turn,g);}catch{continue;}}
 let o=E.outcome(s),r={s,js:E.reference.legal(s),forge:E.fastLegal(s),native:E.nativeLegal(s),eval:E.reference.evaluate(s),nativeEval:E.nativeEval(s),outcome:o};
 if(!o&&i%25===0){let depth=i%250===0?3:2,opts={depth,ms:10000};r.searches={classic:E.reference.search(s,opts),forge:E.forge.search(s,opts),native:E.nativeSearch(s,opts)};r.requestedDepth=depth;}
 out.push(r);
}
fs.writeFileSync('independent-campaign13/corpus.json',JSON.stringify(out));console.log('positions',out.length,'sampled search positions',out.filter(x=>x.searches).length);
