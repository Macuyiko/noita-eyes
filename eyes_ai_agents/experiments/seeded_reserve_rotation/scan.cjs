const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const hash = x => crypto.createHash('sha256').update(x).digest('hex');
const source = fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data = JSON.parse(source);
const raw = data.names.map(n=>data.full[n]);
const base = 1577836800;

function shuffle(seed) {
  const r=[seed];
  for(let i=1;i<=30;i++) r.push(r[i-1]*16807%2147483647);
  r.push(...r.slice(0,3));
  function draw() {
    const i=r.length,v=(r[i-31]+r[i-3])>>>0;
    r.push(v);
    return v>>>1;
  }
  while(r.length<344) draw();
  const deck=Array.from({length:83},(_,i)=>i);
  for(let i=82;i>0;i--) {
    const j=draw()%(i+1);
    [deck[i],deck[j]]=[deck[j],deck[i]];
  }
  return deck;
}
const decks=Array.from({length:1024},(_,i)=>shuffle(base+i));
function literal(rows,deck,s,encode) {
  return rows.map(row=>{
    let [top,...lower]=deck;
    return row.map(x=>{
      const h=encode?x:lower.indexOf(x);
      if(h<0) throw Error('unreachable');
      const c=lower[h];
      lower[h]=top;
      top=c;
      if(s) lower=lower.slice(-s).concat(lower.slice(0,-s));
      return encode?c:h;
    });
  });
}
function scan(rows) {
  const times=rows.flatMap(r=>r.map((_,i)=>i));
  const offsets=Array.from({length:82},(_,s)=>Uint8Array.from(times,t=>t*s%82));
  let best=83,witness=null,count=0,validDecks=0;
  const histogram=Array(83).fill(0);
  for(const [idx,deck] of decks.entries()) {
    if(rows.some(r=>r[0]===deck[0])) continue;
    validDecks++;
    const tokens=[];
    for(const row of rows) {
      const position=[];
      deck.forEach((c,h)=>position[c]=h-1);
      let top=deck[0];
      for(const c of row) {
        if(c===top) throw Error('adjacent repeat');
        const q=position[c];
        tokens.push(q);
        position[top]=q;
        top=c;
      }
    }
    for(let s=0;s<82;s++) {
      const seen=new Uint8Array(82),off=offsets[s];
      let width=0;
      for(let i=0;i<tokens.length && width<82;i++) {
        let h=tokens[i]+off[i];
        if(h>=82) h-=82;
        if(!seen[h]) {seen[h]=1;width++;}
      }
      histogram[width]++;
      if(width<best) {best=width;witness=[idx,s];count=0;}
      if(width===best) count++;
    }
  }
  const [idx,s]=witness,plain=literal(rows,decks[idx],s,false);
  if(new Set(plain.flat()).size!==best ||
     JSON.stringify(literal(plain,decks[idx],s,true))!==JSON.stringify(rows)) throw Error('replay');
  return {best,count,seed:base+idx,stride:s,validDecks,histogram};
}
const results=[];
for(const skip of [0,1]) {
  const rows=raw.map(r=>r.slice(skip)), plain=rows.map(r=>r.map(c=>(c%37)*13%82));
  const plant=literal(plain,decks[531],7,true);
  const gate=scan(plant);
  if(gate.best!==37 || gate.seed!==base+531 || gate.stride!==7 || gate.count!==1) throw Error('plant');
  const eyes=scan(rows),controls=[];
  for(let j=0;j<4;j++) {
    const p=shuffle(980017+j);
    controls.push(scan(rows.map(r=>r.map(c=>p[c]))));
  }
  results.push({skip,gate,eyes,controls});
  console.log(skip,eyes.best,eyes.count,eyes.validDecks,controls.map(c=>c.best),gate.best);
}
fs.writeFileSync(path.join(__dirname,'result.json'),JSON.stringify({
  coordinates:'raw zero-based [skip,end) all nine previously exposed rows; lower slots zero-based',
  corpus_sha256:hash(source),code_sha256:hash(fs.readFileSync(__filename)),
  decks_sha256:hash(JSON.stringify(decks)),base,results
},null,2)+'\n');
