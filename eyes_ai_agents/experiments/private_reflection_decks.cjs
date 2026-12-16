const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const raw=fs.readFileSync(path.join(__dirname,'../data/corpus.json')),rows=JSON.parse(raw).full;
const N=83,mod=x=>(x%N+N)%N,bit=Array.from({length:N},(_,i)=>1n<<BigInt(i)),all=(1n<<83n)-1n;
const bitIndex=new Map(bit.map((b,i)=>[b,i]));
function matching(domains){
  const used=new Int16Array(N).fill(-1),order=domains.map((d,c)=>[c,d.toString(2).replaceAll('0','').length]).sort((a,b)=>a[1]-b[1]);
  for(const [c] of order){
    let seen=0n;
    function augment(i){
      let options=domains[i]&~seen;
      while(options){
        const b=options&-options;options-=b;
        if(seen&b)continue;
        seen|=b;const h=bitIndex.get(b),prev=used[h];
        if(prev===-1||augment(prev)){used[h]=i;return true;}
      }
      return false;
    }
    if(!augment(c))return null;
  }
  return Array.from(used);
}
function decode(row,deck,heads){
  let d=deck.slice();
  const inputs=[];
  for(const c of row){
    const p=d.indexOf(c);
    if(p!==0&&!heads.includes(p))return null;
    inputs.push(p);
    d=d.map((_,x)=>d[mod((p===0?1:0)-x)]);
  }
  return inputs;
}
function solve(row,heads,cap,triggerFirst=false){
 const symbols=[...new Set(row)],idx=new Map(symbols.map((c,i)=>[c,i])),stream=row.map(c=>idx.get(c));
 const domains=symbols.map(()=>all),witness=[],reads=[];
 const ordinary=[1,-1].map(sign=>Array.from({length:N},(_,q)=>heads.reduce((m,p)=>m|bit[mod(q+sign*p)],0n)));
 let nodes=0,furthest=0;
 function visit(t,q,assigned){
   if(++nodes>cap)return null;
   furthest=Math.max(furthest,t);
   if(t===row.length){
     const perm=matching(domains);if(!perm)return false;
     const missing=bit.map((_,i)=>i).filter(v=>!idx.has(v));
     witness.push(...perm.map(i=>i<0?missing.pop():symbols[i]));
     const result=decode(row,witness,heads);assert(result);reads.push(...result);
     return true;
   }
   const i=stream[t],old=domains[i],sign=t%2?-1:1;
   for(const trigger of (triggerFirst?[1,0]:[0,1])){
     const possible=old&(trigger?bit[q]:ordinary[t%2][q]);
     if(!possible)continue;
     const single=(possible&(possible-1n))===0n;
     if(single && possible!==old && (possible&assigned))continue;
     const locked=assigned|(single?possible:0n);
     if(!single && !(possible&~locked))continue;
     domains[i]=possible;
     const ok=visit(t+1,mod(q+sign*trigger),locked);
     if(ok!==false)return ok;
     domains[i]=old;
   }
   return false;
 }
 const status=visit(0,0,0n);
 return {status:status===null?'capped':status?'witness':'excluded',nodes,furthest,...(status?{deck:witness,reads}:{} )};
}
let rng=1476;
function rand(n){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return Math.floor(rng*n/2**32);}
function plant(heads,n){
 let deck=Array.from({length:N},(_,i)=>i);
 for(let i=N-1;i>0;i--){const j=rand(i+1);[deck[i],deck[j]]=[deck[j],deck[i]];}
 const root=deck.slice(),pt=[],row=[];
 for(let t=0;t<n;t++){
   const h=rand(6)?heads[rand(heads.length)]:0;
   pt.push(h);row.push(deck[h]);
   deck=deck.map((_,x)=>deck[mod(Number(h===0)-x)]);
 }
 assert.deepEqual(decode(row,root,heads),pt);
 return {row,keyHash:hash(JSON.stringify([root,pt]))};
}
module.exports={hash,raw,rows,solve,plant,decode};
if(require.main===module){
const out={corpusSHA256:hash(raw),codeSHA256:hash(fs.readFileSync(__filename)),frame:'full raw [0,n)',cap:300000,layouts:{}};
for(const layout of ['contiguous','alternating']){
 const heads=Array.from({length:41},(_,j)=>j+1).map(k=>mod(k===1||layout==='alternating'&&k%2===1?-k:k));
 assert(heads.every(h=>!heads.includes(mod(-h))) && !heads.includes(1));
 const generated=plant(heads,99);
 const tests={plant:solve(generated.row,heads,out.cap)};
 tests.plant.keyHash=generated.keyHash;
 for(const [n,row] of Object.entries(rows))tests[n]=solve(row,heads,out.cap);
 console.log(layout,Object.fromEntries(Object.entries(tests).map(([k,v])=>[k,[v.status,v.nodes,v.furthest]])));
 out.layouts[layout]={heads,tests};
}
fs.writeFileSync(path.join(__dirname,'private_reflection_decks.json'),JSON.stringify(out));
}
