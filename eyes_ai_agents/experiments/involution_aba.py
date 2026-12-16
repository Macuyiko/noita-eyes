"""Out-of-sample even-lag cancellation floors for two involutive shuffle classes."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
GAPS=(2,4,6,8)
def sha(x):return hashlib.sha256(x).hexdigest()
def fit(text,alphabet,log):
    pairs={}
    for x,y,z in zip(text,text[1:],text[2:]):
        if x==z and x!=y:
            edge=tuple(sorted((x,y)));pairs[edge]=pairs.get(edge,0)+1
    model=cp_model.CpModel()
    bits={c:model.new_bool_var('letter'+str(ord(c))) for c in alphabet}
    model.add(bits[alphabet[0]]==0)
    terms=[]
    for (a,b),w in sorted(pairs.items()):
        diff=model.new_bool_var('edge'+str(ord(a))+'_'+str(ord(b)))
        model.add_abs_equality(diff,bits[a]-bits[b])
        terms.append(w*diff)
    model.maximize(sum(terms))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=30
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with log.open('w') as stream:
        solver.log_callback=lambda t:stream.write(t+'\n')
        st=solver.solve(model)
    assert st in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    return {c for c in alphabet if solver.value(bits[c])},dict(status=solver.status_name(st),branches=solver.num_branches,conflicts=solver.num_conflicts,seconds=solver.wall_time)
def statistics(word,bits,heads):
    # The physical deck acts on a slot x by aff(x)=sign*x+offset.
    # Appending reflection x -> bit-x composes on the right.
    seq=[];sign=1;offset=0
    prefix=[0]
    for i,c in enumerate(word):
        seq.append((sign*heads[c]+offset)%83)
        prefix.append(prefix[-1]+sign*int(c in bits))
        offset+=sign*int(c in bits);sign=-sign
    floor=[];real=[]
    for gap in GAPS:
        forced=[i for i in range(len(word)-gap) if word[i]==word[i+gap] and prefix[i]==prefix[i+gap]]
        assert all(seq[i]==seq[i+gap] for i in forced)
        floor.append(len(forced));real.append(sum(a==b for a,b in zip(seq,seq[gap:])))
    return floor,real

def main():
    source=HERE.parent/'data/corpus.json';r=json.loads(source.read_bytes())['full']
    rows=[row[1:] for row in r.values()]
    target=np.array([sum(sum(a==b for a,b in zip(row,row[g:])) for row in rows) for g in GAPS])
    rng=random.Random(189000);checks=[]
    for rep in range(32):
        root=rng.sample(range(83),83);perms=[]
        for _ in range(2):
            mix=rng.sample(range(83),83);perm=list(range(83))
            for a,b in zip(mix[::2],mix[1::2]):perm[a]=b;perm[b]=a
            perms.append(perm)
        word=rng.choices(range(37),k=137);bits=set(rng.sample(range(37),18))
        floor,_=statistics(word,bits,dict(enumerate(range(1,38))))
        deck=root[:];out=[]
        for c in word:
            out.append(deck[c+1]);deck=[deck[x] for x in perms[int(c in bits)]]
        assert all(f<=sum(x==y for x,y in zip(out,out[g:])) for g,f in zip(GAPS,floor))
        checks.append(sha(bytes(root+perms[0]+perms[1]+sorted(bits))))
    models={};inputs=[source,Path(__file__)]
    for mode in ('letters','space'):
        p=HERE/'english_grimm_source'/('en_'+mode+'.txt');inputs.append(p)
        text=p.read_text(encoding='utf-8').strip()
        alphabet=sorted(set(text));assert set(alphabet)<=set('abcdefghijklmnopqrstuvwxyz ')
        split=len(text)//2
        learned,diagnostics=fit(text[:split],alphabet,HERE/('involution_aba_'+mode+'.log'))
        runs=[]
        rng=random.Random(1890)
        for rep in range(128):
            heads=dict(zip(alphabet,rng.sample(range(1,42),len(alphabet))))
            starts=[rng.randrange(split,len(text)-len(row)+1) for row in rows]
            words=[text[i:i+len(row)] for i,row in zip(starts,rows)]
            item={}
            for name,bits in [('trained',learned),('vowels',set('aeiou'))]:
                floor,actual=np.sum([statistics(w,bits,heads) for w in words],axis=0)
                item[name]=dict(floor=floor.tolist(),actual=actual.tolist())
            runs.append(dict(starts=starts,key=sha(bytes(heads[c] for c in alphabet)),metrics=item))
        models[mode]=dict(split=split,trained=''.join(sorted(learned)),diagnostics=diagnostics,runs=runs)
    return dict(models=models,genericPlants=checks,gaps=GAPS,target=target.tolist(),frame='raw [1,end), all nine panels, no cross-panel joins; 128 independent-excerpt draws from second half per normalization; lag2 training only on first half, target retrospective',seed=1890,
        hashes={p.name:sha(p.read_bytes()) for p in inputs})
if __name__=='__main__':print(json.dumps(main()))
