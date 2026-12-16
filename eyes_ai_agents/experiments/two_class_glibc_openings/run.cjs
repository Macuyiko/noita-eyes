const fs = require('node:fs');
const crypto = require('node:crypto');
const path = require('node:path');
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const corpus = fs.readFileSync(path.join(__dirname, '../../data/corpus.json'));
const data = JSON.parse(corpus);
const rows = data.names.map(n => data.full[n]);
const base = 1577836800, cap = 100000;
const panelFirst=process.argv.includes('--panel-first');

function key(seed) {
  const r = [seed];
  for (let i = 1; i < 31; i++) r.push(r[i-1]*16807 % 2147483647);
  r.push(...r.slice(0,3));
  function draw() {
    const i = r.length, v = (r[i-31]+r[i-3]) >>> 0;
    r.push(v);
    return v >>> 1;
  }
  while (r.length < 344) draw();
  return Array.from({length:3}, () => {
    const p = Array.from({length:83}, (_,i) => i);
    for (let i=82;i>0;i--) {
      const j=draw()%(i+1);
      [p[i],p[j]]=[p[j],p[i]];
    }
    return p;
  });
}
const keys = Array.from({length:64}, (_,i)=>key(base+i));
function plant(frame) {
  const [initial,...moves] = keys[27];
  const heads = initial.map((_,i)=>i).filter(i=>i<25 && moves.some(m=>m[i]>=25));
  return frame.map(row=>{
    let deck = initial.slice();
    return row.map(v=>{
      const h=heads[v%heads.length], c=deck[h];
      const legal=moves.filter(m=>m[h]>=25), m=legal[h%legal.length];
      const next=[];
      deck.forEach((card,i)=>next[m[i]]=card);
      deck=next;
      return c;
    });
  });
}
function trie(frame,width) {
  const nodes=[], index=new Map([['',-1]]);
  for(let t=0;t<Math.min(width, Math.max(...frame.map(r=>r.length)));t++) {
    for(const r of frame) {
      if(t>=r.length) continue;
      const prefix=r.slice(0,t+1).join(',');
      if(index.has(prefix)) continue;
      index.set(prefix,nodes.length);
      nodes.push([index.get(r.slice(0,t).join(',')),r[t]]);
    }
  }
  if (!panelFirst) return nodes;
  const order=[], remap=new Map([[-1,-1]]);
  for(const row of frame) for(let t=0;t<Math.min(width,row.length);t++) {
    const id=index.get(row.slice(0,t+1).join(','));
    if(remap.has(id)) continue;
    remap.set(id,order.length);
    order.push([remap.get(nodes[id][0]),nodes[id][1]]);
  }
  return order;
}
function solve(nodes,[initial,...moves]) {
  const inverse=Array(83);
  initial.forEach((c,h)=>inverse[c]=h);
  const states=nodes.map(()=>new Uint8Array(83));
  const selected=new Int8Array(83).fill(-1), forbidden=new Uint16Array(83);
  let visits=0;
  function walk(i) {
    if(i===nodes.length) return 'fit';
    if(++visits>cap) return 'cap';
    const [parent,c]=nodes[i], state=parent<0?inverse:states[parent], h=state[c];
    if(forbidden[h]) return 'no';
    const old=selected[h];
    for(let a=0;a<2;a++) {
      if(old>=0 && old!==a) continue;
      const m=moves[a], dest=m[h];
      if(dest===h || selected[dest]>=0) continue;
      selected[h]=a;
      forbidden[dest]++;
      for(let k=0;k<83;k++) states[i][k]=m[state[k]];
      const result=walk(i+1);
      if(result!=='no') return result;
      selected[h]=old;
      forbidden[dest]--;
    }
    return 'no';
  }
  return walk(0);
}
const results=[];
for(const skip of [0,1]) {
  const frame=rows.map(r=>r.slice(skip));
  for(const [kind,input] of [['eyes',frame],['plant',plant(frame)]]) {
    for(const width of [4,8,16,32,Infinity]) {
      const nodes=trie(input,width), outcomes=keys.map(k=>solve(nodes,k));
      const counts=Object.fromEntries(['fit','no','cap'].map(v=>[v,outcomes.filter(x=>x===v).length]));
      console.log(skip,kind,width,counts,'seed27',outcomes[27]);
      results.push({skip,kind,width:Number.isFinite(width)?width:'full',counts,outcomes,nodes:nodes.length});
    }
  }
}
fs.writeFileSync(path.join(__dirname,panelFirst?'panel_first.json':'result.json'),JSON.stringify({
  corpus_sha256:hash(corpus),code_sha256:hash(fs.readFileSync(__filename)),
  keys_sha256:hash(JSON.stringify(keys)),base,cap,plant_seed:base+27,
  coordinates:'zero-based header-inclusive, per-panel [skip,skip+width) clipped at panel end',results
},null,2)+'\n');
