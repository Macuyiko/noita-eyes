// One RNG stream. Fresh ordered-deck shuffles or successive random transpositions.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data=JSON.parse(bytes), raw=data.names.map(n=>data.full[n]);
const starts=[1569283200,1602720000], span=7*86400, planted=starts[0]+63592;
const state=new Uint32Array(344+9*82), deck=new Uint8Array(83);
const tops=new Uint8Array(9), positions=Array.from({length:9},()=>new Uint8Array(83));
function layouts(seed,mode,all=false){
  const limit=mode==='fresh'?state.length:344+82+16;
  state[0]=seed;
  for(let i=1;i<31;i++)state[i]=16807*state[i-1]%2147483647;
  for(let i=31;i<34;i++)state[i]=state[i-31];
  for(let i=34;i<limit;i++)state[i]=state[i-31]+state[i-3];
  let at=344;
  for(let p=0;p<9;p++){
    if(!p || mode==='fresh'){
      for(let i=0;i<83;i++)deck[i]=i;
      for(let i=82;i>0;i--){
        const j=(state[at++]>>>1)%(i+1),v=deck[i];deck[i]=deck[j];deck[j]=v;
      }
    }else{
      const a=(state[at++]>>>1)%83;
      let b=(state[at++]>>>1)%82;if(b>=a)b++;
      const v=deck[a];deck[a]=deck[b];deck[b]=v;
    }
    tops[p]=deck[0];
    if(all || p===6 || p===8)for(let i=0;i<83;i++)positions[p][deck[i]]=i;
  }
}
function physical(frame,s,enc){
  return frame.map((row,p)=>{
    let lower=Array(82),top=tops[p];
    for(let c=0;c<83;c++)if(c!==top)lower[positions[p][c]-1]=c;
    return row.map(x=>{
      const h=enc?x:lower.indexOf(x);
      if(h<0)throw Error('illegal replay');
      const c=lower[h];lower[h]=top;top=c;
      if(s)lower=lower.slice(-s).concat(lower.slice(0,-s));
      return enc?c:h;
    });
  });
}
function prepare(name,frame,skip){
  const tokens=[6,8].map(p=>Array.from({length:83},(_,initial)=>{
    let top=initial;
    const q=Array.from({length:83},(_,i)=>i);
    return Uint8Array.from(frame[p],c=>{const v=q[c];q[top]=v;top=c;return v;});
  }));
  return {name,frame,skip,tokens,legal:0,open18:0,open24:0,
    maxOpen:-1,best:null,joint:null,above:0};
}
const votes=new Uint8Array(82);
function score(c,seed){
  for(let p=0;p<9;p++)if(c.frame[p][0]===tops[p])return;
  c.legal++;
  const x=c.tokens[0][tops[6]],y=c.tokens[1][tops[8]],u=positions[6],v=positions[8];
  let opening=0;
  for(let i=1-c.skip;i<25-c.skip;i++)opening+=Number(u[x[i]]===v[y[i]]);
  if(opening>c.maxOpen)c.maxOpen=opening;
  if(opening>=18)c.open18++;
  if(opening===24)c.open24++;
  votes.fill(0);
  let best=-1,stride=-1;
  for(let i=58-c.skip;i<98-c.skip;i++){
    let s=u[x[i]]-v[y[i+1]];if(s<0)s+=82;
    const n=++votes[s];
    if(n>best || (n===best && s<stride)){best=n;stride=s;}
  }
  if(!c.best || best>c.best.offset)c.best={seed,stride,offset:best,opening};
  if(opening>=18 && (!c.joint || best>c.joint.offset))c.joint={seed,stride,offset:best,opening};
  if(best>=16)for(const n of votes)if(n>=16)c.above++;
}
function replay(c,w,mode){
  if(w===null)return;
  layouts(w.seed,mode,true);
  const heads=physical(c.frame,w.stride,false);
  if(JSON.stringify(physical(heads,w.stride,true))!==JSON.stringify(c.frame))throw Error('round trip');
  const agreement=(a,b,d)=>heads[6].slice(a-c.skip,b-c.skip).filter((v,i)=>
    v===heads[8][i+a+d-c.skip]).length;
  if(agreement(1,25,0)!==w.opening || agreement(58,98,1)!==w.offset)throw Error('score');
  w.distinctHeads=new Set(heads.flat()).size;
  w.key_sha256=hash(JSON.stringify([Array.from(tops),positions.map(p=>Array.from(p)),w.stride]));
}
const records=[];
const general=[];
function commonLiteral(a,b){
  let end=1;while(end<raw[a].length && raw[a][end]===raw[b][end])end++;
  return raw[a].slice(1,end);
}
const literalRuns=[commonLiteral(0,1),commonLiteral(6,8)];
function alignedLength(left,right,labels){
  let i=0;while(i<labels.length && positions[left][labels[i]]===positions[right][labels[i]])i++;
  return i;
}
for(const mode of ['fresh','cumulativeSwap']){
  const prefixStats={mode,runs:literalRuns.map(r=>({length:r.length,distinct:new Set(r).size})),
    fixedOrderMax:[0,0],bothFull:0,anyPairMax:[0,0],maxCommonSlots:0};
  const cases=[];
  for(const skip of [0,1]){
    const frame=raw.map(r=>r.slice(skip));
    cases.push(prepare('eyes',frame,skip));
    layouts(1700000042,'fresh',true);
    const rename=positions[0];
    cases.push(prepare('rename',frame.map(r=>r.map(c=>rename[c])),skip));
    const plain=frame.map(r=>r.map(x=>x%37));
    for(let i=1;i<25;i++)plain[8][i-skip]=plain[6][i-skip];
    for(let i=58;i<98;i++)plain[8][i+1-skip]=plain[6][i-skip];
    layouts(planted,mode,true);
    cases.push(prepare('plant',physical(plain,19,true),skip));
  }
  for(const start of starts)for(let seed=start;seed<start+span;seed++){
    layouts(seed,mode,true);
    let both=true;
    for(let k=0;k<2;k++){
      const [a,b]=k===0?[0,1]:[6,8],r=literalRuns[k];
      const length=alignedLength(a,b,r);
      prefixStats.fixedOrderMax[k]=Math.max(prefixStats.fixedOrderMax[k],length);
      both=both && length===r.length;
    }
    prefixStats.bothFull+=Number(both);
    if(mode==='fresh')for(let a=0;a<9;a++)for(let b=0;b<a;b++){
      for(let k=0;k<2;k++)prefixStats.anyPairMax[k]=Math.max(prefixStats.anyPairMax[k],
        alignedLength(a,b,literalRuns[k]));
      let fixed=0;
      const x=positions[a],y=positions[b];
      for(let c=0;c<83;c++)fixed+=Number(x[c]===y[c]);
      if(fixed>prefixStats.maxCommonSlots)prefixStats.maxCommonSlots=fixed;
    }
    for(const c of cases)score(c,seed);
  }
  if(mode!=='fresh'){delete prefixStats.anyPairMax;delete prefixStats.maxCommonSlots;}
  general.push(prefixStats);
  console.log(JSON.stringify(prefixStats));
  for(const c of cases){
    replay(c,c.best,mode);replay(c,c.joint,mode);
    if(c.name==='plant' && (c.joint?.seed!==planted || c.joint?.stride!==19 || c.above!==1))
      throw Error('plant recovery');
    const {tokens,frame,...rec}=c;
    records.push({mode,...rec});
    console.log(mode,c.name,c.skip,c.maxOpen,c.open18,c.open24,c.best.offset,c.joint?.offset,c.above);
  }
}
fs.writeFileSync(path.join(__dirname,'panel_starts.json'),JSON.stringify({
  starts,span,planted,coords:'zero-based raw; E4/E5 [1,25) at 0 and [58,98) at +1',
  records,general,code_sha256:hash(fs.readFileSync(__filename)),corpus_sha256:hash(bytes)
},null,2)+'\n');
