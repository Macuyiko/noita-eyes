const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const raw=fs.readFileSync(path.join(__dirname,'../data/corpus.json')),allRows=JSON.parse(raw).full;
const ref=fs.readFileSync(path.join(__dirname,'stutter_fork_joint_key.json')),key=JSON.parse(ref).key;
const rows=['E1','E2','E3','E4'].map(n=>allRows[n].slice(1)),N=83,bit=Array.from({length:N},(_,h)=>1n<<BigInt(h)),ALL=(1n<<83n)-1n;
function union(heads,a,b){
 function legal(xs){return xs.every(h=>!xs.includes(((h===0&&a===0?b:h)+82)%83));}
 if(!legal(heads))return 0n;
 return bit.reduce((m,v,h)=>legal([...heads,h])?m|v:m,0n);
}
function slots(rows,c,H,a,b){
 let valid=ALL;
 const U=bit[a],V=bit[b],M=U|V;
 for(const row of rows){
   let q=ALL;
   for(let t=row.length-1;t>=0;t--){
     const pred=((q<<1n)&ALL)|(q>>82n);
     if(c===row[t]){
       // Only head 0 invokes the swap. Its updated card exits from the
       // other endpoint when 0 is touched, or from the ordinary position.
       q=(pred&(H&~1n))|((pred&(a===0?V:1n))?1n:0n);
     }else{
       // A card at 0 that was not emitted cannot have been swapped.
       q=pred|((pred&M)?(M&~1n):0n);
     }
     if(!q)return 0n;
   }
   valid&=q;if(!valid)return 0n;
 }
 return valid;
}
function matching(ds){
 const owner=Array(N).fill(-1);
 function add(c,seen){
  for(let h=0;h<N;h++)if((ds[c]&bit[h])&&!seen[h]){
    seen[h]=true;
    if(owner[h]===-1||add(owner[h],seen)){owner[h]=c;return true;}
  }return false;
 }
 for(let c=0;c<N;c++)if(!add(c,Array(N).fill(false)))return false;
 return true;
}
const cards=[40,75,47,2,60,...Array.from({length:N},(_,i)=>i).filter(i=>![40,75,47,2,60].includes(i))];
function sweep(heads,pairs,panels=rows){
 const fail={guard:0,domain:0,matching:0},hits=[],examples=[];
 for(const [a,b] of pairs){
  const H=union(heads,a,b);if(!H){fail.guard++;continue;}
  const ds=[];let bad=null;
  for(const c of cards){ds[c]=slots(panels,c,H,a,b);if(!ds[c]){bad=c;break;}}
  if(bad!==null){fail.domain++;examples.push([a,b,bad]);}
  else if(!matching(ds))fail.matching++;
  else hits.push([a,b]);
 }
 return {fail,hits,examples};
}
const pairs=[];
for(let a=0;a<N;a++)for(let b=a+1;b<N;b++)pairs.push([a,b]);
const test=sweep(key.heads,pairs);
console.log(test.fail,test.hits.length);
const hard=union(key.heads,9,35);
const east=rows.map(r=>slots([r.slice(0,43)],40,hard,9,35));
assert(east.reduce((a,b)=>a&b,ALL)===0n);
const out={codeSHA256:hash(fs.readFileSync(__filename)),corpusSHA256:hash(raw),keySourceSHA256:hash(ref),raw:'full E1,E2,E3,E4 bodies only',emptyCertificate:east.map(x=>bit.flatMap((v,i)=>x&v?[i]:[])),test};
const west=['W1','W2','W3','W4'].map(n=>allRows[n].slice(1));
out.west=sweep(key.heads,test.hits,west);
const eastFive=[...rows,allRows.E5.slice(1)];
out.eastReserve=sweep(key.heads,out.west.hits,eastFive);
console.log('west',out.west.fail,out.west.hits.length,'east reserve',out.eastReserve.fail,out.eastReserve.hits.length);
// The fitted five-swap setup pairs up root labels. Intersect their actual
// east/west initial-slot domains instead of merely matching independently.
out.coupled=[];
for(const [a,b] of out.eastReserve.hits){
 const H=union(key.heads,a,b),ds=bit.map((_,c)=>slots(eastFive,c,H,a,b)&slots(west,key.setup[c],H,a,b));
 if(matching(ds))out.coupled.push([a,b]);
}
console.log('coupled',out.coupled);
fs.writeFileSync(path.join(__dirname,'guard_crosslag_slots.json'),JSON.stringify(out));
