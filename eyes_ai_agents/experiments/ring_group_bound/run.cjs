const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const bytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data=JSON.parse(bytes),rows=data.names.map(n=>data.full[n]);
const starts=[1569283200,1602720000],span=604800,plantSeed=starts[0]+63592;
const windows=[[6,8,58,98,1],[1,2,31,52,5]];
const deck=new Uint8Array(83),pos=new Uint8Array(83),state=new Uint32Array(426);
function init(seed){
  state[0]=seed;
  for(let i=1;i<31;i++)state[i]=16807*state[i-1]%2147483647;
  for(let i=31;i<34;i++)state[i]=state[i-31];
  for(let i=34;i<426;i++)state[i]=state[i-31]+state[i-3];
  for(let i=0;i<83;i++)deck[i]=i;
  for(let i=82;i>0;i--){const j=(state[426-i]>>>1)%(i+1),v=deck[i];deck[i]=deck[j];deck[j]=v;}
  for(let i=1;i<83;i++)pos[deck[i]]=i-1;
}
function physical(input,encode){
  return input.map(row=>{
    let lower=Array.from(deck.slice(1)),top=deck[0];
    return row.map(x=>{
      const h=encode?x:lower.indexOf(x);
      if(h<0)throw Error('illegal target');
      const c=lower[h];lower[h]=top;top=c;
      const next=[],shift=(13*h+7)%82,sign=h%3===1?-1:1;
      for(let i=0;i<82;i++)next[(82+sign*i+shift)%82]=lower[i];
      lower=next;return encode?c:h;
    });
  });
}
function prepare(input,skip){
  return Array.from({length:83},(_,hold)=>{
    if(input.some(row=>row[0]===hold))return null;
    const tokens=input.map(row=>{
      const slots=Array.from({length:83},(_,i)=>i);let top=hold;
      return row.map(c=>{const q=slots[c];slots[top]=q;top=c;return q;});
    });
    return windows.map(([a,b,l,u,d])=>Uint8Array.from(
      Array.from({length:u-l},(_,i)=>[tokens[a][i+l-skip],tokens[b][i+l+d-skip]]).flat()));
  });
}
// Keep only the two matching group elements and the common value for all others.
function bound(edges,positions,n){
  let oldMinus=-1,oldPlus=-1,r0=0,rd=0,rbest=0,d0=0,ds=0,df=0,dbest=0;
  for(let i=edges.length-2;i>=0;i-=2){
    const x=positions[edges[i]],y=positions[edges[i+1]];
    let minus=x-y,plus=x+y;if(minus<0)minus+=n;if(plus>=n)plus-=n;
    const a=1+(minus===oldMinus?rd:r0),b=1+(minus===oldMinus?ds:d0),
      c=1+(plus===oldPlus?df:d0);
    r0=rbest;d0=dbest;rd=a;ds=b;df=c;
    rbest=Math.max(r0,a);dbest=Math.max(d0,b,c);
    oldMinus=minus;oldPlus=plus;
  }
  return 128*rbest+dbest;
}
function oracle(edges,n,flip){
  const count=flip?2*n:n;
  let next=Array(count).fill(0);
  for(let i=edges.length-2;i>=0;i-=2){
    const max=Math.max(...next);
    next=next.map((v,g)=>(n+(g<n?1:-1)*edges[i+1]+g%n)%n===edges[i]?1+v:max);
  }
  return Math.max(...next);
}
for(let j=0;j<160;j++){
  init(1355000+j);
  const n=3+j%6,edges=Array.from(deck.slice(0,24),x=>x%n);
  const pair=bound(edges,Array.from({length:n},(_,i)=>i),n);
  if((pair>>7)!==oracle(edges,n,false) || pair%128!==oracle(edges,n,true))throw Error('oracle');
}
const cases=[];
for(let skip=0;skip<2;skip++){
  const frame=rows.map(r=>r.slice(skip));
  init(1700000042);
  const rename=frame.map(row=>row.map(c=>deck[c]));
  init(plantSeed);
  const ranks=frame.map(row=>row.map(c=>c%37));
  for(const [a,b,l,u,d] of windows)for(let i=l;i<u;i++)
    ranks[b][i+d-skip]=(ranks[a][i-skip]+Number((i-l)%3===0))%37;
  const plant=physical(ranks,true);
  if(JSON.stringify(physical(plant,false))!==JSON.stringify(ranks))throw Error('plant replay');
  for(const [name,input] of Object.entries({eyes:frame,rename,plant})){
    const stats=()=>({maxA:0,maxB:0,joint:0,both:0,source:null});
    cases.push({name,skip,traces:prepare(input,skip),legal:0,rotation:stats(),flip:stats()});
  }
}
function record(s,a,b,seed){
  s.maxA=Math.max(s.maxA,a);s.maxB=Math.max(s.maxB,b);
  if(a+b>s.joint){s.joint=a+b;s.winner={seed,a,b,key_sha256:hash(deck)};}
  if(a>=26 && b>=14)s.both++;
  if(seed===plantSeed)s.source=[a,b];
}
for(const start of starts)for(let seed=start;seed<start+span;seed++){
  init(seed);
  for(const c of cases){
    const e=c.traces[deck[0]];if(!e)continue;c.legal++;
    const a=bound(e[0],pos,82),b=bound(e[1],pos,82);
    record(c.rotation,a>>7,b>>7,seed);record(c.flip,a%128,b%128,seed);
  }
}
const records=cases.map(({traces,...r})=>{
  if(r.name==='plant' && (r.flip.source[0]<26 || r.flip.source[1]<14))
    throw Error('discarded generating seed');
  console.log(r.name,r.skip,r.legal,JSON.stringify([r.rotation,r.flip]));
  return r;
});
fs.writeFileSync(path.join(__dirname,'result.json'),JSON.stringify({records,starts,span,windows,
  coordinates:'zero-based raw; nine full exposed panels; relative entry free in each window',
  corpus_sha256:hash(bytes),code_sha256:hash(fs.readFileSync(__filename))},null,2)+'\n');
