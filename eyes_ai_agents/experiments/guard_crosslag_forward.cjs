const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const raw=fs.readFileSync(path.join(__dirname,'../data/corpus.json')),rows=Object.values(JSON.parse(raw).full).map(r=>r.slice(1));
const source=fs.readFileSync(path.join(__dirname,'guard_crosslag_slots.json')),report=JSON.parse(source);
const key=JSON.parse(fs.readFileSync(path.join(__dirname,'stutter_fork_joint_key.json'))).key;
const N=83,bits=Array.from({length:N},(_,i)=>1n<<BigInt(i)),all=(1n<<83n)-1n;
function check(records,group){
 for(const [a,b,c] of records){
   const H=new Set(key.heads);
   const target=h=> ((h===0?(a===0?b:a===h?b:h):h)+82)%83;
   const badPair=(h,k)=>target(h)===k||target(k)===h;
   const readable=bits.map((_,i)=>![...H].some(h=>badPair(i,h))&&target(i)!==i);
   let shared=all;
   for(const row of group){
     let slots=bits.map(x=>x&shared);
     for(let t=0,last=row.lastIndexOf(c);t<=last;t++){
       if(row[t]===c){
         for(let h=0;h<N;h++)if(!readable[h])slots[h]=0n;
         if(a===0){slots[b]|=slots[0];slots[0]=0n;}
       }else{
         const fromA=slots[a],fromB=slots[b];
         slots[a]|=fromB;if(a!==0)slots[b]|=fromA;
       }
       slots.push(slots.shift());
     }
     shared=slots.reduce((a,b)=>a|b,0n);
     if(!shared)break;
   }
   assert.equal(shared,0n);
 }
 return records.length;
}
const east=rows.filter((_,m)=>m%2===0),west=rows.filter((_,m)=>m%2);
const counts=[check(report.test.examples,east.slice(0,4)),check(report.west.examples,west),check(report.eastReserve.examples,east)];
const cert=JSON.parse(fs.readFileSync(path.join(__dirname,'guard_crosslag_joint.json')));
assert.equal(report.test.fail.guard+counts.reduce((a,b)=>a+b,0)+cert.east.filter(v=>v.verified).length,3403);
console.log(counts);
fs.writeFileSync(path.join(__dirname,'guard_crosslag_forward.json'),JSON.stringify({counts,corpusSHA256:hash(raw),sourceSHA256:hash(source),codeSHA256:hash(fs.readFileSync(__filename))}));
