const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data=JSON.parse(bytes),raw=data.names.map(n=>data.full[n]);
const base=1577836800,windows=[[6,8,58,98,1],[1,2,31,52,5]];
function deckFor(seed){
  const s=new Uint32Array(426);s[0]=seed;
  for(let i=1;i<31;i++)s[i]=16807*s[i-1]%2147483647;
  for(let i=31;i<34;i++)s[i]=s[i-31];
  for(let i=34;i<426;i++)s[i]=s[i-31]+s[i-3];
  const deck=Array.from({length:83},(_,i)=>i);
  for(let i=82;i>0;i--){
    const j=(s[426-i]>>>1)%(i+1);[deck[i],deck[j]]=[deck[j],deck[i]];
  }
  return deck;
}
function tokens(row,deck){
  const pos=new Int16Array(83);
  deck.slice(1).forEach((v,i)=>pos[v]=i);
  let top=deck[0];
  return row.map(c=>{
    if(top===c)throw Error('unreachable card');
    const idx=pos[c];pos[top]=idx;top=c;return idx;
  });
}
function bound(trace,d,n=82){
  let next=new Uint8Array(n),cur=new Uint8Array(n);
  for(let i=trace.length-1;i>=0;i--){
    let plus=d,minus=(n-d)%n;
    for(let t=0;t<n;t++){
      cur[t]=t===trace[i]?1+next[t]:Math.max(next[t],next[plus],next[minus]);
      if(++plus===n)plus=0;if(++minus===n)minus=0;
    }
    [next,cur]=[cur,next];
  }
  return Math.max(...next);
}
function brute(trace,d,n){
  function search(i,p){
    if(i===trace.length)return 0;
    if(trace[i]===p)return 1+search(i+1,p);
    return Math.max(...[0,d,-d].map(step=>search(i+1,(n+p+step)%n)));
  }
  return Math.max(...Array.from({length:n},(_,p)=>search(0,p)));
}
for(let t=0;t<100;t++){
  const n=3+t%5,d=t%n,trace=deckFor(1000+t).slice(0,7).map(x=>x%n);
  if(brute(trace,d,n)!==bound(trace,d,n))throw Error('tiny oracle');
}
const decks=Array.from({length:1024},(_,i)=>deckFor(base+i));
const classes=deckFor(183914).filter(x=>x<82).map(v=>v%2);
function physical(rows,encode){
  return rows.map(row=>{
    let [top,...lower]=decks[179];
    return row.map(x=>{
      const h=encode?x:lower.indexOf(x);
      if(h<0)throw Error('illegal plant');
      const c=lower[h];lower[h]=top;top=c;
      const s=classes[h]?19:3;
      lower=lower.slice(-s).concat(lower.slice(0,-s));
      return encode?c:h;
    });
  });
}
function scan(rows,plant=false){
  let legal=0,maxA=0,maxB=0,sum=-1,winner=null,above=0,source=null;
  for(let i=0;i<decks.length;i++){
    const deck=decks[i];
    if(rows.some(r=>r[0]===deck[0]))continue;
    legal++;
    const q=rows.map(r=>tokens(r,deck));
    const traces=windows.map(([a,b,l,u,delta])=>
      Array.from({length:u-l},(_,j)=>(82+q[a][l+j-skip]-q[b][l+j+delta-skip])%82));
    for(let d=0;d<=41;d++){
      const [a,b]=traces.map(tr=>bound(tr,d));
      maxA=Math.max(maxA,a);maxB=Math.max(maxB,b);
      if(a+b>sum){sum=a+b;winner={seed:base+i,d,a,b};}
      if(a>=26 && b>=14)above++;
      if(plant && i===179 && d===16)source={a,b};
    }
  }
  if(plant && (source.a<26 || source.b<14))throw Error('false exclusion');
  return {legal,maxA,maxB,sum,winner,above,source};
}
let skip=0;
const records=[];
for(skip=0;skip<=1;skip++){
  const rows=raw.map(r=>r.slice(skip));
  const ranks=rows.map(row=>row.map(c=>c%37));
  for(const [a,b,l,u,delta] of windows)for(let i=l;i<u;i++)
    ranks[b][i+delta-skip]=(ranks[a][i-skip]+Number((i-l)%3===0))%37;
  const plant=physical(ranks,true);
  if(JSON.stringify(physical(plant,false))!==JSON.stringify(ranks))throw Error('plant replay');
  for(let variant=-2;variant<4;variant++){
    const rename=deckFor(1700000042+variant);
    const sample=variant===-2?plant:variant===-1?rows:rows.map(r=>r.map(c=>rename[c]));
    const result=scan(sample,variant===-2);
    records.push({skip,variant,...result});console.log(skip,variant,JSON.stringify(result));
  }
}
fs.writeFileSync(path.join(__dirname,'result.json'),JSON.stringify({base,windows,records,
  coordinates:'zero-based raw; all nine previously exposed',corpus_sha256:hash(bytes),
  code_sha256:hash(fs.readFileSync(__filename)),decks_sha256:hash(JSON.stringify(decks)),
  plant_key_sha256:hash(JSON.stringify([decks[179],classes,3,19]))},null,2)+'\n');
