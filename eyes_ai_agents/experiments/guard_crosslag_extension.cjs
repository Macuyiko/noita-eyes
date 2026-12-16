const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const raw=fs.readFileSync(path.join(__dirname,'../data/corpus.json')),rs=Object.values(JSON.parse(raw).full).map(r=>r.slice(1));
const src=fs.readFileSync(path.join(__dirname,'stutter_fork_joint_key.json')),key=JSON.parse(src).key;
const N=83, mod=x=>(x+N)%N;
function options(heads,slots){
 // Exact union of all extensions with the special head fixed at 0.
 const guard=hh=>hh.every(h=>{
   const s=h===0&&slots.includes(h)?slots[1-slots.indexOf(h)]:h;
   return !hh.includes(mod(s-1));
 });
 assert(guard(heads));
 return Array.from({length:N},(_,h)=>h).filter(h=>guard([...new Set([...heads,h])]));
}
function domains(rows,setup,heads,slots,depth){
 const [a,b]=slots,ok=Array.from({length:N},(_,i)=>heads.includes(i)),inf=30000;
 const ds=Array.from({length:N},()=>Array(N).fill(0));
 for(let m=0;m<rows.length;m++)for(let c=0;c<N;c++){
   const symbol=m%2?setup[c]:c;
   let next=new Int16Array(N),now=new Int16Array(N);
   for(let t=Math.min(depth,rows[m].length)-1;t>=0;t--){
     const emit=rows[m][t]===symbol;
     for(let h=0;h<N;h++){
       if(emit&&!ok[h]){now[h]=inf;continue;}
       const no=next[mod(h-1)];
       const target=h===a?b:h===b?a:h;
       const yes=Math.min(inf,next[mod(target-1)]+(target!==h?1:0));
       // When emitted, the tracked card's head fixes the class. If un-emitted
       // at 0, the trigger card cannot have been read.
       now[h]=emit?(h===0?yes:no):h===0?no:Math.min(no,yes);
     }
     [now,next]=[next,now];
   }
   for(let r=0;r<N;r++)ds[c][r]=Math.min(inf,ds[c][r]+next[r]);
 }
 return ds;
}
function match(ds){
 const owner=Array(N).fill(-1);
 function add(c,seen){
   for(let h=0;h<N;h++)if(ds[c][h]<30000&&!seen[h]){
     seen[h]=true;
     if(owner[h]<0||add(owner[h],seen)){owner[h]=c;return true;}
   }return false;
 }
 for(let c=0;c<N;c++)if(!add(c,Array(N).fill(false)))return null;
 return owner;
}
let rng=1485;
const rand=n=>(rng=(Math.imul(rng,1664525)+1013904223)>>>0,Math.floor(rng*n/2**32));
const plant=rs.map((row,m)=>{
 let d=key.deck.map(c=>m%2?key.setup[c]:c);
 return row.map(()=>{
  const h=key.heads[rand(key.heads.length)],v=d[h],[a,b]=key.slots;
  if(h===0)[d[a],d[b]]=[d[b],d[a]];
  d=d.slice(1).concat(d[0]);return v;
 });
});
const probe=(rows,heads,depth)=>{
 const ds=domains(rows,key.setup,heads,key.slots,depth),empty=[];
 ds.forEach((v,c)=>{if(v.every(x=>x===30000))empty.push(c);});
 return {matching:!!match(ds),empty,ds};
};
const extensions=options(key.heads,key.slots),positive=probe(plant,extensions,140);
assert(positive.matching&&key.deck.every((c,h)=>positive.ds[c][h]<30000));
const out={codeSHA256:hash(fs.readFileSync(__filename)),sourceSHA256:hash(src),corpusSHA256:hash(raw),plantSHA256:hash(JSON.stringify(plant)),extensions,tests:{}};
for(const [name,rows] of [['firstEight',rs.slice(0,8)],['eastOnly',rs.slice(0,8).map((r,m)=>m%2?[]:r)]]){
 const full=probe(rows,extensions,140);
 out.tests[name]={full:{matching:full.matching,empty:full.empty}};
 if(!full.matching){
   let lo=0,hi=Math.max(...rows.map(r=>r.length));
   while(hi-lo>1){let mid=(lo+hi)>>1;if(probe(rows,extensions,mid).matching)lo=mid;else hi=mid;}
   const q=probe(rows,extensions,hi);
   out.tests[name].earliestFailDepth=hi;out.tests[name].firstEmpty=q.empty;
 }
}
console.log(extensions.length,JSON.stringify(out.tests));
fs.writeFileSync(path.join(__dirname,'guard_crosslag_extension.json'),JSON.stringify(out));
