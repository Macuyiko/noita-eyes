const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {rows,hash,raw,decode}=require('./private_reflection_decks.cjs');
const ref=JSON.parse(fs.readFileSync(path.join(__dirname,'private_reflection_layouts.json')));
const heads=ref.fits.find(x=>x.reserve).heads, N=83;
const mod=x=>(x%N+N)%N, bits=Array.from({length:N},(_,i)=>1n<<BigInt(i)), all=(1n<<83n)-1n;
const bitIndex=new Map(bits.map((b,i)=>[b,i]));
const ordinary=[1,-1].map(sign=>bits.map((_,q)=>heads.reduce((v,h)=>v|bits[mod(q+sign*h)],0n)));
function matching(ds){
 const perm=Array(N).fill(-1);
 for(let c=0;c<N;c++){
   let seen=0n;
   function add(c){
     let opts=ds[c]&~seen;
     while(opts){const b=opts&-opts;opts-=b;if(b&seen)continue;seen|=b;const p=bitIndex.get(b);
       if(perm[p]===-1||add(perm[p])){perm[p]=c;return true;}
     }return false;
   }
   if(!add(c))return null;
 }
 return perm;
}
const cut=(deck,shift)=>deck.map((_,i)=>deck[mod(i+shift)]);
function solve(rs,stride,depth,cap){
 const ds=Array(N).fill(all),ts=rs.map(()=>0),qs=rs.map((_,i)=>mod(i*stride));
 const lens=rs.map(r=>Math.min(depth,r.length));
 let nodes=0,deck=null;
 function visit(locked){
   if(++nodes>cap)return null;
   let choice=null;
   for(let m=0;m<rs.length;m++){
     const t=ts[m];if(t===lens[m])continue;
     const c=rs[m][t],old=ds[c],q=qs[m],free=(old&(old-1n))===0n?old:old&~locked;
     const o=free&ordinary[t%2][q],s=free&bits[q];
     if(!o&&!s)return false;
     const score=(o&&s?10000:0)+t;
     if(!choice||score<choice.score)choice={m,t,q,c,old,o,s,score};
   }
   if(!choice){deck=matching(ds);return deck!==null;}
   const {m,t,q,c,old,o,s}=choice;
   for(const [mask,next] of [[o,q],[s,mod(q+(t%2?-1:1))]]){
     if(!mask)continue;
     ds[c]=mask;ts[m]++;qs[m]=next;
     const res=visit((mask&(mask-1n))===0n?locked|mask:locked);
     if(res!==false)return res;
     ds[c]=old;ts[m]--;qs[m]=q;
   }return false;
 }
 const status=visit(0n);
 if(status)rs.forEach((r,i)=>assert(decode(r.slice(0,depth),cut(deck,i*stride),heads)));
 return {status:status===null?'capped':status?'fit':'excluded',nodes,deck};
}
let rng=1477;
function rand(n){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return Math.floor(rng*n/2**32);}
const root=bits.map((_,i)=>i);
for(let i=N-1;i>0;i--){const j=rand(i+1);[root[i],root[j]]=[root[j],root[i]];}
const actual=Object.values(rows),pt=[],plant=actual.map((r,m)=>{
 let d=cut(root,17*m);const word=[];pt.push(word);
 return r.map(()=>{const h=rand(7)?heads[rand(heads.length)]:0;word.push(h);
 const c=d[h];d=d.map((_,x)=>d[mod(Number(h===0)-x)]);return c;});
});
module.exports={hash,raw,heads,bits,all,mod,ordinary,matching,cut,decode,actual,plant,root,pt};
if(require.main===module){
const out={codeSHA256:hash(fs.readFileSync(__filename)),corpusSHA256:hash(raw),heads,order:Object.keys(rows),plantHash:hash(JSON.stringify([root,pt])),trueStride:17,runs:{}};
for(const [name,rs] of [['plant',plant],['raw0',actual],['raw1',actual.map(r=>r.slice(1))]]){
 const fit=rs.slice(0,8),runs=[],caps=[20000,100000,500000];
 let active=bits.map((_,i)=>i);
 for(const [stage,d] of [8,24,140].entries()){
   const next=[],record={depth:d,cap:caps[stage],excluded:[],capped:[],fit:[]};
   for(const s of active){
     const result=solve(fit,s,d,caps[stage]);record[result.status].push(s);
     if(result.status!=='excluded')next.push(s);
     if(result.status==='fit'&&d===140){
       const reserve=decode(rs[8],cut(result.deck,8*s),heads);
       (record.full??=[]).push({s,deck:result.deck,reserve,plantTrueHeads: name==='plant'&&JSON.stringify(reserve)===JSON.stringify(pt[8])});
     }
   }
   console.log(name,d,record.excluded.length,record.capped.length,record.fit.length);
   runs.push(record);active=next;if(!active.length)break;
 }
 out.runs[name]=runs;
 if(name==='plant')assert(active.includes(17));
}
fs.writeFileSync(path.join(__dirname,'reflection_stride.json'),JSON.stringify(out,null,2));
}
