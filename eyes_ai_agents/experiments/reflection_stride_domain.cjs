const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {hash,raw,heads,bits,all,mod,ordinary,matching,cut,decode,actual,plant,root,pt}=require('./reflection_stride.cjs');
function solve(rs,stride,cap){
 let nodes=0;
 const shifts=rs.map((_,m)=>mod(m*stride));
 function search(ds){
   if(++nodes>cap)return undefined;
   for(let changed=true;changed;){
     changed=false;
     let singles=0n;
     for(const d of ds){
       if(!d)return null;
       if((d&(d-1n))===0n){if(singles&d)return null;singles|=d;}
     }
     for(let c=0;c<83;c++)if(ds[c]&(ds[c]-1n)){
       const v=ds[c]&~singles;if(!v)return null;
       if(ds[c]!==v){ds[c]=v;changed=true;}
     }
     for(let m=0;m<rs.length;m++){
       const row=rs[m],positions=[[shifts[m]]];
       for(let t=0;t<row.length;t++){
         const available=ds[row[t]],next=new Set();
         for(const q of positions[t]){
           if(available&ordinary[t%2][q])next.add(q);
           if(available&bits[q])next.add(mod(q+(t%2?-1:1)));
         }
         if(!next.size)return null;
         positions.push([...next]);
       }
       let after=new Set(positions.at(-1));
       for(let t=row.length-1;t>=0;t--){
         const c=row[t];let support=0n;const before=new Set();
         for(const q of positions[t]){
           let ranks=0n;
           if(after.has(q))ranks|=ordinary[t%2][q];
           if(after.has(mod(q+(t%2?-1:1))))ranks|=bits[q];
           const allowed=ds[c]&ranks;
           if(allowed){support|=allowed;before.add(q);}
         }
         if(!support)return null;
         if(support!==ds[c]){ds[c]=support;changed=true;}
         after=before;
       }
     }
   }
   const deck=matching(ds);if(!deck)return null;
   const bad=rs.map((r,i)=>!decode(r,cut(deck,shifts[i]),heads));
   if(!bad.some(Boolean))return deck;
   const relevant=new Set(rs.flatMap((r,i)=>bad[i]?r:[]));
   const candidates=[...relevant].filter(c=>ds[c]&(ds[c]-1n));
   candidates.sort((a,b)=>ds[a].toString(2).replaceAll('0','').length-ds[b].toString(2).replaceAll('0','').length);
   assert(candidates.length);
   const c=candidates[0];
   for(let opts=ds[c];opts;){
     const b=opts&-opts;opts-=b;
     const child=ds.slice();child[c]=b;
     const result=search(child);if(result!==null)return result;
   }
   return null;
 }
 const deck=search(bits.map(()=>all));
 return {status:deck===null?'excluded':deck===undefined?'capped':'fit',nodes,deck};
}
module.exports={solve};
if(require.main===module){
const prior=JSON.parse(fs.readFileSync(path.join(__dirname,'reflection_stride.json')));
const out={codeSHA256:hash(fs.readFileSync(__filename)),corpusSHA256:hash(raw),tests:{}};
for(const [name,rs,strides] of [['raw0',actual,prior.runs.raw0.at(-1).capped],['plant',plant,[17]]]){
 out.tests[name]=[];
 for(const stride of strides){
   const r=solve(rs.slice(0,8),stride,100000);
   if(r.deck){
     r.reserve=decode(rs[8],cut(r.deck,stride*8),heads);
     if(name==='plant'){
       r.correctRoot=r.deck.filter((c,i)=>c===root[i]).length;
       r.correctReserve=r.reserve?.filter((h,i)=>h===pt[8][i]).length;
     }
   }
   console.log(name,stride,r.status,r.nodes,r.correctRoot,r.correctReserve);
   out.tests[name].push({stride,...r});
 }
}
fs.writeFileSync(path.join(__dirname,'reflection_stride_domain.json'),JSON.stringify(out,null,2));
}
