"""Exhaust sparse binary class schedules with independent entry decks."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import numpy as np
from numba import njit
from allomorph_transcribing import passes

here=Path(__file__).resolve().parent
source=here/"mead_class_screen.md"
corpus=here.parent/"data/corpus.json"
mead=source.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
waite="Sublimethatwhichisthelowest,andmakethatwhichisthehighest,thelowest."
full=json.loads(corpus.read_bytes())["full"]
ct=[full["E4"][1:119],full["E1"][32:99]]
assert list(map(len,ct))==[len(mead),len(waite)]
abc=sorted(set(mead+waite))

@njit
def root(par,u):
    while par[u]!=u:
        par[u]=par[par[u]]
        u=par[u]
    return u

@njit
def joint(inputs, labels, group, split, heads):
    # Inverse path from each observed head to its panel-specific entry position.
    # Each node carries three distinctness tags: heads, E4 roots and E1 roots.
    capacity=200+len(inputs)*(len(inputs)+1)//2
    edges=np.full((capacity,4),-1)
    par=np.arange(capacity)
    tags=np.full((capacity,3),-1)
    for i in range(heads):tags[i,0]=i
    for i in range(166):tags[heads+i,1+i//83]=i%83
    size=heads+166
    for t in range(len(inputs)):
        panel=int(t>=split)
        start=split if panel else 0
        u=root(par,inputs[t])
        for i in range(t-1,start-1,-1):
            k=2*group[inputs[i]]+1
            v=edges[u,k]
            if v<0:
                v=size
                size+=1
                edges[u,k]=v
                edges[v,k-1]=u
            u=root(par,v)
        todo=[(u,heads+83*panel+labels[t])]
        while todo:
            a,b=todo.pop()
            a,b=root(par,a),root(par,b)
            if a==b:continue
            for k in range(3):
                if tags[a,k]>=0 and tags[b,k]>=0 and tags[a,k]!=tags[b,k]:return False
                tags[a,k]=max(tags[a,k],tags[b,k])
            par[b]=a
            for k in range(4):
                x,y=edges[a,k],edges[b,k]
                if x>=0 and y>=0:todo.append((x,y))
                elif y>=0:edges[a,k]=y
    return True

def direct(texts,rows,group):
    table={}
    for name,offset,txt,data in zip(("E4","E1"),(1,32),texts,rows):
        codes="".join("1" if c in group else "0" for c in txt)
        for d in range(1,len(txt)):
            for i in range(len(txt)-d):
                key=(txt[i],codes[i:i+d],txt[i+d])
                same=data[i]==data[i+d]
                span=[name,i+offset,i+d+offset,data[i],data[i+d]]
                if key in table and table[key][0]!=same:
                    yield [d,table[key][1],span]
                else:table[key]=(same,span)

def scan(texts,rows):
    pts=[np.array([abc.index(c) for c in txt]) for txt in texts]
    cs=list(map(np.array,rows))
    merged=np.concatenate(pts)
    outputs=np.concatenate(cs)
    results=[]
    for size in range(4):
        separate=[]
        survivors=[]
        for subset in itertools.combinations(abc,size):
            group=np.array([int(c in subset) for c in abc])
            if not all(passes(p,c,group[p],83) for p,c in zip(pts,cs)):continue
            separate.append("".join(subset))
            if joint(merged,outputs,group,len(pts[0]),len(abc)):survivors.append("".join(subset))
        results.append(dict(both_separately=len(separate),separate_groups=separate,joint=survivors))
    return results

def plant():
    rng=random.Random(1705)
    moves=[rng.sample(range(83),83) for _ in range(2)]
    out=[]
    for txt in (mead,waite):
        deck=rng.sample(range(83),83)
        vals=[]
        for c in txt:
            vals.append(deck[abc.index(c)])
            deck=[deck[i] for i in sorted(range(83),key=moves[int(c in "en")].__getitem__)]
        out.append(vals)
    return out

letters=sorted(set(waite))
renamed="".join(letters[(letters.index(c)+1)%len(letters)] for c in waite)
result={}
for name,texts,rows in (("target",(mead,waite),ct),("renamed",(mead,renamed),ct),("plant",(mead,waite),plant())):
    result[name]=scan(texts,rows)
    print(name,[(r["both_separately"],len(r["joint"])) for r in result[name]],flush=True)
assert "en" in result["plant"][2]["joint"]
result["direct"]={g:min(direct((mead,waite),ct,g),default=None) for g in ("an","en")}
def mask(txts,rows,groups):
    p=np.array([abc.index(c) for c in "".join(txts)])
    observed=np.concatenate(rows)
    split=len(txts[0])
    out=[]
    for i,actual in enumerate(observed):
        trial=observed.copy()
        lo,hi=(0,split) if i<split else (split,len(p))
        independent=set()
        together=set()
        for name in groups:
            g=np.array([int(c in name) for c in abc])
            for c in range(83):
                trial[i]=c
                if not passes(p[lo:hi],trial[lo:hi],g[p[lo:hi]],83):continue
                independent.add(c)
                if c not in together and joint(p,trial,g,split,len(abc)):together.add(c)
        assert actual in together and together<=independent
        out.append(dict(single=sorted(independent),joint=sorted(together)))
    return out

result["masks"]=mask((mead,waite),ct,result["target"][3]["joint"])
result["scope"]="E4 raw[1,119) and E1 raw[32,99). Shared fixed injective heads, binary position shuffles, private entry decks. All <=3 exceptional letters from union alphabet. Exposed texts. Joint closure permits arbitrarily many positions."
result["alphabet"]=abc
result["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__),here/"allomorph_transcribing.py")}
Path(__file__).with_suffix(".json").write_text(json.dumps(result))
