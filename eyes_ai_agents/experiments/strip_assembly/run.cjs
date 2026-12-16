const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data=JSON.parse(bytes),raw=data.names.map(n=>data.full[n]);
function random(seed){
  let s=seed;
  return n=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return Math.floor(s*n/4294967296);};
}
function shuffle(a,rand){
  for(let i=a.length-1;i>0;i--){const j=rand(i+1);[a[i],a[j]]=[a[j],a[i]];}
  return a;
}
function prev(row){
  const last=new Int32Array(83).fill(-10000);
  return row.map((c,i)=>{const d=i-last[c];last[c]=i;return d;});
}
function fits(a,i,b,j,n){
  for(let k=0;k<n;k++){
    const x=a[i+k],y=b[j+k];
    if(x!==y && (x<=k || y<=k))return false;
  }
  return true;
}
function explicitMap(a,b){
  const f=new Map(),used=new Set();
  for(let i=0;i<a.length;i++){
    if(f.has(a[i])){if(f.get(a[i])!==b[i])throw Error('inconsistent match');}
    else {if(used.has(b[i]))throw Error('noninjective');f.set(a[i],b[i]);used.add(b[i]);}
  }
  const free=Array.from({length:83},(_,i)=>i).filter(c=>!used.has(c));
  for(let i=0;i<83;i++)if(!f.has(i))f.set(i,free.pop());
  return f;
}
function assemble(rows,mixed,detail=false,byRepeats=false){
  const d=mixed?2:1,variants=rows.flatMap(r=>mixed?[r,r.slice().reverse()]:[r]);
  const sig=variants.map(prev), count=variants.length, panel=i=>Math.floor(i/d);
  const repeatCounts=variants.map(row=>row.map((_,i)=>i+1-new Set(row.slice(0,i+1)).size));
  const overlap=sig.map((a,i)=>sig.map((b,j)=>{
    if(panel(i)===panel(j))return 0;
    for(let t=0;t+a.length<=b.length;t++)
      if(fits(a,0,b,t,a.length))throw Error('containment requires separate treatment');
    // A shorter prefix cannot have more repeated positions than a longer one.
    for(let n=Math.min(a.length,b.length)-1;n>0;n--)
      if(fits(a,a.length-n,b,0,n))return n;
    return 0;
  }));
  const masks=1<<rows.length,score=new Int32Array(masks*count).fill(-9999);
  const parent=new Int16Array(score.length).fill(-1);
  for(let i=0;i<count;i++)score[(1<<panel(i))*count+i]=0;
  for(let m=1;m<masks;m++)for(let i=0;i<count;i++){
    const value=score[m*count+i];if(value<0)continue;
    for(let j=0;j<count;j++){
      const bit=1<<panel(j);if(m&bit)continue;
      const size=overlap[i][j], repeats=size?repeatCounts[j][size-1]:0;
      const k=(m|bit)*count+j,candidate=value+(byRepeats?2048*repeats:0)+size;
      if(candidate>score[k]){score[k]=candidate;parent[k]=i;}
    }
  }
  let mask=masks-1,end=0;
  for(let j=1;j<count;j++)if(score[mask*count+j]>score[mask*count+end])end=j;
  const saving=score[mask*count+end];
  if(!detail)return byRepeats?Math.floor(saving/2048):saving;
  const order=[];
  while(end>=0){order.push(end);const old=end;end=parent[mask*count+end];mask^=1<<panel(old);}
  order.reverse();
  const tape=[],strips=[];
  for(let j=0;j<order.length;j++){
    const v=order[j],k=j?overlap[order[j-1]][v]:0,start=tape.length-k;
    const row=variants[v],map=explicitMap(row.slice(0,k),tape.slice(start));
    tape.push(...row.slice(k).map(x=>map.get(x)));
    strips.push({panel:data.names[panel(v)],reverse:mixed && !!(v%2),start,overlap:k,
      repeats:k-new Set(row.slice(0,k)).size});
    // Two-way direct replay, independent of the previous-occurrence matching code.
    const inverse=new Map(Array.from(map,([a,b])=>[b,a]));
    if(!row.every((x,i)=>inverse.get(tape[start+i])===x))throw Error('failed replay');
    strips.at(-1).key=Array.from({length:83},(_,i)=>map.get(i));
  }
  return {saving:saving%2048,repeats:strips.reduce((n,s)=>n+s.repeats,0),length:tape.length,strips,tape,key_sha256:hash(JSON.stringify(strips))};
}
const rng=random(1358001),original=Array.from({length:400},()=>rng(83));
const plant=Array.from({length:9},(_,i)=>{
  const p=shuffle(Array.from({length:83},(_,i)=>i),rng);
  const r=original.slice(40*i,40*i+80).map(c=>p[c]);return i%2?r.reverse():r;
});
const planted=assemble(plant,true,true);
if(planted.length!==400 || !planted.strips.slice(1).every(s=>s.overlap===40))
  throw Error('planted tape recovery');
const report=[];
for(const skip of [0,1]){
  const rows=raw.map(r=>r.slice(skip));
  for(const mixed of [false,true])for(const byRepeats of [false,true]){
    const target=assemble(rows,mixed,true,byRepeats),cuts=[],tails=[];
    for(let n=0;n<63;n++){
      const r=random(1358100+n);
      cuts.push(assemble(rows.map(x=>{const i=r(x.length);return x.slice(i).concat(x.slice(0,i));}),mixed,false,byRepeats));
      const p=shuffle(rows.map((_,i)=>i),r);
      tails.push(assemble(rows.map((x,i)=>x.slice(0,50-skip).concat(rows[p[i]].slice(50-skip))),mixed,false,byRepeats));
    }
    const score=byRepeats?target.repeats:target.saving;
    console.log(skip,mixed,byRepeats,target.length,score,
      [cuts,tails].map(a=>[Math.min(...a),Math.max(...a),a.filter(v=>v>=score).length]));
    report.push({skip,mixed,byRepeats,target,cuts,tails});
  }
}
fs.writeFileSync(path.join(__dirname,'result.json'),JSON.stringify({report,plant:planted,
  corpus_sha256:hash(bytes),code_sha256:hash(fs.readFileSync(__filename)),coordinates:'raw zero-based; cut before raw50; whole-panel reversal optional; all data previously exposed'},null,2)+'\n');
