const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
const assert = require('node:assert/strict');
const root = path.join(__dirname,'..');
const corpus = fs.readFileSync(path.join(root,'data/corpus.json'));
const source = fs.readFileSync(path.join(__dirname,'english_grimm_source/en_space.txt'));
const text = source.toString('utf8');
assert(/^[a-zA-Z ]+$/.test(text));
const mask = Uint8Array.from(text,c=>Number(c===' '));
const height = new Int32Array(mask.length+1);
for(let i=0;i<mask.length;i++)height[i+1]=height[i]+(i%2?-1:1)*mask[i];
const rows=JSON.parse(corpus).full;
function scan(row){
  const n=row.length, count=mask.length-n+1, returns=[];
  for(let j=1;j<n;j++)for(let i=0;i<j;i++)if(row[i]===row[j]) returns.push([i,j]);
  returns.sort((a,b)=>(a[1]-a[0])-(b[1]-b[0]));
  const passing=[], boundaryOnly=[];
  const maxTrack=10;
  let before=0,after=0,headOnly=0;
  // A state is specified by prefix parity and alternating class sum.
  // Shifting a window's origin adds a constant and may flip all sums.
  // Equality of two states is therefore independent of the window start.
  const lo=height.reduce((a,b)=>Math.min(a,b),0);
  const hi=height.reduce((a,b)=>Math.max(a,b),0);
  const stamps=new Int32Array(2*(hi-lo+1)), card=new Uint8Array(stamps.length);
  for(let start=0;start<count;start++){
    let valid=true;
    for(const [i,j] of returns){
      const a=start+i,b=start+j,d=(a%2?-1:1)*(height[b]-height[a]);
      if((j-i)%2 ? d===mask[a] || d===mask[b] : d===0 && mask[a]!==mask[b]){
        valid=false;break;
      }
    }
    if(valid)before++;
    let fixedHead=true;
    for(let i=0;i<n;i++){
      const a=start+i;
      if(!mask[a])continue;
      const key=2*(height[a]-lo)+(a%2);
      if(stamps[key]===start+1 && card[key]!==row[i]){fixedHead=false;break;}
      stamps[key]=start+1;card[key]=row[i];
    }
    if(fixedHead){headOnly++;if(boundaryOnly.length<maxTrack)boundaryOnly.push(start);}
    if(valid && fixedHead){after++;passing.push(start);}
  }
  const orbit=[];
  for(const start of passing){
    const geometry=require('./separator_orbit.cjs')(mask.slice(start,start+n),row);
    if(geometry)orbit.push({start,geometry});
  }
  return {count,returnsOnly:before,headOnly,both:after,exampleStarts:passing,orbit,headOnlyExamples:boundaryOnly};
}
let seed=1474;
function random(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/2**32*n);}
function shuffle(x){for(let i=x.length-1;i>0;i--){const j=random(i+1);[x[i],x[j]]=[x[j],x[i]];}return x;}
function plant(start,n){
  const heads=shuffle(Array.from({length:83},(_,i)=>i));
  const readable=heads.slice(0,27), reserve=heads.slice(27);
  const moves=[readable.slice(0,26),readable.slice(26)].map(active=>{
    const row=Array.from({length:83},(_,i)=>i), remaining=shuffle(reserve.slice());
    for(const h of active){const j=remaining.pop();row[h]=j;row[j]=h;}
    const unpaired=shuffle(row.filter((v,i)=>v===i));
    while(unpaired.length>1){const a=unpaired.pop(),b=unpaired.pop();row[a]=b;row[b]=a;}
    return row;
  });
  let deck=shuffle(heads.slice());
  return [...text.slice(start,start+n)].map(c=>{
    const b=Number(c===' '),h=readable[b?26:c.toLowerCase().charCodeAt(0)-97];
    const v=deck[h];deck=moves[b].map(k=>deck[k]);return v;
  });
}
const out={corpusSHA256:hash(corpus),sourceSHA256:hash(source),codeSHA256:hash(fs.readFileSync(__filename)),orbitCodeSHA256:hash(fs.readFileSync(path.join(__dirname,'separator_orbit.cjs'))),frame:'full raw [0,n)',panels:{}};
for(const [name,row] of Object.entries(rows)){
  const start=random(text.length-row.length+1), generated=plant(start,row.length);
  const result={actual:scan(row),reversed:scan(row.slice().reverse()),plant:scan(generated),plantStart:start,plantOutputHash:hash(JSON.stringify(generated))};
  // Verify the exact planted offset directly with word cancellation, including separator-head consistency.
  let stack=[];
  const heads=new Map();
  for(let i=0;i<row.length;i++){
    const b=mask[start+i],s=stack.join('');
    if(b){if(heads.has(s))assert.equal(heads.get(s),generated[i]);heads.set(s,generated[i]);}
    if(stack.at(-1)===b)stack.pop();else stack.push(b);
  }
  assert(result.plant.orbit.some(item=>item.start===start));
  out.panels[name]=result;
  console.log(name,result.actual.returnsOnly,result.actual.headOnly,result.actual.both,result.actual.orbit.length,result.reversed.orbit.length,result.plant.orbit.length);
}
fs.writeFileSync(path.join(__dirname,'separator_shape_scan.json'),JSON.stringify(out,null,2));
