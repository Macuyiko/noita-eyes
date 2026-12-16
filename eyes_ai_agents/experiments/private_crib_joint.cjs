const fs = require('node:fs');
const crypto = require('node:crypto');
const vm = require('node:vm');
const hash = data => crypto.createHash('sha256').update(data).digest('hex');
const original = fs.readFileSync(process.argv[2]);
if (hash(original) !== '50b177a1e79f7890c95ae19aaaff7da4de42d80452e669457c5de92b9bf41203') throw Error('checker version');
let code = original.toString();
for (const [from,to] of [
  ['const nStates = 1 + lens', 'const nStates = names.length + lens'],
  ['let sid = 0;', 'let sid = names.length - 1;'],
  ['let prev = 0;', 'let prev = m;'],
]) {
  if(code.split(from).length !== 2) throw Error(from);
  code = code.replace(from,to);
}
const scope = {};
vm.runInNewContext(code,scope);
const closure = scope.EyeCrib.closure;
const corpus = fs.readFileSync('data/corpus.json');
const full = JSON.parse(corpus).full;
const pt = {E4:'ThereisnoGoodthatcanbegotfromobjectsintheworld.Forallthethingsthatfallbeneaththeeyeareimage-thingsandpicturesasitwere;', E1:'Sublimethatwhichisthelowest,andmakethatwhichisthehighest,thelowest.'};
const ct = {E4:full.E4.slice(1), E1:full.E1.slice(32)};
const names = Object.keys(pt);
for(const n of names) if(pt[n].length !== ct[n].length) throw Error(n);
const letters = [...new Set(Object.values(pt).join(''))].sort();
function groups(seed) {
  const g = ['',''];
  for(const c of letters) g[parseInt(hash('eyes-class-'+seed+c).slice(0,2),16)>>7] += c;
  return g;
}
const planted = {};
for(const [i,n] of names.entries()){
  let deck = Array.from({length:83},(_,j)=>(j+17*i)%83);
  planted[n] = [...pt[n]].map(c=>{
    const value = deck[letters.indexOf(c)];
    const cut = groups(129)[0].includes(c)?2:5;
    deck = deck.slice(cut).concat(deck.slice(0,cut));
    if(cut===5) [deck[2],deck[20]]=[deck[20],deck[2]];
    return value;
  });
}
// Cycle only E1's own letters, retaining its alphabet and internal equality pattern.
const e1letters = [...new Set(pt.E1)].sort();
const renamed = [...pt.E1].map(c=>e1letters[(e1letters.indexOf(c)+1)%e1letters.length]).join('');
const runs = {};
for(const [label,text,data] of [
  ['target',pt,ct],
  ['rotate17',Object.fromEntries(names.map(n=>[n,pt[n].slice(17)+pt[n].slice(0,17)])),ct],
  ['renamedE1',{...pt,E1:renamed},ct],
  ['plant',pt,planted],
]){
  const pass = (ns,g) => !closure(text,data,ns,g);
  const counts = {E4:0,E1:0,bothSeparate:0,joint:0};
  const jointSeeds = [];
  for(let seed=0;seed<128;seed++){
    const g=groups(seed);
    const a=pass(['E4'],g), b=pass(['E1'],g), joint=pass(names,g);
    if(joint && !(a&&b)) throw Error('monotonicity');
    counts.E4+=a; counts.E1+=b; counts.bothSeparate+=a&&b; counts.joint+=joint;
    if(joint) jointSeeds.push(seed);
  }
  runs[label]={counts,jointSeeds,singletons:pass(names,[]),one:pass(names,[letters.join('')])};
}
if(closure(pt,planted,names,groups(129))) throw Error('plant recovery');
console.log(JSON.stringify({corpusSHA256:hash(corpus),checkerSHA256:hash(original),plantSHA256:hash(JSON.stringify(planted)),raw:{E4:[1,119],E1:[32,99]},runs},null,2));
