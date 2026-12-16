const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const raw=fs.readFileSync(path.join(__dirname,'../data/corpus.json')),full=JSON.parse(raw).full;
const windows=['E1','E4'].map((n,i)=>full[n].slice(1,[25,21][i]));
for(const [n,i] of [['W1',0],['E2',0],['W4',1],['E5',1]]) assert.deepEqual(full[n].slice(1,1+windows[i].length),windows[i]);
const n=83, span=604800, starts=[1569283200,1602720000], R=new Uint32Array(344+82*9);
const pos=Array.from({length:9},()=>new Uint8Array(n)),deck=new Uint8Array(n);
function generate(seed){
 R[0]=seed;
 for(let i=1;i<31;i++)R[i]=16807*R[i-1]%2147483647;
 for(let i=31;i<34;i++)R[i]=R[i-31];
 for(let i=34;i<R.length;i++)R[i]=R[i-31]+R[i-3];
 let k=344;
 for(const p of pos){
   for(let i=0;i<n;i++)deck[i]=i;
   for(let i=82;i>0;i--){const j=(R[k++]>>>1)%(i+1),v=deck[i];deck[i]=deck[j];deck[j]=v;}
   for(let i=0;i<n;i++)p[deck[i]]=i;
 }
}
const mod=x=>x<0?x+83:x;
const table=new Uint8Array(n*n);
function histogram(a,b,c){
 let largest=0;
 for(let x=0;x<n;x++){
   const k=mod(b[x]-a[x])*n+mod(c[x]-a[x]);
   largest=Math.max(largest,++table[k]);
 }
 // Clear touched cells, including collisions, without traversing the entire table.
 for(let x=0;x<n;x++)table[mod(b[x]-a[x])*n+mod(c[x]-a[x])]=0;
 return largest;
}
function prefix(k,w){
 const labels=new Set();
 for(let i=0;i<w.length;i++){labels.add(w[i]);if(labels.size>k)return i;}
 return w.length;
}
generate(1);assert.equal(R[344]>>>1,1804289383);
for(const [a,b,c] of [[0,1,2],[6,7,8]]){
 const counts=new Map();
 for(let x=0;x<n;x++){
   const key=[mod(pos[b][x]-pos[a][x]),mod(pos[c][x]-pos[a][x])].join('/');
   counts.set(key,1+(counts.get(key)||0));
 }
 assert.equal(histogram(pos[a],pos[b],pos[c]),Math.max(...counts.values()));
}
// A generating control with known arbitrary cuts and nontrivial card labels.
const shifted=(p,k)=>p.map(x=>(x+k)%n);
const control=[pos[0],shifted(pos[0],19),shifted(pos[0],57)];
assert.equal(histogram(...control),83);
const makeCounts=()=>Array(n+1).fill(0);
const first=makeCounts(),reserve=makeCounts(),joint={},bestSeeds=[];
let best=0;
const paired={two:0,three:0,positiveSeeds:[]};
function sharedNames(){
 const a=[],b=[];
 for(let x=0;x<n;x++){
   a.push(mod(pos[1][x]-pos[0][x])*n+mod(pos[2][x]-pos[0][x]));
   b.push(mod(pos[7][x]-pos[6][x])*n+mod(pos[8][x]-pos[6][x]));
 }
 // A pair sharing both signatures can represent 66 and 5 in either order.
 const seen=new Map();let two=false;
 for(let y=0;y<n;y++){
   const key=a[y]*n*n+b[y],prev=seen.get(key)||[];
   for(const x of prev){
     two=true;
     for(let c=0;c<n;c++)if(c!==x&&c!==y&&a[c]===a[x]){
       for(let d=0;d<n;d++)if(d!==c&&d!==x&&d!==y&&b[d]===b[x])return 3;
     }
   }
   prev.push(y);seen.set(key,prev);
 }
 return two?2:1;
}
for(const start of starts)for(let seed=start;seed<start+span;seed++){
 generate(seed);
 const k=histogram(pos[0],pos[1],pos[2]),h=histogram(pos[6],pos[7],pos[8]);
 if(k>=2&&h>=2){
   const match=sharedNames();
   if(match>=2){paired.two++;paired.positiveSeeds.push(seed);}
   if(match===3)paired.three++;
 }
 first[k]++;reserve[h]++;joint[k+','+h]=(joint[k+','+h]||0)+1;
 if(k>best){best=k;bestSeeds.length=0;}
 if(k===best)bestSeeds.push({seed,training:k,reserve:h});
}
const out={codeSHA256:hash(fs.readFileSync(__filename)),corpusSHA256:hash(raw),starts,span,windowRaw:[[1,25],[1,21]],training:first,reserve,joint,bestSeeds,best,trainingPrefix:prefix(best,windows[0]),reservePrefix:prefix(reserve.findLastIndex(x=>x>0),windows[1]),paired,control:83};
console.log(JSON.stringify({first:first.slice(0,10),reserve:reserve.slice(0,10),bestSeeds,paired:[paired.two,paired.three],trainingPrefix:out.trainingPrefix,reservePrefix:out.reservePrefix}));
fs.writeFileSync(path.join(__dirname,'entry_deck_agreement.json'),JSON.stringify(out,null,2));
