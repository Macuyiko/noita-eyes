const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const src=fs.readFileSync(path.join(__dirname,'../data/corpus.json'));
const obj=JSON.parse(src),rows=obj.names.map(n=>obj.full[n].slice(1));
let state=1869;
function draw(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return Math.floor(state*n/4294967296);}
function perm(n){const p=Array.from({length:n},(_,i)=>i);for(let i=n-1;i>0;i--){let j=draw(i+1);[p[j],p[i]]=[p[i],p[j]];}return p;}
function predict(frame){
  const events=[];
  const from=new Uint8Array(83),to=new Uint8Array(83),seen=new Uint32Array(83),used=new Uint32Array(83);
  let stamp=0;
  for(let j=1;j<frame.length;j++)for(let t=8;t<frame[j].length;t++){
    let best=-1,guess=-1,record;
    for(let i=0;i<j;i++)for(let p=8;p<frame[i].length;p++){
      if(p===t)continue;
      stamp++;
      let repeats=0,different=0,length=0;
      const next=frame[i][p];
      for(let d=1;d<=Math.min(32,p,t);d++){
        let a=frame[i][p-d],b=frame[j][t-d];
        if((seen[a]===stamp && from[a]!==b)||(used[b]===stamp && to[b]!==a))break;
        if(seen[a]===stamp)repeats++;
        seen[a]=stamp;used[b]=stamp;from[a]=b;to[b]=a;
        different+=a!==b;length=d;
      }
      if(length<8||repeats<3||2*different<length||seen[next]!==stamp)continue;
      const score=33*repeats+length,v=from[next];
      if(score>best){best=score;guess=v;record={j,t:t+1,i,p:p+1,length,repeats,guess:v};}
      else if(score===best && guess!==v)guess=-2;
    }
    if(guess>=0)events.push({...record,actual:frame[j][t],hit:guess===frame[j][t]});
  }
  return events;
}
function freeze(frame,events){
  const until=frame.map(()=>0),episodes=[];
  for(const e of events){
    const t=e.t-1,p=e.p-1;
    if(t<until[e.j])continue;
    const map=new Map();
    for(let d=1;d<=e.length;d++)map.set(frame[e.i][p-d],frame[e.j][t-d]);
    const calls=[];
    for(let d=0;d<16 && p+d<frame[e.i].length && t+d<frame[e.j].length;d++){
      if(!map.has(frame[e.i][p+d]))continue;
      const prediction=map.get(frame[e.i][p+d]);
      calls.push({raw:t+d+1,guess:prediction,hit:prediction===frame[e.j][t+d]});
    }
    episodes.push({i:e.i,j:e.j,start:e.t,source:e.p,calls});
    until[e.j]=t+16;
  }
  return episodes;
}function blocks(order){
  return rows.map(row=>order.flatMap(k=>row.slice(k*16,(k+1)*16)).concat(row.slice(96)));
}
const controls=[],seenOrders=new Set();
for(let tries=0;tries<100000 && controls.length<32;tries++){
  const order=perm(6),id=order.join();
  if(id==='0,1,2,3,4,5'||seenOrders.has(id))continue;
  const frame=blocks(order);
  if(frame.some(row=>row.some((v,i)=>i>0&&row[i-1]===v)))continue;
  seenOrders.add(id);
  const pred=predict(frame);const calls=freeze(frame,pred).flatMap(e=>e.calls);controls.push({order,n:pred.length,h:pred.filter(x=>x.hit).length,frozenN:calls.length,frozenH:calls.filter(x=>x.hit).length});
}
if(controls.length!==32)throw Error('control count');
const key=perm(83),plant=rows.map(r=>r.slice());
for(let j=0;j<60;j++)plant[1][12+j]=key[rows[0][j]];
const gate=predict(plant.slice(0,2)).filter(e=>e.j===1&&e.t>=13&&e.t<=72&&e.p===e.t-12&&e.hit);
if(!gate.length)throw Error('failed synthetic recovery');
const target=predict(rows);
console.log(JSON.stringify({target,frozen:freeze(rows,target),controls,plant:{key:hash(Buffer.from(key)),hits:gate.length},seed:1869,
  frame:'raw1:end; t,p are raw header-inclusive target/source positions; indices i,j follow corpus order',
  input:hash(src),code:hash(fs.readFileSync(__filename))}));

