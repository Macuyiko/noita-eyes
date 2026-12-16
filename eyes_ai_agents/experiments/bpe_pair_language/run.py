import hashlib,itertools,json,random,sys,traceback
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;ROOT=H.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.natural_bpe import run as base
sha=base.sha;digest=base.digest;canonical=base.canonical

def graph(size,rules):
    g=np.ones((size,size),np.bool_)
    for a,b,z in rules:
        assert z==len(g) and g[a,b] # each new token is reachable alone
        old=g;g=np.ones((z+1,z+1),np.bool_);g[:z,:z]=old
        g[:z,z]=old[:,a];g[z,:z]=old[b,:];g[z,z]=old[b,a]
        g[a,b]=False
        if a==b:g[a,z]=False
    return g
def spellings(size,rules):
    out=[[i] for i in range(size)]
    for a,b,z in rules:assert z==len(out);out.append(out[a]+out[b])
    return out
def literal(seq,spell,rules):return base.encode([c for v in seq for c in spell[v]],rules)==list(seq)
def permitted(seq,g):return all(g[a,b] for a,b in zip(seq,seq[1:]))
def test_grammar(size,rules,sequences):
    g=graph(size,rules);spell=spellings(size,rules);observed=[]
    assert all(literal([v],spell,rules) for v in range(len(g)))
    for seq in sequences:
        a=permitted(seq,g);b=literal(seq,spell,rules);assert a==b,(size,rules,seq,a,b);observed.append([list(seq),bool(a)])
    return dict(base_size=size,rules=rules,graph=g.astype(int).tolist(),cases=len(observed),decisions_sha256=digest(observed))
def mechanics(model,previous,names):
    exhaustive=[];frontier=[[]]
    for depth in range(3):
        next_frontier=[]
        for rules in frontier:
            n=2+depth;sequences=itertools.chain.from_iterable(itertools.product(range(n),repeat=k) for k in range(5))
            exhaustive.append(test_grammar(2,rules,sequences));spell=spellings(2,rules)
            if depth<2:
                for a,b in itertools.product(range(n),repeat=2):
                    if literal([a,b],spell,rules):next_frontier.append(rules+[[a,b,n]])
        frontier=next_frontier
    randoms=[]
    for i in range(32):
        seed=383001+i;rng=random.Random(seed);size=2+i%2;rules=[]
        for _ in range(3+i%3):
            n=size+len(rules);spell=spellings(size,rules);pairs=[(a,b) for a,b in itertools.product(range(n),repeat=2) if literal([a,b],spell,rules)];a,b=rng.choice(pairs);rules.append([a,b,n])
        sequences=[[rng.randrange(size+len(rules)) for _ in range(rng.randrange(8))] for _ in range(256)]
        randoms.append(dict(seed=seed,result=test_grammar(size,rules,sequences)))
    special=graph(2,[[0,0,2]]);assert not special[0,2] and not special[0,0] and special[2,0] and special[2,2]
    g=graph(27,model['rules']);spell=spellings(27,model['rules'])
    for a,b in itertools.product(range(83),repeat=2):assert bool(g[a,b])==literal([a,b],spell,model['rules'])
    oldmaps=0
    for index,profile in enumerate(previous['profiles']):
        raw=previous['plants'][index]['raw'];rows=[raw[n][1:2*len(raw[n])//3] for n in names]
        for c in profile['fit']['frozen']['candidates']:
            key=c['key'];decoded=[[key[v] for v in row] for row in rows];ok=all(permitted(row,g) for row in decoded)
            assert ok==c['canonical']==base.is_canonical(decoded,model['words'],model['rules']);oldmaps+=1
    return dict(exhaustive=exhaustive,random=randoms,self_merge_negative_caught=True,natural_pairs_checked=83**2,exposed_prior_maps_checked=oldmaps,full_graph=g.astype(int).tolist(),forbidden_pairs=int(np.sum(~g))),g

def main():
    previous=json.loads((ROOT/'experiments/natural_bpe/result.json').read_bytes());assert previous['terminal'] and not previous['gate']
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names};assert sum(map(len,shape.values()))==1036
    values,source=base.language();model,tables=base.train(values);assert source==previous['source'] and model==previous['model']
    proof,g=mechanics(model,previous,names);tables=(*tables[:3],np.ascontiguousarray(~g,dtype=np.uint8));preflight=base.preflight(tables)
    held=base.encode(values[8*len(values)//10:],model['rules']);plants=[base.plant(shape,held,i+2) for i in range(2)];assert all(base.is_canonical([p['plaintext'][n] for n in names],model['words'],model['rules']) for p in plants)
    paths=[H/'PLAN.md',H/'run.py',ROOT/'experiments/natural_bpe/run.py',ROOT/'experiments/natural_bpe/kernel.py',ROOT/'experiments/natural_bpe/result.json',ROOT/'experiments/natural_bpe/check.json',ROOT/'experiments/natural_bpe/grammar.json',ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/orientation_words/control.json',ROOT/'data/corpus.json']
    r=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths},source=source,model=model,mechanics=proof,preflight=preflight,plants=plants,profiles=[],full_mask_sha256=hashlib.sha256(tables[3].tobytes()).hexdigest())
    def save():(H/'result.json').write_bytes(canonical(r)+b'\n')
    save();print('MECHANICS_PASS',len(proof['exhaustive']),'tiny grammars',proof['forbidden_pairs'],'forbidden pairs (previous56)',flush=True)
    # Only the output directory changes. Reuse the exact N382 fitting routine.
    base.H=H
    gate=True
    for i,p in enumerate(plants):
        raw={n:p['raw'][n] for n in names};f=base.fit('plant'+str(i),raw,model,tables,383100+10*i);entry=dict(name='plant'+str(i),fit=f,passed=False)
        if f['status']=='HEURISTIC_CANDIDATE':
            correct=sum(a==b for n,row in shape.items() for a,b in zip(f['decoded'][n][2*len(row)//3-1:],p['plaintext'][n][2*len(row)//3-1:]));entry.update(reserved_correct=correct,passed=correct>=314 and f['full_canonical']);entry['true_train']=base.scalar([p['plaintext'][n][:2*len(shape[n])//3-1] for n in names],tables)
        r['profiles'].append(entry);gate&=entry['passed'];save();print(entry['name'],f['status'],entry.get('reserved_correct'),entry['passed'],f.get('seconds'),flush=True)
    r['gate']=gate
    if gate:
        control_data=json.loads((ROOT/'experiments/orientation_words/control.json').read_bytes());control={n:control_data['raw'][n] for n in names}
        triples=lambda rows:__import__('collections').Counter(tuple(row[i:i+3]) for row in rows.values() for i in range(1,2*len(row)//3-2));assert triples(shape)!=triples(control)
        for name,raw,seed in [('actual',shape,383500),('control',control,383600)]:
            f=base.fit(name,raw,model,tables,seed);r['profiles'].append(dict(name=name,fit=f));save();print(name,f['status'],flush=True)
            if f['status']=='HEURISTIC_CANDIDATE':
                for n,text in f['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    r['terminal']=True;save()

if __name__=='__main__':
    try:main()
    except Exception:
        (H/'failure.txt').write_text(traceback.format_exc());raise
