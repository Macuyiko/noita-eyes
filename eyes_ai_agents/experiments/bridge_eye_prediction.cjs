const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const read=f=>fs.readFileSync(path.join(__dirname,f));
const src=read('../data/corpus.json'),prior=read('forward_eye_prediction.json');
const obj=JSON.parse(src),rows=obj.names.map(n=>obj.full[n].slice(1)),old=JSON.parse(prior);
function windows(a,b){
  const found=[];
  for(let offset=1-a.length;offset<b.length;offset++){
    if(offset===0)continue;
    for(let p=Math.max(0,-offset)+8;p<=Math.min(a.length,b.length-offset);p++){
      const q=p+offset,f=new Map(),g=new Map();
      let len=0,rep=0,diff=0;
      for(let d=1;d<=Math.min(32,p,q);d++){
        const x=a[p-d],y=b[q-d];
        if((f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x))break;
        rep+=f.has(x);f.set(x,y);g.set(y,x);diff+=x!==y;len++;
      }
      if(len>=8 && rep>=3 && 2*diff>=len)found.push({p,q,f,len,score:33*rep+len});
    }
  }
  return found;
}
function consistent(anchor,other){
  const inv=new Map([...anchor].map(([x,y])=>[y,x]));let agree=0;
  for(const [x,y] of other){
    if(anchor.has(x)){if(anchor.get(x)!==y)return false;agree++;}
    if(inv.has(y)&&inv.get(y)!==x)return false;
  }
  return agree>=3;
}
function compose(f,g){
  const out=new Map();for(const [x,y] of f)if(g.has(y))out.set(x,g.get(y));return out;
}
function predict(frame){
  const lib=frame.map((a,i)=>frame.map((b,j)=>i===j?[]:windows(a,b)));
  const episodes=[],extra=[],supported=[];
  for(let j=1;j<frame.length;j++){
    const before=Array.from({length:frame[j].length},()=>[]);
    for(let i=0;i<j;i++)for(const w of lib[i][j]){
      if(w.q<before.length&&w.p<frame[i].length&&w.f.has(frame[i][w.p]))before[w.q].push({i,w});
    }
    let until=0;
    for(let q=0;q<before.length;q++){
      if(q<until||!before[q].length)continue;
      const best=Math.max(...before[q].map(e=>e.w.score));
      const tops=before[q].filter(e=>e.w.score===best);
      if(new Set(tops.map(({i,w})=>w.f.get(frame[i][w.p]))).size!==1)continue;
      const {i,w}=tops[0],p=w.p;
      episodes.push([j,q+1,i,p+1]);until=q+16;
      const directs=lib[i][j].filter(v=>v.q<=q&&consistent(w.f,v.f)).map(v=>v.f);
      const routes=[];
      for(let k=0;k<j;k++)if(k!==i){
        for(const v of lib[k][j])if(v.q<=q){
          for(const u of lib[i][k]){
            const m=compose(u.f,v.f);
            if(consistent(w.f,m))routes.push(m);
          }
        }
      }
      supported.push({j,start:q+1,charts:routes.length,directs:directs.length});
      for(let d=0;d<16&&p+d<frame[i].length&&q+d<frame[j].length;d++){
        const x=frame[i][p+d];
        if(w.f.has(x))continue;
        const values=maps=>[...new Set(maps.filter(m=>m.has(x)).map(m=>m.get(x)))];
        const via=values(routes),direct=values(directs);
        extra.push({i,j,raw:q+d+1,source:p+d+1,via,direct,actual:frame[j][q+d]});
      }
    }
  }
  return {episodes,extra,supported};
}
function summary(r){
  const count=group=>[group.length,group.filter(e=>e.via[0]===e.actual).length];
  const single=r.extra.filter(e=>e.via.length===1);
  return {missing:r.extra.length,via:count(single),exclusive:count(single.filter(e=>e.direct.length===0)),
    conflict:r.extra.filter(e=>e.via.length>1).length};
}
const target=predict(rows);
const expected=old.frozen.map(e=>[e.j,e.start,e.i,e.source]);
if(JSON.stringify(target.episodes)!==JSON.stringify(expected))throw Error('anchor disagreement');
const controls=old.controls.map(({order})=>summary(predict(rows.map(r=>order.flatMap(k=>r.slice(k*16,(k+1)*16)).concat(r.slice(96))))));
// Check the composition, overlap and new-key rule against independently named alphabets.
const f=new Map([[1,10],[2,11],[3,12],[4,13]]),g=new Map([[10,20],[11,21],[12,22],[13,23]]);
const anchor=new Map([[1,20],[2,21],[3,22]]);
if(!consistent(anchor,compose(f,g))||compose(f,g).get(4)!==23||anchor.has(4))throw Error('bridge fixture');
let seed=1870;
function draw(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed*n/4294967296);}
function word(count,n){const w=[];while(w.length<count){const x=draw(n);if(x!==w.at(-1))w.push(x);}return w;}
const plant=rows.slice(0,3).map(r=>r.map(()=>draw(83)));
const keys=[0,1,2].map(()=>{const a=Array.from({length:83},(_,i)=>i);for(let i=82;i>0;i--){const j=draw(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;});
const put=(j,t,w)=>w.forEach((v,d)=>plant[j][t+d]=keys[j][v]);
const u=word(32,18),v=word(32,18),w=word(22,9).concat(word(12,9).map(x=>x+9));
put(0,3,u);put(1,8,u);put(1,50,v);put(2,1,v);put(0,49,w);put(2,61,w);
const plantResult=predict(plant);
const recovered=plantResult.extra.filter(e=>e.i===0&&e.j===2&&e.raw-e.source===12&&e.via.length===1&&e.direct.length===0&&e.via[0]===e.actual);
if(!recovered.length)throw Error('missing planted three-panel forecast');console.log(JSON.stringify({target,summary:summary(target),controls,plant:{recovered,seed:1870,keys:hash(Buffer.from(keys.flat()))},frame:'raw header-inclusive body cells; prior panel order, 16-cell frozen episodes',input:hash(src),prior:hash(prior),code:hash(fs.readFileSync(__filename))}));


