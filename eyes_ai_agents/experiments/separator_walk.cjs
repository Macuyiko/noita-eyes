const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..');
const raw=fs.readFileSync(path.join(root,'data/corpus.json')), corpus=JSON.parse(raw);
const rows=corpus.names.map(n=>corpus.full[n]);
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
function openings(rows,n){
 const fits=[];
 for(let u=0;u<n;u++)for(let v=0;v<n;v++){
   const ordinary=[new Set(),new Set()],first=[];
   for(const row of rows){
     let t=0;
     while(t<row.length && row[t]!==[u,v][t%2]){ordinary[t%2].add(row[t]);t++;}
     first.push(t);
   }
   const [e,o]=ordinary;
   if([...e].some(c=>o.has(c)) || [u,v].some(c=>e.has(c)||o.has(c)))continue;
   if(2*Math.max(e.size,o.size)+(u===v?1:2)>n)continue;
   fits.push({u,v,first});
 }
 return fits;
}
function walk(rows,depth,cap){
 const start=depth+2,pos=new Int32Array(rows.length).fill(start),offsetParity=start%2;
 const order=[];
 for(let t=0;t<depth;t++)rows.forEach((r,m)=>{if(t<r.length)order.push([m,r[t]]);});
 const sep=new Int16Array(2*depth+5).fill(-1),ord=Array.from(sep,()=>new Set());
 let nodes=0;
 function dfs(k){
   if(k===order.length)return true;
   if(++nodes>cap)return null;
   const [m,c]=order[k],s=pos[m],dir=(s%2===offsetParity)?1:-1,a=s+dir,b=s-dir;
   // The separator card at the B-neighbour is currently in reserve.
   if(sep[b]===c)return false;
   if(sep[s]!==c && sep[a]!==c && !ord[a].has(c)){
     const fresh=!ord[s].has(c);
     ord[s].add(c);pos[m]=a;
     const r=dfs(k+1);
     if(r!==false)return r;
     pos[m]=s;if(fresh)ord[s].delete(c);
   }
   if((sep[s]===-1||sep[s]===c) && !ord[s].has(c) && !ord[a].has(c) && !ord[b].has(c)){
     const old=sep[s];sep[s]=c;pos[m]=b;
     const r=dfs(k+1);
     if(r!==false)return r;
     pos[m]=s;sep[s]=old;
   }
   return false;
 }
 const status=dfs(0);
 return {depth,nodes,status:status===null?'capped':status?'compatible':'excluded'};
}
function constrainedWalk(rows,depth,cap,u,v){
 const start=depth+2,pos=rows.map(()=>start),time=rows.map(()=>0);
 const sep=new Int16Array(2*depth+5).fill(-1),ord=Array.from(sep,()=>new Set());
 sep[start]=u;sep[start+1]=v;
 let nodes=0;
 function dfs(){
   if(++nodes>cap)return null;
   let choice=null;
   for(let m=0;m<rows.length;m++){
     if(time[m]>=depth||time[m]===rows[m].length)continue;
     const s=pos[m],c=rows[m][time[m]],dir=(s%2===start%2)?1:-1,a=s+dir,b=s-dir;
     const ordinary=sep[b]!==c && sep[s]!==c && sep[a]!==c && !ord[a].has(c);
     const space=sep[b]!==c && (sep[s]===-1||sep[s]===c) && !ord[s].has(c) && !ord[a].has(c) && !ord[b].has(c);
     if(!ordinary&&!space)return false;
     const score=(ordinary&&space?10000:0)+time[m];
     if(choice===null||score<choice.score)choice={m,s,c,a,b,ordinary,space,score};
   }
   if(!choice)return true;
   const {m,s,c,a,b,ordinary,space}=choice;
   for(const trigger of [false,true]){
     if(trigger?!space:!ordinary)continue;
     const old=sep[s],fresh=!ord[s].has(c);
     if(trigger)sep[s]=c;else ord[s].add(c);
     pos[m]=trigger?b:a;time[m]++;
     const r=dfs();if(r!==false)return r;
     pos[m]=s;time[m]--;sep[s]=old;if(!trigger&&fresh)ord[s].delete(c);
   }
   return false;
 }
 const status=dfs();
 return status===null?'capped':status?'compatible':'excluded';
}
let rng=1475;
function rand(n){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return Math.floor(rng/2**32*n);}
function shuffle(x){for(let i=x.length-1;i>0;i--){const j=rand(i+1);[x[i],x[j]]=[x[j],x[i]];}return x;}
function plant(n=83,k=27){
 const ids=Array.from({length:n},(_,i)=>i),initial=shuffle(ids.slice()),heads=shuffle(ids.slice()).slice(0,k);
 const reserve=ids.filter(i=>!heads.includes(i));
 const moves=[heads.slice(1),[heads[0]]].map(active=>{
   const p=ids.slice(),pool=shuffle(reserve.slice());
   for(const h of active){const j=pool.pop();p[h]=j;p[j]=h;}
   const free=shuffle(ids.filter(i=>p[i]===i));
   while(free.length>1){const i=free.pop(),j=free.pop();p[i]=j;p[j]=i;}
   return p;
 });
 const rs=rows.map((r,m)=>{
   let d=initial.slice();
   return r.map((_,t)=>{
     const h=heads[(m===0 || rand(6))?1+rand(k-1):0],c=d[h];
     d=moves[Number(h===heads[0])].map(i=>d[i]);return c;
   });
 });
 const fits=openings(rs,n);
 assert(fits.some(x=>x.u===initial[heads[0]] && x.v===initial[moves[0][heads[0]]] && x.first[0]===rs[0].length));
 return {rs,truePair:[initial[heads[0]],initial[moves[0][heads[0]]]],keyHash:hash(JSON.stringify([initial,heads,moves]))};
}
const generated=plant();
assert(openings([[0,1,0],[2,3,2]],6).some(x=>x.u===4&&x.v===5&&x.first.every(n=>n===3)));
const tiny=Array.from({length:24},()=>{
 const rs=Array.from({length:3},()=>Array.from({length:7},()=>rand(5)));
 const u=rand(5),v=rand(5),status=constrainedWalk(rs,7,500000,u,v);
 assert.notEqual(status,'capped');
 return {rs,u,v,status};
});
const output={tiny,corpusSHA256:hash(raw),codeSHA256:hash(fs.readFileSync(__filename)),plantRows:generated.rs,plantTruePair:generated.truePair,plantKeySHA256:generated.keyHash,panels:corpus.names};
for(const [name,rs] of [['raw0',rows],['raw1',rows.map(r=>r.slice(1))],['plant',generated.rs]]){
 const fits=openings(rs,83),histories=new Set(fits.map(x=>x.first.join(','))),runs=[];
 for(const d of [8,12,16,20,24,32,48,80,140]){
   const result=walk(rs,d,3000000);runs.push(result);
   console.log(name,d,result.status,result.nodes);
   if(result.status!=='compatible')break;
 }
 if(name==='plant')assert(!runs.some(x=>x.status==='excluded'));
 const filtered=[];
 for(const pair of fits){
   const status=constrainedWalk(rs,32,100000,pair.u,pair.v);
   if(status!=='excluded')filtered.push([pair.u,pair.v,status]);
 }
 if(name==='plant')assert(filtered.some(([u,v])=>u===generated.truePair[0]&&v===generated.truePair[1]));
 console.log(name,'joint',fits.length,filtered.length,filtered.filter(x=>x[2]==='capped').length);
 output[name]={filtered,filterDepth:32,capPerPair:100000,pairs:fits.length,histories:histories.size,maxShortest:Math.max(...fits.map(x=>Math.min(...x.first))),runs,openings:fits};
}
fs.writeFileSync(path.join(__dirname,'separator_walk.json'),JSON.stringify(output));
