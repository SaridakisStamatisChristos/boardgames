const fs=require('fs'),R=require('./research');
// precommitted paired openings, disjoint seed reservations, one process, fixed 250 ms budget
const specs=[['selective','tactical',6,193001],['selective','native',6,220001],['tactical','native',6,247001]];
for(const [a,b,pairs,seed] of specs){const r=R.duel(a,b,{pairs,seed,depth:16,ms:250,timed:true,plies:100,retainGames:true});fs.writeFileSync(`evidence/campaign13/duel-${a}-${b}.json`,JSON.stringify(r));console.log(a,b,r.wins,r.losses,r.draws,r.capped);}
