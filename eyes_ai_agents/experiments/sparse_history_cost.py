"""Exact event cost in the relaxation that separates distinct binary class histories."""
import hashlib
import itertools
import json
import random
from functools import lru_cache
from pathlib import Path

corpus=Path(__file__).resolve().parent.parent/"data/corpus.json"
full=json.loads(corpus.read_bytes())["full"]
names=list(full)
rows=[v[1:] for v in full.values()]

def solve(rows,ordinary,rare):
    stop=max(map(len,rows))
    active=[sum(1<<j for j,r in enumerate(rows) if t<len(r)) for t in range(stop+1)]
    labels=[]
    conflicts=[]
    for t in range(stop):
        groups={}
        bad=[]
        for i,r in enumerate(rows):
            if t>=len(r):continue
            groups[r[t]]=groups.get(r[t],0)|(1<<i)
            for j,s in enumerate(rows):
                if t+1<len(s) and r[t]==s[t+1]:bad.append((1<<i)|(1<<j))
        labels.append(list(groups.values()))
        conflicts.append(bad)
    inf=1000000
    choices={}
    @lru_cache(None)
    def cost(t,mask):
        if not mask or t==stop:return 0
        if mask.bit_count()==1:return 0
        blocks=[g&mask for g in labels[t] if g&mask]
        best=inf
        for n in range(max(0,len(blocks)-ordinary),min(rare,len(blocks))+1):
            for combo in itertools.combinations(blocks,n):
                b=sum(combo);a=mask^b
                if any((v&mask)==v and ((v&a)==v or (v&b)==v) for v in conflicts[t]):continue
                val=b.bit_count()+cost(t+1,a&active[t+1])+cost(t+1,b&active[t+1])
                if val<best:
                    best=val
                    choices[t,mask]=b
        return best
    value=cost(0,active[0])
    bits=[[] for _ in rows]
    def recover(t,mask):
        if not mask or t==stop:return
        b=choices.get((t,mask),0)
        for i in range(len(rows)):
            if mask>>i&1:bits[i].append(int(bool(b>>i&1)))
        for child in (b,mask^b):recover(t+1,child&active[t+1])
    if value==inf:return None
    recover(0,active[0])
    assert sum(map(sum,bits))==value
    # Independent schedule replay groups by the literal class-history tuples.
    for t in range(stop):
        seen={}
        for i,r in enumerate(rows):
            if t<len(r):seen.setdefault(tuple(bits[i][:t]),[]).append(i)
        for batch in seen.values():
            groups=[{rows[i][t] for i in batch if bits[i][t]==b} for b in (0,1)]
            assert not groups[0]&groups[1] and len(groups[0])<=ordinary and len(groups[1])<=rare
            for i in batch:
                if t+1<len(rows[i]):assert rows[i][t+1] not in groups[bits[i][t]]
    return dict(cost=value,events=[[j+1 for j,b in enumerate(line) if b] for line in bits])

def plant():
    rng=random.Random(1709)
    rows=[];cost=0
    moves=[]
    for src in ([0,1],[2]):
        m=dict(zip(src,rng.sample(range(3,83),len(src))))
        free=iter(rng.sample(sorted(set(range(83))-set(m.values())),83-len(src)))
        moves.append([m[i] if i in m else next(free) for i in range(83)])
    for target in full.values():
        deck=list(range(83));row=[]
        for _ in target[1:]:
            h=rng.choices([0,1,2],weights=[5,5,1])[0]
            row.append(deck[h]);b=int(h==2);cost+=b
            new=deck[:]
            for i,v in enumerate(moves[b]):new[v]=deck[i]
            deck=new
        rows.append(row)
    res=solve(rows,2,1)
    assert res and res["cost"]<=cost
    return dict(actual=cost,relaxed=res)

result={"plant":plant()}
for ordinary,rare in ((1,1),(2,1),(3,1),(4,1),(8,1),(2,2),(3,2)):
    result[f"{ordinary}+{rare}"]=solve(rows,ordinary,rare)
print({k:v and v.get("cost") for k,v in result.items()})
result["scope"]="Raw[1,end), nine panels common root, disjoint fixed heads, two stationary class permutations, universal no doubles. Necessary history projection: equal class history implies common deck. Diverged histories may be treated independently; local cap, same-eye=same-class and no cross-branch-adjacent repeat within a child. Costs count rare reads per panel. No plaintext equality assumptions."
result["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(result))
