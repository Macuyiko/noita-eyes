const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const root = path.join(__dirname, '..');
const source = fs.readFileSync(path.join(__dirname,'kalevala_source/resources/text.bin'));
const corpus = fs.readFileSync(path.join(root,'data/corpus.json'));
const rows = JSON.parse(corpus).full;
const prose = source.toString('utf8').toLowerCase().replace(/[^a-z]/g,'');
const lengths = [12,20,32,48];
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
function encode(text,d,s,entry) {
  const deck=Array.from(entry), ct=new Uint8Array(text.length);
  for(let t=0;t<text.length;t++) {
    const h=text.charCodeAt(t)-97;
    const i=(h-t*s%83+83)%83, j=(i+d)%83;
    ct[t]=deck[i];
    [deck[i],deck[j]]=[deck[j],deck[i]];
  }
  return ct;
}
function gaps(ct) {
  const last=new Int32Array(83).fill(-10000000), out=new Int32Array(ct.length);
  for(let i=0;i<ct.length;i++) {
    out[i]=i-last[ct[i]];
    last[ct[i]]=i;
  }
  return out;
}
function search(book,query,truth) {
  const local=gaps(query);
  const counts=lengths.map(()=>0), survivors=[];
  for(let i=0;i+48<=book.length;i++) {
    let k=0;
    for(;k<48;k++) {
      if(local[k]<=k ? book[i+k]!==local[k] : book[i+k]<=k) break;
    }
    for(let j=0;j<lengths.length;j++) if(k>=lengths[j]) counts[j]++;
    if(k===48) survivors.push(i);
  }
  if(truth!==null) assert(survivors.includes(truth));
  const continued=survivors.filter(i=>{
    if(i+72>book.length) return false;
    for(let k=48;k<72;k++)
      if(local[k]<=k ? book[i+k]!==local[k] : book[i+k]<=k) return false;
    return true;
  });
  return {counts,survivors,continued};
}
const identity=Array.from({length:83},(_,i)=>i);
const result=[];
for(const [d,s] of [[33,8],[30,11],[19,21]]) {
  const book=gaps(encode(prose,d,s,identity));
  const plants=[];
  for(const start of [12345,135791,234567,345678]) {
    const entry=identity.map(i=>(37*i+start)%83);
    // Independent encoder, physically rotating the deck.
    const deck=entry.slice(), query=[];
    for(const c of prose.slice(start,start+72)) {
      const i=c.charCodeAt(0)-97,j=(i+d)%83;
      query.push(deck[i]); [deck[i],deck[j]]=[deck[j],deck[i]];
      deck.unshift(...deck.splice(83-s,s));
    }
    const hit=search(book,query,start);
    assert(hit.continued.includes(start));
    plants.push({start,entryHash:hash(Buffer.from(entry)),...hit});
  }
  const gate=plants.every(p=>p.survivors.length===1 && p.continued.length===1);
  const targets={};
  if(gate) for(const [name,row] of Object.entries(rows)) {
    const query=row.slice(1,73);
    targets[name]={actual:search(book,query,null),reverse:search(book,query.slice().reverse(),null)};
  }
  result.push({d,s,gate,plants,targets});
}
console.log(JSON.stringify({lengths,proseLength:prose.length,frame:'target header-inclusive [1,49) then [49,73); normalized source offsets in letters; all lengths compare source offsets admitting 48 cells',source:hash(source),code:hash(fs.readFileSync(__filename)),corpus:hash(corpus),result}));
