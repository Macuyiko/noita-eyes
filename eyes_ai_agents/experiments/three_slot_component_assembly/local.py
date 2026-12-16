import itertools
import json
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def groups(x):
    parts=[{i} for i in range(35)]
    for c in set(x):
        links={i%35 for i,v in enumerate(x) if v==c}
        overlap=[p for p in parts if p & links]
        parts=[p for p in parts if not p & links]+[set.union(*overlap)]
    return sorted(tuple(sorted(p)) for p in parts)

def solve(x,indices,limit=4):
    cells=[(i%35,c) for i,c in enumerate(x) if i%35 in indices]
    if any(a[1]==b[1] for a,b in zip(cells,cells[1:])):
        return
    for k in range(max(1,len({c for _,c in cells})//2),min(limit,len(indices))+1):
        for chart in itertools.product(*(range(2*u+1) for u in range(k))):
            deck=list(range(2*k+1))
            inputs,labels={},{}
            def step(j):
                if j==len(cells):
                    return inputs.copy()
                i,c=cells[j]
                for u in ([inputs[i]] if i in inputs else range(k)):
                    h,t,z=2*u+1,2*u+2,chart[u]
                    card=deck[h]
                    if (card in labels and labels[card]!=c) or (card not in labels and c in labels.values()):
                        continue
                    new_i=i not in inputs
                    new_c=card not in labels
                    inputs[i]=u
                    labels[card]=c
                    deck[t],deck[z],deck[h]=deck[h],deck[t],deck[z]
                    found=step(j+1)
                    if found is not None: return found
                    deck[h],deck[t],deck[z]=deck[t],deck[z],deck[h]
                    if new_i: del inputs[i]
                    if new_c: del labels[card]
            found=step(0)
            if found is not None: return chart,found
if __name__=='__main__':
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    x=rows['E2'][41:106]
    for g in groups(x):
        print(g,[v for i,v in enumerate(x) if i%35 in g],solve(x,g))
