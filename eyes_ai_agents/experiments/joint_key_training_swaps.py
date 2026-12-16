import itertools
from collections import Counter
from math import factorial
from joint_key_backbone import *

def encrypt(inputs,deck):
    d=deck.copy();out=[]
    for h in inputs:
        out.append(d[h])
        if h in special:d[0],d[2]=d[2],d[0]
        d=d[1:]+d[:1]
    return out

fit={"E1":49,"W1":49,"E2":28}
pinned=set().union(*(set(rows[n][1:k+1]) for n,k in fit.items()))
free=sorted(set(range(83))-pinned)
hist=Counter()
minimum=100;maximum=-1;examples={}
patterns=set()
for pair in [None,*itertools.combinations(free,2)]:
    deck=initial.copy()
    if pair:
        i,j=(deck.index(x) for x in pair);deck[i],deck[j]=deck[j],deck[i]
    out,b=decode(deck)
    assert all(out[n][:k]==truth[n][:k] for n,k in fit.items())
    diff=tuple(i for i in range(1,43) if out["E4"][i-1]!=out["E5"][i-1])
    patterns.add(diff);hist[len(diff)]+=1
    if len(diff)<minimum or len(diff)>maximum:
        minimum=min(minimum,len(diff));maximum=max(maximum,len(diff))
        examples[len(diff)]=dict(swapped=pair,differences=diff)
        assert all(encrypt(inputs,deck)==rows[n][1:] for n,inputs in out.items())
print(len(pinned),len(free),hist,len(patterns))
(here/"joint_key_training_swaps.json").write_text(json.dumps(dict(fit=fit,coordinates="raw1 through stated inclusive endpoint; E4/E5 raw1:43",
    fixed_cards=len(pinned),free_cards=len(free),fitting_root_count=str(factorial(len(free))),histogram=hist,patterns=len(patterns),examples=examples,
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,key,Path(__file__),here/"joint_key_backbone.py")}),indent=2))
