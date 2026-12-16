const fs = require('node:fs');
const crypto = require('node:crypto');
const path = require('node:path');
const assert = require('node:assert/strict');
const hash = x => crypto.createHash('sha256').update(x).digest('hex');
const source = fs.readFileSync(path.join(__dirname, '../data/corpus.json'));
const corpus = JSON.parse(source);
const rows = corpus.names.map(n => corpus.full[n]);
function draws(seed) {
  const r = [seed || 1];
  while (r.length < 31) r.push(r.at(-1)*16807 % 2147483647);
  r.push(...r.slice(0,3));
  function next() {
    const n=r.length, v=(r[n-31]+r[n-3])>>>0;
    r.push(v);
    return v>>>1;
  }
  while (r.length < 344) next();
  return next;
}
function makeDeck(seed) {
  const draw=draws(seed);
  const a=Uint8Array.from({length:83},(_,i)=>i);
  for(let i=82;i>0;i--) {
    const j=draw()%(i+1);
    [a[i],a[j]]=[a[j],a[i]];
  }
  return a;
}
// Ignore physical rotations inside the deck array and track them by offset.
// Undo the visited swaps to reuse the starting deck across candidates.
const touched=new Uint8Array(256), partners=new Uint8Array(256);
function decode(row,start,a,pos,d,s,k) {
  let n=0,offset=0;
  for(let t=start;t<row.length;t++) {
    const u=pos[row[t]], i=(u+offset)%83;
    if(i>=k) break;
    const v=(u+d)%83;
    touched[n]=u; partners[n++]=v;
    pos[a[u]]=v;pos[a[v]]=u;
    [a[u],a[v]]=[a[v],a[u]];
    offset=(offset+s)%83;
  }
  for(let j=n-1;j>=0;j--) {
    const u=touched[j],v=partners[j];
    pos[a[u]]=v;pos[a[v]]=u;
    [a[u],a[v]]=[a[v],a[u]];
  }
  return n;
}
function inverse(a) {
  const pos=new Uint8Array(83);
  a.forEach((v,i)=>{pos[v]=i;});
  return pos;
}
assert.equal(draws(1)(),1804289383);
const keys=[];
for(let seed=1;seed<=48;seed++) {
  const a=makeDeck(seed),d=1+(seed*13)%82,s=(41-d+83)%83,k=37;
  const deck=Array.from(a), draw=draws(seed+88), ct=[];
  for(let t=0;t<137;t++) {
    const i=draw()%k,j=(i+d)%83;
    ct.push(deck[i]); [deck[i],deck[j]]=[deck[j],deck[i]];
    deck.unshift(...deck.splice(83-s,s));
  }
  const pos=inverse(a);
  assert.equal(decode(ct,0,a,pos,d,s,k),137);
  assert.equal(decode([255,...ct],1,a,pos,d,s,k),137);
  assert.deepEqual(a,makeDeck(seed));
  assert.deepEqual(pos,inverse(a));
  keys.push(hash(Buffer.from([...a,d,s,k])));
}
const stats=[0,1].map(start=>({start,tested:0,maxE1:0,survivors:0,full:[]}));
for(let seed=0;seed<4096;seed++) {
  const a=makeDeck(seed),pos=inverse(a);
  for(let d=1;d<83;d++) for(let s=0;s<83;s++) {
    const shift=(d+s)%83,k=Math.min(shift,83-shift);
    if(k===0) continue;
    for(const result of stats) {
      const start=result.start;
      result.tested++;
      const n=decode(rows[0],start,a,pos,d,s,k);
      result.maxE1=Math.max(n,result.maxE1);
      if(n!==rows[0].length-start) continue;
      result.survivors++;
      if(rows.every(row=>decode(row,start,a,pos,d,s,k)===row.length-start))
        result.full.push({seed,d,s,k});
    }
  }
}
console.log(JSON.stringify({stats,keys,seedBounds:[0,4096],duplicateSeeds:[0,1],frame:'zero-based header-inclusive; start=0 or 1, common panel reset',corpus:hash(source),code:hash(fs.readFileSync(__filename))},null,2));
