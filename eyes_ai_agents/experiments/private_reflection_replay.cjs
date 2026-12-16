const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {hash,rows,solve}=require('./private_reflection_decks.cjs');
const fit=JSON.parse(fs.readFileSync(path.join(__dirname,'private_reflection_layouts.json')));
const selected=fit.fits.find(x=>x.reserve);
const result={selected:selected.seed,firstEightLayouts:fit.fits.filter(x=>x.score===8).length,layoutSHA256:hash(JSON.stringify(selected.heads)),codeSHA256:hash(fs.readFileSync(__filename)),panels:{}};
for(const [n,row] of Object.entries(rows)){
 const w=n==='E5'?selected.reserve:selected.extended[n];
 assert(w.status==='witness'&&new Set(w.deck).size===83);
 // Independent forward replay, moving old cards to new positions.
 let d=w.deck.slice();
 const enc=[];
 for(const h of w.reads){
   assert(h===0 || selected.heads.includes(h));
   enc.push(d[h]);const next=[];
   for(let p=0;p<83;p++)next[((h===0?1:0)-p+83)%83]=d[p];
   d=next;
 }
 assert.deepEqual(enc,row);
 const alt=solve(row.slice().reverse(),selected.heads,8000000);
 const second=solve(row,selected.heads,8000000,true);
 const changed=second.status==='witness'?second.reads.flatMap((h,t)=>(h===0)!==(w.reads[t]===0)?[t]:[]):null;
 result.panels[n]={secondStatus:second.status,alternative:second,changedSeparatorPositions:changed,cells:enc.length,separators:w.reads.filter(x=>x===0).length,deckSHA256:hash(JSON.stringify(w.deck)),reversed:alt.status};
}
console.log(JSON.stringify(result,null,2));
