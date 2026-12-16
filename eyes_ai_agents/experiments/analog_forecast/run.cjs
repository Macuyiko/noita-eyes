const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data=JSON.parse(bytes),raw=data.names.map(n=>data.full[n]);
function profile(row){
  const next=new Int16Array(83).fill(10000);
  const v=Array(row.length);
  for(let i=row.length-1;i>=0;i--){v[i]=next[row[i]]-i;next[row[i]]=i;}
  return v;
}
const cluster=[0,0,0,1,1,1,2,2,2];
function eligible(p,q,cross){return p!==q && (!cross || cluster[p]!==cluster[q]);}
function discover(rows,cross=false){
  const codes=rows.map(profile),events=[];
  for(let p=0;p<rows.length;p++)for(let t=4;t<rows[p].length;t++){
    let reps=2,len=0,best=[];
    for(let q=0;q<rows.length;q++)if(eligible(p,q,cross))for(let j=4;j<rows[q].length;j++){
      let k=0,r=0;
      for(;k<Math.min(t,j);k++){
        const a=codes[p][t-1-k],b=codes[q][j-1-k];
        if(a!==b && (a<=k || b<=k))break;
        if(a<=k)r++;
      }
      if(r<3 || r<reps || r===reps && k<len)continue;
      if(r>reps || k>len){reps=r;len=k;best=[];}
      best.push([q,j]);
    }
    if(best.length)events.push({p,t,reps,len,best});
  }
  return events;
}
function mix(v){v=Math.imul(v^(v>>>16),0x45d9f3b);v=Math.imul(v^(v>>>16),0x45d9f3b);return (v^(v>>>16))>>>0;}
function predict(rows,events,control=0,keep=false){
  const receipts=[];
  let correct=0,issued=0;
  for(const {p,t,reps,len,best} of events){
    const dest=rows[p],recency=[...new Set(dest.slice(t-len,t).reverse())];
    const guesses=new Set();
    for(const [q,j] of best){
      const donor=rows[q],lag=donor.slice(j-len,j).lastIndexOf(donor[j]);
      if(lag<0){guesses.add(-1);continue;}
      const guess=dest[t-len+lag];
      if(guess===donor[j]){guesses.add(-1);continue;}
      guesses.add(guess);
    }
    if(guesses.size!==1 || guesses.has(-1))continue;
    let guess=[...guesses][0];
    if(control){
      const ix=recency.indexOf(guess),lo=ix<5?1:ix<12?5:12;
      const hi=Math.min(ix<5?5:ix<12?12:83,recency.length);
      if(ix<lo)throw Error('unexpected immediate repeat');
      const [q,j]=best[0];
      guess=recency[lo+(ix-lo+mix(control*1000003+q*211+j))%(hi-lo)];
    }
    const hit=guess===dest[t];issued++;correct+=hit;
    if(keep)receipts.push({p,t,guess,actual:dest[t],hit,len,reps,best});
  }
  return {correct,issued,...(keep?{receipts}:{})};
}
const plant=raw.map(r=>r.slice());
plant[8]=plant[0].map(v=>(v+17)%83);
const calibration=predict(plant,discover(plant),0,true);
if(calibration.receipts.filter(e=>e.p===8&&e.hit&&e.best.some(([q,j])=>q===0&&j===e.t)).length<20)
  throw Error('planted sequence failed');
const outcomes=[];
for(const reverse of [false,true]){
  const rows=raw.map(r=>reverse?r.slice().reverse():r);
  const events=discover(rows),observed=predict(rows,events,0,true);
  const controls=Array.from({length:127},(_,i)=>predict(rows,events,i+1));
  for(const e of observed.receipts){
    e.raw=reverse?rows[e.p].length-1-e.t:e.t;
    e.rawDonors=e.best.map(([q,j])=>[data.names[q],reverse?rows[q].length-1-j:j]);
  }
  outcomes.push({reverse,eligible:events.length,observed,controls});
  console.log(reverse,events.length,observed.correct,observed.issued,
    [Math.min(...controls.map(c=>c.correct)),Math.max(...controls.map(c=>c.correct))],
    observed.receipts.filter(e=>e.hit).map(e=>[data.names[e.p],e.raw,e.rawDonors]));
}
function bilateral(rows,cross=false){
  const events=[];
  for(let p=0;p<rows.length;p++)for(let t=1;t+1<rows[p].length;t++){
    let best=[],score=-1;
    const left=new Int32Array(83),right=new Int32Array(83),stampA=new Uint32Array(83),
      stampB=new Uint32Array(83);
    let nonce=0;
    for(let q=0;q<rows.length;q++)if(eligible(p,q,cross))for(let j=1;j+1<rows[q].length;j++){
      nonce++;
      let repeats=0, radius=0,confirmed=0;
      const bound=Math.min(t,j,rows[p].length-1-t,rows[q].length-1-j);
      outer:for(let d=1;d<=bound;d++){
        for(const side of [-d,d]){
          const x=rows[q][j+side],y=rows[p][t+side];
          if(stampA[x]===nonce){
            if(left[x]!==y)break outer;
            repeats++;
          }else{
            if(stampB[y]===nonce)break outer;
            stampA[x]=nonce;stampB[y]=nonce;left[x]=y;right[y]=x;
          }
        }
        radius=d;confirmed=repeats;
      }
      if(confirmed<3)continue;
      const s=confirmed*1000+radius;
      if(s>score){best=[];score=s;}
      if(s===score)best.push({q,j,radius,confirmed});
    }
    const guesses=new Set();
    for(const {q,j,radius} of best){
      let value=-1;
      for(let d=-radius;d<=radius;d++)if(d && rows[q][j+d]===rows[q][j]){
        value=rows[p][t+d];break;
      }
      guesses.add(value===rows[q][j]?-1:value);
    }
    if(guesses.size===1 && !guesses.has(-1))events.push({p,t,best,
      guess:[...guesses][0],actual:rows[p][t],hit:guesses.has(rows[p][t])});
  }
  return events;
}
const holes=bilateral(raw);
// Withhold the center independently for each recorded winner; verify the map
// using a direct two-sided bijection on only its completed radius.
for(const e of holes)for(const {q,j,radius} of e.best){
  const m=new Map(),inv=new Map();
  for(let d=-radius;d<=radius;d++)if(d){
    const x=raw[q][j+d],y=raw[e.p][e.t+d];
    if((m.has(x)&&m.get(x)!==y)||(inv.has(y)&&inv.get(y)!==x))throw Error('masked map');
    m.set(x,y);inv.set(y,x);
  }
  if(m.get(raw[q][j])!==e.guess)throw Error('masked prediction');
}
console.log('masked',holes.length,holes.filter(e=>e.hit).length);
const cross={};
for(const rev of [false,true]){
  const rows=raw.map(r=>rev?r.slice().reverse():r);
  cross[rev?'backward':'forward']=predict(rows,discover(rows,true),0,true);
}
cross.holes=bilateral(raw,true);
console.log('outside cluster',cross.forward.correct,cross.forward.issued,cross.backward.correct,
  cross.backward.issued,cross.holes.filter(e=>e.hit).length,cross.holes.length);
fs.writeFileSync(path.join(__dirname,'result.json'),JSON.stringify({outcomes,holes,cross,
  calibration:calibration.receipts.filter(e=>e.p===8&&e.hit).length,
  coordinates:'raw zero-based; all nine panels previously inspected; predictor sees only context on target',
  corpus_sha256:hash(bytes),code_sha256:hash(fs.readFileSync(__filename))},null,2)+'\n');
