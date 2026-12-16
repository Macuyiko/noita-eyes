const fs=require('fs'),crypto=require('crypto'),assert=require('assert')
const input=require('./hold2_pack.json'),D=require('../data/corpus.json').full
const {pairs,groups,clocks,N,gaps}=input, names=['W1','E2','E4','W4']
function sha(x){return crypto.createHash('sha256').update(x).digest('hex')}
const tokens=names.map(k=>{
 let d=Array.from({length:83},(_,i)=>i),out=[null,null],top=D[k][1]
 d[top]=-1
 for(let c of D[k].slice(2)){
  let pos=d.indexOf(c);assert(pos>=0);out.push(pos);d[pos]=top;top=c
 }
 return out
})
const cells=groups.flat()
for(let [k,t,x]of cells)assert.equal(tokens[k][t],x)
const labels=Array.from(new Set(cells.map(c=>c[2]))).sort((a,b)=>a-b)
let size=5+labels.length,hist={},hashes={},counts=[],all=Array(4096).fill(0)
let checked=0,yes=0,no=0,bad=0,unc=0
let raw=fs.readFileSync(__dirname+'/hold2_clock.bin'),o=0,grid={}
for(let x=0;x<=30;x++)for(let y=0;y<=35;y++)if(x-y<=18&&y-x<=23)for(let z=-6;z<=11;z++)grid[[x,y,z]]=o++
let state=0
function next(){state^=state<<13;state^=state>>>17;state^=state<<5;return state>>>0}
let z=new Uint8Array(N),X=new Int16Array(83),H=new Int16Array(82),ph=clocks.map(v=>new Int16Array(v.length))
let table=require('./hold2_sched.json').words
for(let [i,pair]of pairs.entries()){
 const name=i==66?'66extra':i.toString(),buf=fs.readFileSync(__dirname+'/hold2_grid/'+name+'.bin')
 assert.equal(buf.length,4096*size);hashes[name]=sha(buf)
 const bins={}
 for(let word=0;word<4096;word++){
  let off=word*size,n=buf[off]
  for(let j=0;j<12;j++)z[j]=word>>(11-j)&1
  let q=0,ok=true
  for(let j=0;j<12;j++){
   ph[0][j]=q
   for(let h=0;h<j;h++)if(tokens[0][40+h]==tokens[0][40+j] && ph[0][h]==q && z[h]!=z[j])ok=false
   q=(q+pair[z[j]])%82
  }
  assert.equal(!n,!ok)
  if(!n)continue
  assert(n<=26)
  state=buf.readUInt32LE(off+1)
  for(let j=12;j<N;j++)z[j]=next()&1
  for(let [left,right]of gaps)for(let j=0;j<left.length;j++){
    let u=next()%(j+1);z[right[j]]=z[right[u]];z[right[u]]=z[left[j]]
  }
  for(let k=0;k<4;k++){
    let rot=0
    for(let t=1;t<clocks[k].length;t++){ph[k][t]=rot;rot=(rot+pair[z[clocks[k][t]]])%82}
  }
  let used=new Set()
  for(let j=0;j<labels.length;j++){
    let v=buf[off+5+j];assert(v<82);used.add(v);X[labels[j]]=v
  }
  assert.equal(used.size,labels.length)
  H.fill(-1);let num=0
  for(let g of groups){
    let h=-1
    for(let [k,t,x]of g){
      let u=(82+X[x]-ph[k][t])%82
      assert(h<0||u==h);h=u
      let cls=z[clocks[k][t]]
      if(H[h]<0){num++;H[h]=cls}
      assert.equal(H[h],cls)
      if(clocks[k][t]<12)assert.equal(cls,word>>(11-clocks[k][t])&1)
    }
  }
  if(pair[1]-pair[0]!=41){
   let count=(k,l,r)=>clocks[k].slice(l,r).reduce((s,c)=>s+z[c],0)
   let x=count(0,40,70),y=count(1,45,80),f=count(1,1,45)-count(0,1,40)
   let j=z[clocks[1][44]]-z[clocks[0][39]],k=z[clocks[3][99]]-z[clocks[2][96]]
   let m=raw.readUInt16LE(2*((i-(i>pairs.findIndex(([a,b])=>b-a==41)))*o+grid[[x,y,f]]))&511
   assert(m & 1<<(3*(j+1)+k+1))
   let h=(l,t)=>(X[tokens[l][t]]+82-ph[l][t])%82
   assert.equal(h(0,32)==h(1,37),j==0)
   assert.equal(h(2,71)==h(3,74),k==0)
   if(!(m&56))no++;else if(!(m&455))yes++;else unc++
   if(h(0,32)==h(1,37)&&z[clocks[0][32]]!=z[clocks[1][37]])bad++
   checked++
  }
  assert.equal(num,n);all[word]++
  hist[n]=(hist[n]||0)+1;bins[n]=(bins[n]||0)+1
 }
 assert.equal(Object.values(bins).reduce((a,b)=>a+b),table['('+pair.join(', ')+')'])
 counts.push({pair,bins})
}
console.log({checked,yes,no,unc,bad})
fs.writeFileSync(__dirname+'/hold2_clock_charts.json',JSON.stringify({checked,yes,no,unc,bad,hashes}))