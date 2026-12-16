const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
const source = fs.readFileSync(path.join(__dirname,'../data/corpus.json'));
const corpus = JSON.parse(source);
const rows = corpus.names.map(n=>corpus.full[n]);
const starts = ['2019-09-21','2020-10-12'].map(s=>Date.parse(s+'T00:00:00Z')/1000);
const duration = 7*86400;
const state = new Uint32Array(426);
const deck = new Uint8Array(83), slot = new Uint8Array(83);
function shuffle(seed) {
  state[0]=seed||1;
  for(let i=1;i<31;i++) state[i]=(state[i-1]*16807)%2147483647;
  for(let i=31;i<34;i++) state[i]=state[i-31];
  for(let i=34;i<426;i++) state[i]=state[i-31]+state[i-3];
  for(let i=0;i<83;i++) deck[i]=i;
  for(let i=82;i>0;i--) {
    const j=(state[426-i]>>>1)%(i+1);
    const v=deck[j]; deck[j]=deck[i]; deck[i]=v;
  }
  for(let i=0;i<83;i++) slot[deck[i]]=i;
}
shuffle(1);
if((state[344]>>>1)!==1804289383) throw Error('generator');
const used=new Uint32Array(83);
let stamp=0;
function accepts(frame,marker,jump) {
  // A tested marker remains in the alphabet even when the data never select it.
  ++stamp;
  const after=(marker+1)%83, forbidden=(marker+83-jump)%83;
  for(const row of frame) {
    let phase=0;
    for(const c of row) {
      let h=slot[c]-phase;
      if(h<0) h+=83;
      if(h===marker) phase+=jump;
      else {
        // An ordinary read followed by a read at h-1 repeats the card.
        // A marker read followed by one at marker-jump also repeats it.
        if(h===after || h===forbidden || used[(h+1)%83]===stamp || used[(h+82)%83]===stamp) return false;
        used[h]=stamp;
        phase++;
      }
      if(phase>=83) phase-=83;
    }
  }
  return true;
}
function viableBeforeTrigger(frame,marker) {
  ++stamp;
  for(const row of frame) {
    for(let t=0;t<row.length;t++) {
      const h=(slot[row[t]]+166-t)%83;
      if(h===marker) break;
      if(h===(marker+1)%83 || used[(h+1)%83]===stamp || used[(h+82)%83]===stamp) return false;
      used[h]=stamp;
    }
  }
  return true;
}
function scan(frames,seed,results) {
  shuffle(seed);
  for(let i=0;i<frames.length;i++) {
    // All markers absent from the initial ordinary-only prefix have identical
    // history until the first pair of adjacent ordinary heads. That pair is fatal.
    const candidates=[];
    const seen=new Uint8Array(83);
    const row=frames[i][0];
    let collision=false;
    for(let t=0;t<row.length;t++) {
      const h=(slot[row[t]]+166-t)%83;
      if(!seen[h]) candidates.push(h);
      if(seen[(h+1)%83]||seen[(h+82)%83]) {collision=true;break;}
      seen[h]=1;
    }
    const marks=collision?candidates:Array.from({length:83},(_,j)=>j);
    for(const m of marks) {
      if(!viableBeforeTrigger(frames[i],m)) continue;
      // A zero advance permits two consecutive reads of the marker to repeat.
      for(let j=1;j<83;j++) if(accepts(frames[i],m,j)) results[i].push([seed,m,j]);
    }
  }
}
const key=starts[1]+1234, marker=31;
shuffle(key);
const plantedKeyHash=hash(deck);
const planted=rows.map(row=>{
  let phase=0;
  return row.map((v,t)=>{
    const h=(marker+(t%7===2?0:2+2*(v%35)))%83;
    const c=deck[(h+phase)%83];
    phase=(phase+1+(h===marker))%83;
    return c;
  });
});
const gate=[[]];
for(let seed=key-32;seed<=key+32;seed++) scan([planted],seed,gate);
if(!gate[0].some(([s,m,j])=>s===key && m===marker && j===2)) throw Error('plant');
const control=rows.map(row=>row.map(c=>(37*c+11)%83));
const frames=[rows,rows.map(r=>r.slice(1)),control,control.map(r=>r.slice(1))];
const results=frames.map(()=>[]);
for(const start of starts) for(let s=start;s<start+duration;s++) scan(frames,s,results);
console.log(JSON.stringify({starts,duration,results,gate:gate[0],plantedKeyHash,
  frames:['full','raw[1,end)','global affine renamed full','renamed raw[1,end)'],
  corpusHash:hash(source),codeHash:hash(fs.readFileSync(__filename))}));

