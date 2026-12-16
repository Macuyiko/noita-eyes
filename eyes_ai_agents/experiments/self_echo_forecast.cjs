const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
const src = fs.readFileSync(path.join(__dirname,'../data/corpus.json'));
const corpus = JSON.parse(src);
const rows = corpus.names.map(n=>corpus.full[n].slice(1));

function episodes(row) {
  const events=[];
  for(let t=8;t<row.length;t++) {
    let best=-1,guess=-1,anchor;
    for(let p=8;p<t;p++) {
      const pairs=new Map(),inverse=new Map();
      let repeats=0,different=0,length=0;
      for(let d=1;d<=Math.min(32,p);d++) {
        const a=row[p-d],b=row[t-d];
        if((pairs.has(a)&&pairs.get(a)!==b)||(inverse.has(b)&&inverse.get(b)!==a))break;
        if(pairs.has(a))repeats++;
        pairs.set(a,b);inverse.set(b,a);
        different+=Number(a!==b);
        length=d;
      }
      if(length<8||repeats<3||2*different<length||!pairs.has(row[p]))continue;
      const score=33*repeats+length,v=pairs.get(row[p]);
      if(score>best) {
        best=score;guess=v;anchor={p,length,repeats,pairs};
      } else if(score===best && guess!==v)guess=-2;
    }
    if(guess<0)continue;
    const {p,length,repeats,pairs}=anchor;
    const predictions=[];
    for(let d=0;d<16 && t+d<row.length;d++) {
      const donor=p+d<t?row[p+d]:predictions[p+d-t];
      predictions.push(pairs.get(donor)??null);
    }
    // Only now inspect the outcomes. Coordinates in the report include raw0.
    const calls=predictions.flatMap((v,d)=>v===null?[]:[{raw:t+d+1,guess:v,actual:row[t+d],recursive:p+d>=t}]);
    events.push({start:t+1,donor:p+1,length,repeats,calls});
    t+=15;
  }
  return events;
}
function summarize(results) {
  const calls=results.flatMap(e=>e.calls);
  return {episodes:results.length,calls:calls.length,hits:calls.filter(c=>c.guess===c.actual).length};
}
function* orders(prefix,left) {
  if(!left.length)yield prefix;
  for(const x of left)yield*orders([...prefix,x],left.filter(y=>y!==x));
}
const localKey=Array.from({length:83},(_,i)=>(i+13)%83);
const seedWord=[0,1,2,0,1,2,1,0];
const shortKey=localKey.map((_,i)=>i<3?(i+1)%3:i);
const longOrbit=seedWord.slice();
for(let i=8;i<128;i++)longOrbit.push(localKey[longOrbit[i-8]]);
const periodic=seedWord.slice();
for(let i=8;i<128;i++)periodic.push(shortKey[periodic[i-8]]);
const planted=episodes(periodic);
assert(planted.some(e=>e.start-e.donor===8 && e.calls.some(c=>c.recursive && c.guess===c.actual)));
const displaced=rows[0].slice(0,40);
const copy=[...displaced,...rows[0].slice(40,52),...displaced.map(x=>localKey[x])];
assert(episodes(copy).some(e=>e.start-e.donor===52 && e.calls.some(c=>c.guess===c.actual)));
const actual=rows.map(episodes);
const controls=[];
for(const order of orders([],[0,1,2,3,4,5])) {
  if(order.every((x,i)=>x===i))continue;
  const frame=rows.map(r=>order.flatMap(k=>r.slice(k*16,(k+1)*16)).concat(r.slice(96)));
  if(frame.some(r=>r.some((v,i)=>i>0&&r[i-1]===v)))continue;
  controls.push({order,...summarize(frame.flatMap(episodes))});
}
console.log(JSON.stringify({actual,summary:summarize(actual.flat()),controls,plant:{longOrbit:summarize(episodes(longOrbit)),shortKey:hash(Buffer.from(shortKey)),key:hash(Buffer.from(localKey)),periodic:summarize(planted),displaced:summarize(episodes(copy))},
 frame:'Zero-based header-inclusive outputs, full bodies; within-panel past-only 16-cell disjoint forecasts. Shared reorder of first six 16-cell blocks, raw97:end untouched; previously exposed.',
 input:hash(src),code:hash(fs.readFileSync(__filename))}));
