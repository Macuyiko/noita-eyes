"""Minimum cyclic period for coverage by arbitrary neighboring-disjoint palettes."""
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
def differences(rows):
    # A tick for row i, cell a is phase[i]+a. For equal labels at
    # a,b, the difference phase[j]-phase[i] may not be a-b +/- 1.
    places=[]
    for row in rows:
        loc={}
        for t,c in enumerate(row):loc.setdefault(c,[]).append(t)
        places.append(loc)
    return [[{a-b+e for c in p.keys() & q.keys() for a in p[c] for b in q[c] for e in (-1,1)}
             for q in places] for p in places]

def verify(rows,p,starts):
    palettes=[set() for _ in range(p)]
    for row,s in zip(rows,starts):
        for t,c in enumerate(row):palettes[(t+s)%p].add(c)
    assert all(not (a & palettes[(i+1)%p]) for i,a in enumerate(palettes))
    return max(map(len,palettes))

def phases(diff,p,cap):
    n=len(diff);full=(1<<p)-1
    if any(v%p==0 for i in range(n) for v in diff[i][i]):return 'same-panel',0
    allowed=[[full ^ sum(1<<v for v in {x%p for x in d}) for d in row] for row in diff]
    if any(not allowed[i][j] for i in range(n) for j in range(i)):return 'pair',0
    nodes=0
    def search(dom,choices):
        nonlocal nodes
        nodes+=1
        if nodes>cap:raise TimeoutError
        if len(choices)==n:return [choices[i] for i in range(n)]
        i=min((i for i in range(n) if i not in choices),key=lambda j:dom[j].bit_count())
        options=dom[i]
        while options:
            bit=options&-options;options-=bit;s=bit.bit_length()-1
            rest=dom.copy()
            for j in range(n):
                if j==i or j in choices:continue
                a=allowed[i][j]
                rest[j]&=((a<<s)|(a>>(p-s)))&full
                if not rest[j]:break
            else:
                hit=search(rest,dict(choices)|{i:s})
                if hit is not None:return hit
        return None
    try:out=search([1]+[full]*(n-1),{})
    except TimeoutError:return 'unknown',nodes
    return ('exhausted' if out is None else out),nodes

def run(rows,limit,cap):
    diff=differences(rows);results=[]
    for p in range(1,limit+1):
        out,nodes=phases(diff,p,cap)
        item=dict(period=p,out=out,nodes=nodes)
        if isinstance(out,list):item['maxObservedPalette']=verify(rows,p,out)
        results.append(item)
        if isinstance(out,list):break
    return results

def extend(rows,p,starts,k):
    assert p%2==0
    forced=[set() for _ in range(p)]
    for row,s in zip(rows,starts):
        for t,c in enumerate(row):forced[(t+s)%p].add(c)
    rng=random.Random(1883)
    for trial in range(256):
        order=rng.sample(range(83),83)
        chosen=[v.copy() for v in forced]
        for parity in [0,1]:
            for t in range(parity,p,2):
                neighbors=chosen[(t-1)%p]|chosen[(t+1)%p]
                for c in order:
                    if len(chosen[t])>=k:break
                    if c not in neighbors:chosen[t].add(c)
        if all(len(x)==k for x in chosen):
            assert all(forced[t]<=x and x.isdisjoint(chosen[(t+1)%p]) for t,x in enumerate(chosen))
            return dict(trial=trial,tables=[sorted(x) for x in chosen])
    return None

if __name__=='__main__':
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())
    rows=[data['full'][n][1:] for n in data['names']]
    rng=random.Random(1883)
    # Construct a seven-phase clock with potentially overlapping non-neighbor sets.
    palettes=[(i,(i+2)%7,(i+4)%7) for i in range(7)]
    offsets=[0,3,6,5]
    plants=[[rng.choice(palettes[(t+s)%7]) for t in range(97)] for s in offsets]
    gate=run(plants,7,50000)
    assert isinstance(gate[-1]['out'],list)
    target=run(rows,450,10000)
    rename=[[(37*c+11)%83 for c in row] for row in rows]
    assert differences(rename)==differences(rows)
    witness=extend(rows,target[-1]["period"],target[-1]["out"],37)
    print(json.dumps(dict(target=target,witness37=witness,gate=gate,plantHash=hashlib.sha256(json.dumps([palettes,offsets]).encode()).hexdigest(),
        frame='common clock, unknown panel phases, raw [1,end), arbitrary per-phase output sets; all examined retrospectively',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
