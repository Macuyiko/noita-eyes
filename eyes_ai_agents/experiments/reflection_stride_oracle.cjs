const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {hash,raw,bits,all,mod,ordinary,matching,cut,decode,heads,plant,root,pt}=require('./reflection_stride.cjs');
const out={codeSHA256:hash(fs.readFileSync(__filename)),corpusSHA256:hash(raw),tests:[]};
for(const depth of [8,16,24,48,140]){
 const fits=[];
 for(let s=0;s<83;s++){
   const ds=bits.map(()=>all);
   for(let m=0;m<8;m++){
     let q=mod(m*s);
     for(let t=0;t<Math.min(depth,plant[m].length);t++){
       const sep=pt[m][t]===0;
       ds[plant[m][t]]&=sep?bits[q]:ordinary[t%2][q];
       if(sep)q=mod(q+(t%2?-1:1));
     }
   }
   if(ds.includes(0n))continue;
   const deck=matching(ds);if(!deck)continue;
   const forced=[];
   if(s===17){
     for(let i=0;i<83;i++){
       const alt=ds.slice();alt[deck[i]]&=~bits[i];
       if(!matching(alt))forced.push(i);
     }
   }
   const reserve=decode(plant[8],cut(deck,8*s),heads);
   fits.push({s,forced:forced.length,correctRoot:deck.filter((c,i)=>c===root[i]).length,correctReserve:reserve?.filter((x,i)=>x===pt[8][i]).length??null});
 }
 assert(fits.some(x=>x.s===17));
 console.log(depth,fits.length,fits.find(x=>x.s===17));
 out.tests.push({depth,fits});
}
fs.writeFileSync(path.join(__dirname,'reflection_stride_oracle.json'),JSON.stringify(out,null,2));
