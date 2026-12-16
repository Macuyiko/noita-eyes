const fs=require("fs"),{Worker,isMainThread,workerData}=require("worker_threads");
const {pairs,groups,clocks,N,gaps}=require('./hold2_pack.json')
const idx=groups.map(g=>clocks[g[0][0]][g[0][1]])
const adj=Array.from({length:83},()=>[])
for(let g of groups)for(let [k,t,x] of g)for(let [l,u,y]of g)if(x!=y)adj[x].push([x,y,k,t,l,u])
let seen=new Set(),C=[]
for(let [k,t,r] of groups.map(g=>g[0])){
 if(seen.has(r))continue
 let xs=[r],edges=[];seen.add(r)
 for(let x of xs)for(let e of adj[x]){
   if(!seen.has(e[1])){xs.push(e[1]);seen.add(e[1])}
   edges.push(e)
 }
 let gs=groups.map((g,i)=>xs.includes(g[0][2])?i:-1).filter(i=>i>=0)
 C.push({xs,edges,gs})
}
C.sort((a,b)=>b.xs.length-a.xs.length)
let seed=1
function rand(){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0}
const mod=x=>(x+820)%82
const X=new Int16Array(83),bit=new Uint8Array(N),phase=clocks.map(v=>new Int16Array(v.length))
let mark=new Int32Array(82),tick=0
function template(a,d,w){
 let init=seed
 for(let i=12;i<N;i++)bit[i]=rand()&1
 for(let [L,R]of gaps){
   let n=L.length
   for(let i=0;i<n;i++){let j=rand()%(i+1);bit[R[i]]=bit[R[j]];bit[R[j]]=bit[L[i]]}
   if(n==6 && bit[R[0]]+bit[R[1]]+bit[R[2]]==bit[L[0]]+bit[L[1]]+bit[L[2]])return
 }
 // Subtract the common within-word class-count displacement, add it at exit.
 for(let k=0;k<4;k++){
   let p=0,b=clocks[k],q=phase[k]
   for(let t=1;t<b.length;t++){
     let z=b[t];q[t]=p;p=(p+a+d*(z<12?(z==11?w:0):bit[z]))%82
   }
 }
 X.fill(-1)
 for(let c of C){
   tick++
   X[c.xs[0]]=0;mark[0]=tick
   for(let [x,y,k,t,l,u]of c.edges){
     let pos=mod(X[x]+phase[l][u]-phase[k][t])
     if(X[y]<0){
       if(mark[pos]==tick)return
       X[y]=pos;mark[pos]=tick
     }else if(X[y]!=pos)return
   }
 }
 return {seed:init,x:X.slice(),y:groups.map(([[k,t,x]])=>mod(X[x]-phase[k][t])),b:idx.map(i=>bit[i])}
}
function bench(i,cap,goal){
 let [a,b]=pairs[i],d=mod(b-a);seed=10007+i
 let pool=Array.from({length:13},()=>[])
 for(let w=0;w<=12;w++)for(let n=0;n<cap&&pool[w].length<goal;n++){
   let z=template(a,d,w);if(z)pool[w].push(z)
 }
 return pool
}
if(isMainThread && process.argv[2]=='bench'){
 console.log(C.map(c=>[c.xs.length,c.gs.length]))
 for(let i of [0,1,2,3,4,10,20,25,42,70,83])console.log(pairs[i],bench(i,5000,32).map(v=>v.length).join(','))
}
const Xused=new Uint8Array(82),H=new Uint8Array(82),tmp=new Uint8Array(82)
const shifts=new Uint8Array(C.length),Y=new Uint8Array(39),B=new Uint8Array(39)
const bits=new Uint8Array(12),pfx=new Uint8Array(12)
function pack(z,d){
 for(let j=0;j<39;j++){
  const i=idx[j]
  Y[j]=i<12?mod(z.y[j]-(d*pfx[i])%82):z.y[j]
  B[j]=1+(i<12?bits[i]:z.b[j])
 }
 H.fill(0);Xused.fill(0)
 let n=0
 for(let j=0;j<C.length;j++){
  const {xs,gs}=C[j]
  tmp.fill(0)
  for(let g of gs){
    if(tmp[Y[g]]&&tmp[Y[g]]!=B[g])return 0
    tmp[Y[g]]=B[g]
  }
  let best=-1,score=-1,start=j?rand()%82:0
  next:for(let ii=0;ii<(j?82:1);ii++){
    let h=(start+ii)%82
    for(let x of xs)if(Xused[(z.x[x]+h)%82])continue next
    let s=0
    for(let g of gs){
      let b=H[(Y[g]+h)%82]
      if(b&&b!=B[g])continue next
      if(b)s++
    }
    if(s>score){best=h;score=s;if(s==gs.length)break}
  }
  if(best<0)return 0
  shifts[j]=best
  for(let x of xs)Xused[(z.x[x]+best)%82]=1
  for(let g of gs){let y=(Y[g]+best)%82;if(!H[y])n++;H[y]=B[g]}
 }
 return n
}
const labels=Array.from(seen).sort((a,b)=>a-b),size=1+4+labels.length
function run(i,goal,cap,attempts){
 let [a,b]=pairs[i],d=mod(b-a),pool=bench(i,cap,goal)
 let out=Buffer.alloc(4096*size),hist={}
 for(let w=0;w<4096;w++){
   let cnt=0
   for(let j=0;j<12;j++){bits[j]=(w>>(11-j))&1;pfx[j]=cnt;cnt+=bits[j]}
   if([[1,7],[2,10],[3,5],[3,8],[5,8]].some(([x,y])=>bits[x]!=bits[y]&&((y-x)*a+(pfx[y]-pfx[x])*d)%82==0))continue
   let options=pool[cnt],best=255,off=w*size
   for(let j=0;j<Math.min(attempts,options.length)&&best>20;j++){
     let z=options[j],n=pack(z,d)
     if(n&&n<best){
       best=n;out[off]=n;out.writeUInt32LE(z.seed>>>0,off+1)
       for(let q=0;q<C.length;q++)for(let x of C[q].xs)out[off+5+labels.indexOf(x)]=(z.x[x]+shifts[q])%82
     }
   }
   if(best==255)out[off]=255
   hist[best]=(hist[best]||0)+1
 }
 return {out,hist}
}
if(!isMainThread){
 let {goal,cap,attempts,step,start}=workerData
 for(let i=start;i<pairs.length;i+=step){
   let {out,hist}=run(i,goal,cap,attempts)
   fs.writeFileSync(__dirname+'/hold2_grid/'+i+'.bin',out)
   console.log(i,JSON.stringify(hist))
 }
}
if(isMainThread && process.argv[2]=='grid'){
 fs.mkdirSync(__dirname+'/hold2_grid',{recursive:true})
 let step=8
 for(let start=0;start<step;start++)new Worker(__filename,{workerData:{goal:128,cap:60000,attempts:128,step,start}})
}
if(isMainThread && process.argv[2]=='extra'){
 const file=__dirname+'/hold2_grid/66.bin',old=fs.readFileSync(file)
 const {out}=run(66,2048,2000000,2048)
 const hist={}
 for(let j=0;j<4096*size;j+=size){
   if(old[j]>26&&out[j]<old[j])out.copy(old,j,j,j+size)
   hist[old[j]]=(hist[old[j]]||0)+1
 }
 fs.writeFileSync(__dirname+'/hold2_grid/66extra.bin',old)
 console.log(hist)
}
