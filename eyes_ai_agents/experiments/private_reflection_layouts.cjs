const fs=require('node:fs'),path=require('node:path');
const {hash,raw,rows,solve}=require('./private_reflection_decks.cjs');
const names=Object.keys(rows).filter(n=>n!=='E5'),out={fits:[],corpusSHA256:hash(raw),codeSHA256:hash(fs.readFileSync(__filename)),solverSHA256:hash(fs.readFileSync(path.join(__dirname,'private_reflection_decks.cjs'))),training:names,reserve:'E5, retrospective'};
for(let seed=0;seed<64;seed++){
 const heads=Array.from({length:41},(_,j)=>{
   const k=j+1,negative=k===1||parseInt(hash('mirror-layout-'+seed+'/'+k).slice(0,2),16)<128;
   return negative?83-k:k;
 });
 const tests={};
 for(const n of names)tests[n]=solve(rows[n],heads,200000);
 const score=names.filter(n=>tests[n].status==='witness').length;
 out.fits.push({seed,heads,score,tests});
}
const ranked=out.fits.slice().sort((a,b)=>b.score-a.score||a.seed-b.seed);
console.log('top',ranked.slice(0,8).map(x=>[x.seed,x.score]));
for(const fit of ranked.slice(0,4)){
 fit.extended={};
 for(const n of names){
   const old=fit.tests[n];
   fit.extended[n]=old.status==='capped'?solve(rows[n],fit.heads,8000000):old;
 }
 fit.extendedScore=names.filter(n=>fit.extended[n].status==='witness').length;
 console.log('extended',fit.seed,fit.extendedScore,Object.entries(fit.extended).filter(([n,v])=>v.status!=='witness').map(([n,v])=>[n,v.status]));
 if(fit.extendedScore===names.length){
    fit.reserve=solve(rows.E5,fit.heads,8000000);console.log('reserve',fit.reserve.status);break;
 }
}
fs.writeFileSync(path.join(__dirname,'private_reflection_layouts.json'),JSON.stringify(out));
