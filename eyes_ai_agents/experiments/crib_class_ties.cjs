const legacy = require('node:fs').readFileSync('experiments/private_crib_joint.cjs','utf8');
if (!legacy.includes('const runs = {};')) throw Error('missing setup');
eval(legacy.split('const runs = {};')[0] + '\n' + '(' + main.toString() + ')()');

function main() {
  const motifs = JSON.parse(fs.readFileSync('experiments/three_slot_local_words/result.json')).motifs;
  function words(prefix, max, out) {
    if(prefix.length === 6) { out.push(prefix); return; }
    for(let i=0;i<=max+1;i++) words(prefix+i,Math.max(i,max),out);
  }
  const patterns=[];
  words('',-1,patterns);
  const local={};
  for(const [key,record] of Object.entries(motifs)) {
    const [n,i]=record.windows[0];
    const c={A:full[n].slice(i,i+6)};
    const kept=patterns.filter(w=>!closure({A:w},c,['A'],[]));
    if(Object.keys(record.witnesses).some(w=>!kept.includes(w))) throw Error('false exclusion');
    local[key]=[kept.length,Object.keys(record.witnesses).length];
  }
  function cores(text) {
    const pass=(g,ns=names)=>!closure(text,ct,ns,g);
    const results=[];
    for(let seed=0;seed<128 && results.length<3;seed++){
      let g=groups(seed);
      if(!names.every(n=>pass(g,[n])) || pass(g)) continue;
      for(const ch of letters) {
        const trial=g.map(row=>row.replace(ch,'')).filter(row=>row.length>1);
        if(!pass(trial)) g=trial;
      }
      if(pass(g)||!names.every(n=>pass(g,[n]))) throw Error('irreducibility seed');
      for(const ch of g.join('')) if(!pass(g.map(row=>row.replace(ch,'')).filter(row=>row.length>1))) throw Error('redundancy');
      results.push({seed,g});
    }
    const covered=[];
    for(let i=0;i<128;i++) if(results.some(({g})=>g.every(row=>groups(i).some(bin=>[...row].every(ch=>bin.includes(ch)))))) {
      if(pass(groups(i))) throw Error('invalid implication');
      covered.push(i);
    }
    return {results,covered:covered.length};
  }
  const sample=Object.keys(motifs['012343'].witnesses);
  const two={A:full.W3.slice(23,29),B:full.W3.slice(73,79)};
  const shifted={A:two.A,B:two.B.map(v=>(v+17)%83)};
  let pairKept=0;
  for(const a of sample) for(const b of sample){
    const text={A:a,B:b}, ns=['A','B'];
    const keep=!closure(text,two,ns,[]);
    if(keep!==!closure(text,shifted,ns,[])) throw Error('private root relabeling');
    pairKept+=keep;
  }
  if(closure(pt,planted,names,groups(129))) throw Error('plant');
  console.log(JSON.stringify({corpusHash:hash(corpus),checkerHash:hash(original),setupHash:hash(legacy),scriptHash:hash(fs.readFileSync(__filename)),plantHash:hash(JSON.stringify(planted)),raw:{E4:[1,119],E1:[32,99]},local,w3:{starts:[23,73],length:6,pairs:sample.length**2,pairKept},target:cores(pt),renamed:cores({...pt,E1:renamed})},null,2));
}
