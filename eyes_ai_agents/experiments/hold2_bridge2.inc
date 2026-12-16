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
function assess(pair,i,word,n){
 const opts=[]
 const bump=k=>stats[k]=(stats[k]||0)+1
 for(let [k,t,e]of bridges){
   let a=[],add=[],uniq=new Set()
   function paths(u,rot){
     if(u==e){
       if(rot==ph[k][e]){
         let v=add.slice().sort((x,y)=>x-y),key=v.toString()
         if(!uniq.has(key)){uniq.add(key);a.push(v)}
       }
       return
     }
     let x=tokens[k][u],h=covered.has(x)?(X[x]-rot+82)%82:-1
     for(let c=0;c<=1;c++){
       if(h>=0&&H[h]>=0&&H[h]!=c)continue
       let fresh=h>=0&&H[h]<0
       if(fresh){H[h]=c;add.push(h*2+c)}
       paths(u+1,(rot+pair[c])%82)
       if(fresh){add.pop();H[h]=-1}
     }
   }
   paths(t+1,(ph[k][t]+pair[z[clocks[k][t]]])%82)
   if(!a.length){bump('impossible');return}
   if(!uniq.has(''))opts.push(a)
 }
 opts.sort((a,b)=>a.length-b.length)
 let best=83,cap=1000000
 function solve(j,cnt){
   if(--cap<0||cnt>=best)return
   if(j==opts.length){best=cnt;return}
   for(let v of opts[j]){
      let set=[],ok=true
      for(let x of v){
        let h=x>>1,c=x&1
        if(H[h]<0){set.push(h);H[h]=c}
        else if(H[h]!=c){ok=false;break}
      }
      if(ok)solve(j+1,cnt+set.length)
      for(let h of set)H[h]=-1
      if(cap<0)return
   }
 }
 solve(0,n)
 bump(cap<0?'cap':best==83?'impossible':best)
 if(best<=41)winners.push([i,word,best])
}
