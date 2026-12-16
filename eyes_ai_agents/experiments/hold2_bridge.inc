const bridges=[]
for(let k=0;k<4;k++){
 let tt=cells.filter(c=>c[0]==k).map(c=>c[1]).sort((a,b)=>a-b)
 for(let j=1;j<tt.length;j++){
  const t=tt[j-1],end=tt[j]
  if(end>t+1)bridges.push([k,t,end])
 }
}
bridges.sort((a,b)=>a[2]-a[1]-b[2]+b[1])
const covered=new Set(labels),stats={},winners=[]
function check(pair,n,K,full,cap){
 const avail=new Uint8Array(82);for(let x of labels)avail[X[x]]=1
 const placed=new Uint8Array(83);for(let x of labels)placed[x]=1
 let budget=cap
 const reach=Array.from({length:13},()=>new Uint8Array(82))
 for(let i=0;i<13;i++)for(let a=0;a<=i;a++)reach[i][(pair[0]*a+pair[1]*(i-a))%82]=1
 function nextgap(j){
  if(j==bridges.length)return 1
  const [k,t,e]=bridges[j]
  return walk(j,k,t+1,e,(ph[k][t]+pair[z[clocks[k][t]]])%82)
 }
 function walk(j,k,t,e,r){
  if(--budget<0)return -1
  if(!reach[e-t][(ph[k][e]-r+82)%82])return 0
  if(t==e)return nextgap(j+1)
  const x=tokens[k][t]
  if(placed[x]){
    let h=(X[x]-r+82)%82
    if(H[h]>=0)return walk(j,k,t+1,e,(r+pair[H[h]])%82)
    if(n>=K)return 0
    n++
    for(let b=0;b<=1;b++){
      H[h]=b
      let q=walk(j,k,t+1,e,(r+pair[b])%82)
      if(q){if(q<0){H[h]=-1;n--}return q}
    }
    H[h]=-1;n--;return 0
  }
  if(!full){
    let u=walk(j,k,t+1,e,(r+pair[0])%82)
    return u||walk(j,k,t+1,e,(r+pair[1])%82)
  }
  for(let f=0;f<=1;f++){
   if(f&&n>=K)break
   for(let h=0;h<82;h++){
    if((H[h]<0)!=!!f)continue
    let pos=(h+r)%82;if(avail[pos])continue
    X[x]=pos;placed[x]=1;avail[pos]=1
    let q=walk(j,k,t,e,r)
    if(q==1)return 1
    placed[x]=0;avail[pos]=0
    if(q<0)return -1
   }
  }
  return 0
 }
 return nextgap(0)
}
function assess(pair,i,word,n){
 const orig=H.slice()
 let r=check(pair,n,82,false,2500)
 H.set(orig)
 const bump=k=>stats[k]=(stats[k]||0)+1
 bump('loose'+r)
 if(!r)return
 for(let k of [26,30,37,41]){
   let m=check(pair,n,k,false,2500)
   H.set(orig);bump('k'+k+'_'+m)
 }
}
