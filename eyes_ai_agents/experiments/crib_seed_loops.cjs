const fs = require('node:fs');
const crypto = require('node:crypto');
const path = require('node:path');
const assert = require('node:assert/strict');
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
const corpus = fs.readFileSync(path.join(__dirname,'../data/corpus.json'));
const full = JSON.parse(corpus).full;
const pt = ['ThereisnoGoodthatcanbegotfromobjectsintheworld.Forallthethingsthatfallbeneaththeeyeareimage-thingsandpicturesasitwere;', 'Sublimethatwhichisthelowest,andmakethatwhichisthehighest,thelowest.'];
const actual = [full.E4.slice(1),full.E1.slice(32)];
const letters = [...new Set(pt.join(''))].sort();
const partitions = JSON.parse(fs.readFileSync(path.join(__dirname,'private_crib_joint.json'))).runs.target.jointSeeds;
const starts = [1569283200,1602720000], span=604800, step=60;
const trueSeed=starts[1]+step*731, trueSplit=partitions[5];
const N=83;
function glibc(seed) {
  const r = new Uint32Array(344+164);
  r[0]=seed;
  for(let i=1;i<31;i++) r[i]=r[i-1]*16807%2147483647;
  r.set(r.slice(0,3),31);
  for(let i=34;i<r.length;i++) r[i]=r[i-31]+r[i-3];
  return r;
}
assert.equal(glibc(1)[344]>>>1,1804289383);
function moves(seed) {
  const r=glibc(seed);
  let k=344;
  const rows=[];
  for(let c=0;c<2;c++) {
    const row=Uint8Array.from({length:N},(_,h)=>h);
    for(let i=N-1;i>0;i--) {
      const j=(r[k++]>>>1)%(i+1);
      [row[i],row[j]]=[row[j],row[i]];
    }
    rows.push(row);
  }
  for(const row of rows.slice()){
    const inv=new Uint8Array(N);
    row.forEach((v,i)=>inv[v]=i);
    rows.push(inv);
  }
  return rows;
}
function group(split,c){return parseInt(hash('eyes-class-'+split+c).slice(0,2),16)>>7}
function plant(){
  const rows=moves(trueSeed);
  return pt.map((text,m)=>{
    let deck=Array.from({length:N},(_,h)=>(h*5+m*7)%N);
    return [...text].map(c=>{
      const output=deck[(letters.indexOf(c)*13+4)%N];
      const next=[];
      deck.forEach((v,h)=>next[rows[group(trueSplit,c)^1][h]]=v);
      deck=next;
      return output;
    });
  });
}
function constraints(ct,split){
  const graph=new Map(letters.map(c=>[c,[]]));
  const inverse=w=>w.slice().reverse().map(c=>c^2);
  pt.forEach((text,m)=>{
    assert.equal(text.length,ct[m].length);
    const previous=new Map();
    for(let t=0;t<text.length;t++){
      const s=previous.get(ct[m][t]);
      if(s!==undefined){
        const w=[...text.slice(s,t)].map(c=>group(split,c));
        graph.get(text[s]).push([text[t],w]);
        graph.get(text[t]).push([text[s],inverse(w)]);
      }
      previous.set(ct[m][t],t);
    }
  });
  // Choose one connected component. Every closed walk from its root must fix its head.
  const root='t', routes=new Map([[root,[]]]), seen=new Set();
  while(true){
    const c=[...routes.keys()].filter(c=>!seen.has(c)).sort((a,b)=>routes.get(a).length-routes.get(b).length)[0];
    if(c===undefined) break;
    seen.add(c);
    for(const [d,w] of graph.get(c)){
      const v=routes.get(c).concat(w);
      if(!routes.has(d)||v.length<routes.get(d).length)routes.set(d,v);
    }
  }
  const words=new Set();
  for(const [c,route] of routes) for(const [d,w] of graph.get(c)){
    const reduced=[];
    for(const k of [...route,...w,...inverse(routes.get(d))]){
      if(reduced.length && reduced.at(-1)===(k^2)) reduced.pop(); else reduced.push(k);
    }
    if(reduced.length) words.add(reduced.join(''));
  }
  const loops=[...words].sort((a,b)=>a.length-b.length).map(s=>Array.from(s,Number));
  return {loops,routes:[...routes.values()]};
}
function fixed({loops,routes},rows){
  let heads=Array.from({length:N},(_,i)=>i);
  for(const word of loops){
    heads=heads.filter(h=>{
      let x=h;
      for(const c of word)x=rows[c][x];
      return x===h;
    });
    if(!heads.length)break;
  }
  return heads.filter(h=>{
    const used=new Set();
    for(const route of routes){
      let x=h;
      for(const c of route)x=rows[c][x];
      if(used.has(x))return false;
      used.add(x);
    }
    return true;
  });
}
const synth=plant();
const configs=partitions.map(split=>{
  const target=constraints(actual,split);
  assert.deepEqual(target,constraints(actual.map((r,m)=>r.map(x=>(5*x+11*m)%N)),split));
  return {split,target,plant:constraints(synth,split)};
});
const hits={target:[],plant:[]};
const day=process.argv[2]===undefined?null:Number(process.argv[2]);
assert(day===null || (Number.isInteger(day)&&day>=0&&day<14));
const slices=day===null?starts:[starts[Math.floor(day/7)]+86400*(day%7)];
const width=day===null?span:86400, stride=day===null?step:1;
for(const start of slices)for(let seed=start;seed<start+width;seed+=stride){
  const rows=moves(seed);
  for(const flip of [0,1]){
    const tables=flip?[rows[1],rows[0],rows[3],rows[2]]:rows;
    for(const cfg of configs)for(const kind of ['target','plant']){
      const heads=fixed(cfg[kind],tables);
      if(heads.length)hits[kind].push({seed,split:cfg.split,flip,heads});
    }
  }
}
if(day===null || day===7)assert(hits.plant.some(h=>h.seed===trueSeed && h.split===trueSplit && h.flip===1 && h.heads.includes((letters.indexOf('t')*13+4)%N)));
console.log(JSON.stringify({corpusSHA256:hash(corpus),plantSHA256:hash(JSON.stringify(synth)),codeSHA256:hash(fs.readFileSync(__filename)),slices,width,stride,partitions,raw:{E4:[1,119],E1:[32,99]},trueSeed,trueSplit,trueFlip:1,hits},null,2));
