const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const raw=fs.readFileSync(path.join(__dirname,'../data/corpus.json')),rr=JSON.parse(raw).full;
const rows=['E1','W1','E4','E5'].map((n,i)=>rr[n].slice(1,i<2?50:43));
const prior=JSON.parse(fs.readFileSync(path.join(__dirname,'stutter_one_fork_joint.json'))).fixedEarly;
const p=Array.from({length:83},(_,i)=>i);
for(const [x,y] of prior.setup)[p[x],p[y]]=[y,x];
const mod=x=>(x+166)%83,f=prior.fork;
const late=[];
for(let t=0;t<42;t++){
 if(rows[2][t]===rows[3][t])continue;
 const options=new Set();
 for(let i=t+1;i<42;i++)if(rows[2][i]!==rows[3][i])options.add([rows[2][i],rows[3][i]].sort((a,b)=>a-b).join(','));
 for(const pair of options){
   const [u,v]=pair.split(',').map(Number);
   const misses=rows[2].filter((c,i)=>(i>t?(c===u?v:c===v?u:c):c)!==rows[3][i]).length;
   if(misses===10)late.push([t,u,v]);
 }
}
const occ=Array.from({length:83},()=>[]);
rows.forEach((r,m)=>r.forEach((x,t)=>occ[m===1?p[x]:x].push([m,t])));
const candidates=[];let total=0,survive=0,rng=1484;
function exchange(x,a,b){return x===a?b:x===b?a:x;}
for(let early=2;early<=6;early++)for(const first of [0,1])for(let a=0;a<83;a++)for(let b=0;b<83;b++){
 if(a===b)continue;
 // Ordered endpoints orient the first fork's known label transposition.
 const ar=mod(a+early),br=mod(b+early);
 const fixed=[[p[prior.swap[0]],mod(a+f)],[p[prior.swap[1]],mod(b+f)],[first?p[rows[1][f]]:rows[0][f],f],[rows[2][early],early]];
 for(const [t,u,v] of late)for(const branch of [2,3])for(const flip of [false,true]){
   total++;
   const pins=[...fixed,[u,exchange(mod((flip?b:a)+t),ar,br)],[v,exchange(mod((flip?a:b)+t),ar,br)],[rows[branch][t],exchange(t,ar,br)]];
   if(pins.some(([c,h],j)=>pins.slice(0,j).some(([d,k])=>(c===d)!==(h===k))))continue;
   const used=new Set([0]);let ok=true;
   for(const [c,z] of pins){
     for(const [m,i] of occ[c]){
       let x=z;
       if(m>=2&&i>early)x=exchange(x,ar,br);
       const special=m===first?f:m===branch?t:-1;
       if(special>=0&&i>special)x=exchange(x,mod(a+special),mod(b+special));
       const h=mod(x-i),trigger=(m>=2&&i===early)||i===special;
       if((h===0)!==trigger || used.has(mod(h+1)) || used.has(mod(h-1))){ok=false;break;}
       used.add(h);
     }
     if(!ok)break;
   }
   if(!ok)continue;
   const exit=mod(exchange(0,a,b)-1);if(used.has(exit))continue;
   survive++;
   rng=(Math.imul(rng,1664525)+1013904223)>>>0;
   const index=survive<=128?survive-1:Math.floor(rng*survive/2**32);
   if(index<128)candidates[index]={early,first,a,b,t,branch,pins};
 }
}
console.log(total,survive);
fs.writeFileSync(path.join(__dirname,'stutter_fork_early.json'),JSON.stringify({corpusSHA256:hash(raw),codeSHA256:hash(fs.readFileSync(__filename)),total,survive,candidates,prior}));
