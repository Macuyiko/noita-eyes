"""Exact head capacity for two permutations with unconditional lag-one suppression.

Let A,B be disjoint sets of read heads. If the two forward card moves are
P and P*T, both guards fit exactly when |A union T(B)| <= N-K: a permutation
P can put that union in reserve. Its overlap is a matching B -> A in T.
Each cycle of length l supplies at most floor(l/2) disjoint such arrows.
Conversely choose the required arrows, assign their sources B and targets A,
and fill the remaining heads arbitrarily. This requires 2*d <= K, where
d=max(0,2*K-N). Prescribed class sizes must both be at least d.
"""
from itertools import combinations, permutations, product
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]


def matching(t):
    seen=set()
    total=0
    for i in range(len(t)):
        length=0
        while i not in seen:
            seen.add(i)
            i=t[i]
            length+=1
        total+=length//2
    return total


def check():
    cases=0
    for n in range(2,7):
        # Relabeling slots preserves feasibility; test every cycle type.
        types=set()
        for t in permutations(range(n)):
            cycles=[]
            seen=set()
            for x in range(n):
                length=0
                while x not in seen:
                    seen.add(x)
                    x=t[x]
                    length+=1
                if length: cycles.append(length)
            typ=tuple(sorted(cycles))
            if typ in types: continue
            types.add(typ)
            fits=set()
            for chart in product(range(3),repeat=n):
                a={i for i,c in enumerate(chart) if c==1}
                b={i for i,c in enumerate(chart) if c==2}
                if len(a|{t[i] for i in b})<=n-len(a)-len(b):
                    fits.add((len(a),len(b)))
            for a in range(n+1):
                for b in range(n-a+1):
                    d=max(0,2*(a+b)-n)
                    assert ((a,b) in fits)==(d<=min(a,b,matching(t)))
                    cases+=1
    return cases


def run():
    source=ROOT/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    fixed=set()
    groups=[(['E1','W1','E2'],25),(['E4','W4','E5'],21)]
    for panels,end in groups:
        openings={tuple(data[p][1:end]) for p in panels}
        assert len(openings)==1
        fixed.update(next(iter(openings)))
    stops=[]
    for panels,end in groups:
        for a,b in combinations(panels,2):
            forward={x:x for x in fixed}
            reverse=forward.copy()
            for i in range(end,min(len(data[a]),len(data[b]))):
                x,y=data[a][i],data[b][i]
                if forward.get(x,y)!=y or reverse.get(y,x)!=x:
                    stops.append((a,b,i,x,y));break
                forward[x]=y;reverse[y]=x
    return dict(small_cases=check(),opening_fixed=sorted(fixed),stops=stops,
                coords='raw0 full; equal-plaintext openings conditional, common raw0 deck; retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=='__main__':
    r=run()
    print(r['small_cases'],len(r['opening_fixed']),r['stops'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
