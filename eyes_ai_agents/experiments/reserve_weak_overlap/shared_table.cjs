const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const rawBytes=fs.readFileSync(path.join(__dirname,'../../data/corpus.json'));
const data=JSON.parse(rawBytes),raw=data.names.map(n=>data.full[n]);
const intervals=[1569283200,1602720000],span=604800,plant=intervals[0]+38191;
// Compare E4/E5, then the disjoint W1/E2 repeat core, without its first cell.
const windows=[[6,8,58,98,1],[1,2,31,52,5]];
const r=new Uint32Array(507),deck=new Uint8Array(83),pos=new Uint8Array(83);
const table=new Uint8Array(82),inverse=new Uint8Array(82),five=new Uint8Array(82);
function shuffle(v,at){
  for(let i=0;i<v.length;i++)v[i]=i;
  for(let i=v.length-1;i>0;i--){
    const j=(r[at++]>>>1)%(i+1),t=v[i];v[i]=v[j];v[j]=t;
  }
}
function generate(seed,mode){
  r[0]=seed;
  for(let i=1;i<31;i++)r[i]=16807*r[i-1]%2147483647;
  for(let i=31;i<34;i++)r[i]=r[i-31];
  for(let i=34;i<r.length;i++)r[i]=r[i-31]+r[i-3];
  if(mode==='tableOnly')for(let i=0;i<83;i++)deck[i]=i;
  else shuffle(deck,mode==='deckFirst'?344:425);
  shuffle(table,mode==='deckFirst'?426:344);
  for(let i=1;i<83;i++)pos[deck[i]]=i-1;
  for(let i=0;i<82;i++)inverse[table[i]]=i;
}
function physical(rows,update,encode){
  return rows.map(row=>{
    let top=deck[0],lower=Array.from(deck.slice(1));
    return row.map(symbol=>{
      const h=encode?symbol:lower.indexOf(symbol);
      if(h<0)throw Error('illegal top');
      const output=lower[h];lower[h]=top;top=output;
      const next=[];for(let i=0;i<82;i++)next[update[i]]=lower[i];
      lower=next;return encode?output:h;
    });
  });
}
function prepare(name,rows,skip){
  const byTop=Array.from({length:83},(_,top)=>{
    if(rows.some(row=>row[0]===top))return null;
    const tokens=rows.map(row=>{
      const q=Array.from({length:83},(_,i)=>i);let previous=top;
      return row.map(c=>{const x=q[c];q[previous]=x;previous=c;return x;});
    });
    return windows.map(([a,b,start,end,d])=>{
      const counts=new Map();
      for(let i=start-skip;i<end-skip;i++){
        const k=tokens[a][i]*83+tokens[b][i+d];
        counts.set(k,1+(counts.get(k)||0));
      }
      return Uint8Array.from(Array.from(counts).flatMap(([k,n])=>[Math.floor(k/83),k%83,n]));
    });
  });
  return {name,rows,skip,byTop,legal:0,gate:0,maxA:0,best:null};
}
function score(edges,power){
  let n=0;
  for(let i=0;i<edges.length;i+=3)if(pos[edges[i]]===power[pos[edges[i+1]]])n+=edges[i+2];
  return n;
}
const records=[];
for(const mode of ['tableOnly','deckFirst','tableFirst']){
  const cases=[];
  for(const skip of [0,1]){
    const rows=raw.map(r=>r.slice(skip));
    cases.push(prepare('eyes',rows,skip));
    generate(1700000042,'deckFirst');
    cases.push(prepare('rename',rows.map(row=>row.map(c=>deck[c])),skip));
    const ranks=rows.map(row=>row.map(c=>c%37));
    for(const [a,b,start,end,d] of windows)for(let i=start;i<end;i++)
      ranks[b][i+d-skip]=(ranks[a][i-skip]+Number((i-start)%3===0))%37;
    generate(plant,mode);
    cases.push(prepare('plant',physical(ranks,table,true),skip));
  }
  for(const start of intervals)for(let seed=start;seed<start+span;seed++){
    generate(seed,mode);
    for(const [direction,update] of [['forward',table],['inverse',inverse]]){
      for(let k=0;k<82;k++)five[k]=update[update[update[update[update[k]]]]];
      for(const c of cases){
        const e=c.byTop[deck[0]];if(!e)continue;
        c.legal++;
        const a=score(e[0],update),b=score(e[1],five),total=a+b;
        if(a>c.maxA)c.maxA=a;
        if(a>=16 && b>=8)c.gate++;
        if(!c.best || total>c.best.total)c.best={seed,direction,a,b,total};
      }
    }
  }
  for(const c of cases){
    const w=c.best;generate(w.seed,mode);
    const u=w.direction==='forward'?table:inverse;
    const ranks=physical(c.rows,u,false);
    if(JSON.stringify(physical(ranks,u,true))!==JSON.stringify(c.rows))throw Error('replay');
    const scores=windows.map(([a,b,start,end,d])=>ranks[a].slice(start-c.skip,end-c.skip)
      .filter((x,j)=>x===ranks[b][start-c.skip+j+d]).length);
    if(scores[0]!==w.a||scores[1]!==w.b)throw Error('window audit');
    if(c.name==='plant'&&(w.seed!==plant||w.direction!=='forward'||c.gate!==1||w.a!==26||w.b!==14))
      throw Error('partial-copy recovery');
    w.heads=new Set(ranks.flat()).size;
    w.key_sha256=hash(JSON.stringify([Array.from(deck),Array.from(u)]));
    const {rows,byTop,...rec}=c;records.push({mode,...rec});
    console.log(mode,c.name,c.skip,w.a,w.b,c.maxA,c.gate,w.heads);
  }
}
fs.writeFileSync(path.join(__dirname,'shared_table.json'),JSON.stringify({
  intervals,span,plant,windows,coordinates:'zero-based raw, half-open, full panels previously exposed',
  code_sha256:hash(fs.readFileSync(__filename)),corpus_sha256:hash(rawBytes),records},null,2)+'\n');
