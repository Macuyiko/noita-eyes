const fs=require('fs')
let base=fs.readFileSync(__dirname+'/hold2_verify.cjs','utf8').split('let table=')[0]
let fn=fs.readFileSync(__dirname+'/hold2_bridge2.inc','utf8')
fn=fn.replace("if(j==opts.length){best=cnt;return}","if(j==opts.length){best=cnt;return}").replace("if(cap<0)return","if(best<=key.used||cap<0)return");let checks=[]
for(let [n,key]of Object.entries(require('./hold2_full.json'))){
 eval(base+fn+`
 for(let x of labels)X[x]=key.deck.indexOf(x)==82?key.deck.indexOf(66):key.deck.indexOf(x)
 H.fill(-1);z.fill(255)
 for(let k=0;k<4;k++){
   let p=0
   for(let t=1;t<clocks[k].length;t++){
     ph[k][t]=p
     let b=+key.tapes[names[k]][1][t-1],j=clocks[k][t]
     assert(z[j]==255||z[j]==b);z[j]=b;p=(p+1+41*b)%82
   }
 }
 for(let [k,t,x]of cells){
   let u=(82+X[x]-ph[k][t])%82
   assert.equal(u,key.tapes[names[k]][0][t-1])
   H[u]=z[clocks[k][t]]
 }
 assess([1,42],4,0,H.filter(x=>x>=0).length)
 let best=Number(Object.keys(stats)[0]);console.log(n,stats);assert(best<=+n)
 checks.push([n,best])`)
}
console.log(checks)
fs.writeFileSync(__dirname+'/hold2_bridge_control.json',JSON.stringify(checks))



