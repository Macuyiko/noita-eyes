const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const doc=JSON.parse(bytes),raw=doc.names.map(n=>doc.full[n]);
const base=1577836800,windows=[[2,2,40,71,35],[1,2,30,57,5],[6,8,58,90,1],[6,7,69,102,3]];
function deck(seed){
  const s=new Uint32Array(426);
  s[0]=seed;
  for(let i=1;i<31;i++)s[i]=16807*s[i-1]%2147483647;
  for(let i=31;i<34;i++)s[i]=s[i-31];
  for(let i=34;i<426;i++)s[i]=s[i-31]+s[i-3];
  const p=Array.from({length:83},(_,i)=>i);
  for(let i=82;i>0;i--){const j=(s[426-i]>>>1)%(i+1);[p[i],p[j]]=[p[j],p[i]];}
  return p;
}
const decks=Array.from({length:4096},(_,i)=>deck(base+i));
function physical(input,p,encrypt){
  return input.map(row=>{
    let [top,...lower]=p;
    return row.map(x=>{
      const h=encrypt?x:lower.indexOf(x);
      if(h<0)throw Error('illegal card');
      const c=lower[h];lower[h]=top;top=c;
      const next=[],inside=(h%3===1)?1:0;
      for(let i=0;i<82;i++)next[2*(i%41)+(Number(i>=41)^inside)]=lower[i];
      lower=next;return encrypt?c:h;
    });
  });
}
function tokens(row,p){
  const idx=new Uint8Array(83);
  for(let j=1;j<83;j++)idx[p[j]]=j-1;
  let top=p[0];
  return row.map(c=>{if(c===top)throw Error('illegal');const h=idx[c];idx[top]=h;top=c;return h;});
}
function compatible(x,y,mirror){
  const f=new Int16Array(82).fill(-1),back=new Int16Array(82).fill(-1);
  function add(a,b){
    if((f[a]>=0 && f[a]!==b)||(back[b]>=0 && back[b]!==a))return false;
    f[a]=b;back[b]=a;return true;
  }
  for(let i=0;i<x.length;i++){
    if(!add(x[i],y[i]) || (mirror && !add(81-x[i],81-y[i])))return false;
  }
  return true;
}
function requiredBreaks(x,y){
  // Earliest incompatible interval. Every segmentation must discard a cell
  // in it; discarding the final cell leaves the shortest remaining suffix.
  const f=new Int16Array(82).fill(-1),g=new Int16Array(82).fill(-1);
  let breaks=0;
  for(let i=0;i<x.length;i++){
    const a=x[i],b=y[i];
    if((f[a]>=0&&f[a]!==b)||(g[b]>=0&&g[b]!==a)){
      breaks++;f.fill(-1);g.fill(-1);
    }else{f[a]=b;f[81-a]=81-b;g[b]=a;g[81-b]=81-a;}
  }
  return breaks;
}
function scan(rows,skip){
  const legal=[],hist=Array(16).fill(0),loose=Array(16).fill(0),weak=Array(16).fill(0);
  let sourceBreaks=null;
  const finalists=[];
  for(let i=0;i<decks.length;i++){
    const p=decks[i];
    if(rows.some(r=>r[0]===p[0]))continue;
    const q=rows.map(r=>tokens(r,p));let mask=0,free=0,soft=0;const cuts=[];
    windows.forEach(([a,b,l,u,d],k)=>{
      const x=q[a].slice(l-skip,u-skip),y=q[b].slice(l+d-skip,u+d-skip);
      if(compatible(x,y,false))free|=1<<k;
      if(compatible(x,y,true))mask|=1<<k;
      const n=requiredBreaks(x,y);cuts.push(n);
      if((n===0)!==Boolean(mask&(1<<k)))throw Error('cut calibration');
      if(n<=1)soft|=1<<k;
    });
    if((mask&free)!==mask)throw Error('invalid relaxation');
    hist[mask]++;loose[free]++;weak[soft]++;legal.push([i,mask]);
    if(i===179)sourceBreaks=cuts;
    if(cuts.filter(v=>v<=1).length>=3)finalists.push({seed:base+i,cuts});
  }
  const counts=h=>windows.map((_,j)=>h.reduce((s,n,i)=>s+((i>>j)&1)*n,0));
  return {legal:legal.length,individual:counts(hist),unrestricted:counts(loose),hist,loose,
    weak,weakIndividual:counts(weak),sourceBreaks,finalists,source:legal.find(([i])=>i===179)?.[1]};
}
function plant(skip,dirty){
  const heads=raw.map(r=>r.slice(skip).map(c=>c%37));
  // Tie all four advertised input words, including overlaps, by union of positions.
  const parents=new Map();
  function find(k){if(!parents.has(k))parents.set(k,k);while(parents.get(k)!==k)k=parents.get(k);return k;}
  for(const [a,b,l,u,d] of windows)for(let t=l;t<u;t++){
    parents.set(find(256*b+t+d-skip),find(256*a+t-skip));
  }
  const input=heads.map((r,a)=>r.map((_,t)=>{const k=find(256*a+t);return heads[k>>8][k%256];}));
  if(dirty)for(const [p,t] of [[2,90],[2,35],[8,80],[7,90]])
    input[p][t-skip]=(input[p][t-skip]+1)%37;
  for(const [a,b,l,u,d] of windows){
    let mismatches=0;
    for(let i=l;i<u;i++)mismatches+=Number(input[a][i-skip]!==input[b][i+d-skip]);
    if(mismatches!==Number(dirty))throw Error('plant word');
  }
  const ct=physical(input,decks[179],true);
  if(JSON.stringify(physical(ct,decks[179],false))!==JSON.stringify(input))throw Error('physical');
  return ct;
}
// Independent exhaustive completion for signed pair permutations on six slots.
function oracleTest(){
  const perms=[];
  for(const a of [0,1,2])for(const b of [0,1,2])if(a!==b)for(let s=0;s<8;s++){
    const p=[];[a,b,3-a-b].forEach((v,i)=>{p[i]=s>>i&1?81-v:v;p[81-i]=81-p[i];});perms.push(p);
  }
  const nodes=[0,1,2,79,80,81];
  for(let seed=0;seed<200;seed++){
    const r=deck(1100+seed),n=1+seed%6;
    const x=r.slice(0,n).map(c=>nodes[c%6]),y=r.slice(7,7+n).map(c=>nodes[c%6]);
    if(compatible(x,y,true)!==perms.some(p=>x.every((c,i)=>p[c]===y[i])))throw Error('oracle');
    let best=n;
    for(let mask=0;mask<(1<<n);mask++){
      let count=0,start=0,ok=true;
      for(let t=0;t<=n;t++)if(t===n||(mask&(1<<t))){
        ok=ok&&perms.some(p=>x.slice(start,t).every((c,i)=>p[c]===y[start+i]));
        count+=Number(t<n);start=t+1;
      }
      if(ok)best=Math.min(best,count);
    }
    if(requiredBreaks(x,y)!==best)throw Error('break oracle');
  }
}
oracleTest();
const cases=[];
for(let skip=0;skip<=1;skip++){
  const r=raw.map(row=>row.slice(skip));
  for(let j=-3;j<4;j++){
    const rename=deck(1700000042+j);
    const v=scan(j<=-2?plant(skip,j===-3):j===-1?r:r.map(row=>row.map(c=>rename[c])),skip);
    if(j===-2 && v.source!==15)throw Error('plant');
    cases.push({skip,j,...v});
    if(j===-3 && Math.max(...v.sourceBreaks)>1)throw Error('dirty plant');
    console.log(skip,j,v.legal,v.individual,v.hist[15],v.weakIndividual,v.weak[15],v.sourceBreaks);
  }
}
fs.writeFileSync(path.join(__dirname,'result.json'),JSON.stringify({cases,windows,base,
  coordinates:'zero-based raw; intervals omit entry; full previously exposed panels',
  corpus_sha256:hash(bytes),code_sha256:hash(fs.readFileSync(__filename)),decks_sha256:hash(JSON.stringify(decks))},null,2)+'\n');
