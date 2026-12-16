const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const read=f=>fs.readFileSync(path.join(__dirname,f));
const src=read('../data/corpus.json'),layout=read('reflection_fork_return.json');
const obj=JSON.parse(src),rows=obj.names.map(n=>obj.full[n]);
const cls=new Int8Array(83).fill(-1);
JSON.parse(layout).heads_by_class.forEach((g,b)=>g.forEach(h=>cls[h]=b));
const heads=Array.from(cls.keys()).filter(h=>cls[h]>=0);
const mod=x=>(x%83+83)%83;
let state=1866;
function draw(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return (state>>>8)%n;}
function powers(e){return Array.from({length:83},(_,x)=>{
  let v=1;for(let i=0;i<e;i++)v=v*x%83;return v;
});}
function chart(p,b,s){return Array.from({length:83},(_,x)=>s*p[(x+b)%83]%83);}
const plantedChart=chart(powers(17),31,24),inv=[];
plantedChart.forEach((v,i)=>inv[v]=i);
const plant=rows.map(r=>{
  // A physical deck simulation, independent of the affine-state decoder.
  let deck=Array.from({length:83},(_,x)=>inv[x]);
  const start=draw(83),sign=draw(2)?1:-1;
  deck=deck.map((_,x)=>inv[mod(start+sign*x)]);
  return r.map(()=>{
    const h=heads[draw(heads.length)],v=deck[h];
    deck=deck.map((_,x)=>deck[mod(cls[h]-x)]);
    return v;
  });
});
const rename=Array.from({length:83},(_,i)=>i);
for(let i=82;i>0;i--){let j=draw(i+1);[rename[i],rename[j]]=[rename[j],rename[i]];}
function fits(row,pos,start){
  for(const initialSign of [1,-1]){
    for(let k=0;k<83;k++){
      let sign=initialSign,offset=k,i=start;
      for(;i<row.length;i++){
        const h=mod(sign*(pos[row[i]]-offset)),b=cls[h];
        if(b<0)break;
        offset=mod(offset+sign*b);sign=-sign;
      }
      if(i===row.length)return true;
    }
  }
  return false;
}
function scan(frame,start){
  const winners=[];let first=0,charts=0;
  // A common chart translation and negation are absorbed into the entry
  // offset and orientation independently in each panel. Use positive half-scales.
  for(let e=1;e<82;e+=2){
    if(e===41)continue;
    const p=powers(e);
    for(let b=0;b<(e===1?1:83);b++)for(let s=1;s<=41;s++){
      charts++;
      const pos=chart(p,b,s);
      if(!fits(frame[0],pos,start))continue;
      first++;
      if(frame.slice(1).every(row=>fits(row,pos,start)))winners.push([e,b,s]);
    }
  }
  return {charts,first,winners};
}
const control=rows.map(r=>r.map(c=>rename[c]));
const results={plant:scan(plant,0),targetFull:scan(rows,0),targetBody:scan(rows,1),
  controlFull:scan(control,0),controlBody:scan(control,1)};
if(!results.plant.winners.some(v=>v.join()==='17,31,24'))throw Error('missing planted chart');
console.log(JSON.stringify({results,seed:1866,coords:'full raw0 or raw1 to panel end; private entry state',
  plantedKeyHash:hash(Buffer.from(plantedChart)),input:hash(src),layout:hash(layout),code:hash(fs.readFileSync(__filename))}));
