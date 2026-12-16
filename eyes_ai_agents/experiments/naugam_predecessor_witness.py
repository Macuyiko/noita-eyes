"""Check which remaining predecessor identities admit full nine distinct opening prefixes."""
from pathlib import Path
from hashlib import sha256
import json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from numba import njit

@njit
def grade(deck,words):
    cost=0
    for word in words:
        d=deck.copy()
        for t,c in enumerate(word):
            i=np.where(d==c)[0][0]
            p=(i+8*t)%83
            if p>40:cost+=4+min(p-40,83-p,5)
            j=(i+33)%83
            d[i],d[j]=d[j],d[i]
    return cost

@njit(nogil=True)
def seek(card,words,seed):
    np.random.seed(seed)
    d=np.random.permutation(83)
    for slot,label in [(18,60),(68,card)]:
        j=np.where(d==label)[0][0];d[j],d[slot]=d[slot],d[j]
    best=d.copy();score=low=grade(d,words)
    for k in range(60000):
        if not low:break
        i,j=np.random.randint(83),np.random.randint(83)
        if i in (18,68) or j in (18,68):continue
        d[i],d[j]=d[j],d[i]
        val=grade(d,words)
        if val<low:
            low=val;best=d.copy()
        temp=.18+2*(1-k%10000/10000)**2
        if val<=score or np.random.rand()<np.exp((score-val)/temp):score=val
        else:d[i],d[j]=d[j],d[i]
    return low,best

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_ordered_passes.json',Path(__file__)]
    corpus,rule=[json.loads(p.read_bytes()) for p in files[:2]]
    words=tuple(np.array(corpus["full"][n][1:1+l]) for n,l in rule["distinct_prefix_sizes"].items())
    results={}
    for c in rule["target_60_at_18"]["allowed"]:
        seek(c,words,2007)
        with ThreadPoolExecutor(12) as pool:
            fits=list(pool.map(lambda s:seek(c,words,s),range(2007,2019)))
        cost,d=min(fits,key=lambda v:v[0]);assert d[18]==60 and d[68]==c
        if cost==0:
            for word in words:
                deck=d.tolist()
                for label in word:
                    h=deck.index(label);assert h<41
                    j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
        results[c]=dict(cost=cost,physical_deck=d.tolist(),successes=sum(v==0 for v,_ in fits))
    print({k:v['successes'] for k,v in results.items()})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,coordinates=rule["coordinates"],hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
