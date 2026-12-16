const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data=JSON.parse(bytes), rows=data.names.map(n=>data.full[n]);
const starts=['2019-09-24','2020-10-15'].map(d=>Date.parse(d+'T00:00:00Z')/1000);
const day=86400, plantSeed=starts[0]+63592, plantedStride=19;
const deck=new Uint8Array(83), pos=new Uint8Array(83), r=new Uint32Array(426);
function init(seed){
  r[0]=seed;
  for(let i=1;i<31;i++) r[i]=16807*r[i-1]%2147483647;
  for(let i=31;i<34;i++) r[i]=r[i-31];
  for(let i=34;i<426;i++) r[i]=r[i-31]+r[i-3];
  for(let i=0;i<83;i++) deck[i]=i;
  for(let i=82;i>0;i--){
    const j=(r[426-i]>>>1)%(i+1), v=deck[i]; deck[i]=deck[j];deck[j]=v;
  }
  for(let i=1;i<83;i++) pos[deck[i]]=i-1;
}
function physical(input,s,enc){
  return input.map(row=>{
    let top=deck[0],lower=Array.from(deck.slice(1));
    return row.map(x=>{
      const h=enc?x:lower.indexOf(x);
      if(h<0)throw Error('illegal replay');
      const c=lower[h];lower[h]=top;top=c;
      if(s)lower=lower.slice(-s).concat(lower.slice(0,-s));
      return enc?c:h;
    });
  });
}
function tokens(row,top){
  const slots=Array.from({length:83},(_,i)=>i);
  return row.map(c=>{const q=slots[c]; slots[top]=q;top=c;return q;});
}
function prepare(name,frame,skip){
  const byTop=Array.from({length:83},(_,t)=>{
    if(frame.some(row=>row[0]===t))return null;
    const [x,y]=[6,8].map(i=>tokens(frame[i],t));
    const edges=new Map();
    for(let i=58;i<98;i++){
      const id=83*x[i-skip]+y[i+1-skip]; edges.set(id,(edges.get(id)||0)+1);
    }
    return Uint8Array.from(Array.from(edges).flatMap(([id,w])=>[Math.floor(id/83),id%83,w]));
  });
  return {name,skip,frame,byTop,hist:new Uint32Array(82),best:-1,winner:null,above:0,legal:0};
}
const cases=[];
for(const skip of [0,1]){
  const frame=rows.map(row=>row.slice(skip));
  cases.push(prepare('eyes',frame,skip));
  init(1700000042);
  const rename=Array.from(deck);
  cases.push(prepare('relabel',frame.map(row=>row.map(c=>rename[c])),skip));
  init(plantSeed);
  const plain=frame.map(row=>row.map(c=>c%37));
  for(let i=58;i<98;i++)plain[8][i+1-skip]=plain[6][i-skip];
  cases.push(prepare('plant',physical(plain,plantedStride,true),skip));
}
const votes=new Uint8Array(82);
for(const start of starts)for(let seed=start;seed<start+7*day;seed++){
  init(seed);
  for(const c of cases){
    const edges=c.byTop[deck[0]];
    if(!edges)continue;
    c.legal++;votes.fill(0);
    for(let k=0;k<edges.length;k+=3){
      let s=pos[edges[k]]-pos[edges[k+1]];if(s<0)s+=82;
      votes[s]+=edges[k+2];
    }
    for(let s=0;s<82;s++){
      if(votes[s]>c.best){c.best=votes[s];c.winner=[seed,s];}
      if(votes[s]>=16)c.above++;
      if(seed===plantSeed && s===plantedStride && c.name==='plant' && votes[s]!==40)
        throw Error('plant missing');
    }
  }
}
const records=cases.map(c=>{
  init(c.winner[0]);
  const ranks=physical(c.frame,c.winner[1],false);
  let matches=0;
  for(let i=58;i<98;i++) if(ranks[6][i-c.skip]===ranks[8][i+1-c.skip])matches++;
  if(matches!==c.best || JSON.stringify(physical(ranks,c.winner[1],true))!==JSON.stringify(c.frame))
    throw Error('winner replay failed');
  if(c.name==='plant' && c.best!==40)throw Error('plant failed');
  const result={name:c.name,skip:c.skip,best:c.best,winner:c.winner,above:c.above,legalSeeds:c.legal,
    deck_sha256:hash(Buffer.from(deck)),headCount:new Set(ranks.flat()).size};
  console.log(JSON.stringify(result));return result;
});
fs.writeFileSync(path.join(__dirname,'timestamps.json'),JSON.stringify({starts,days:7,plantSeed,plantedStride,
  raw:'E4 [58,98) vs E5 [59,99); both framings; full nine-panel replay', records,
  code_sha256:hash(fs.readFileSync(__filename)),corpus_sha256:hash(bytes)},null,2)+'\n');
