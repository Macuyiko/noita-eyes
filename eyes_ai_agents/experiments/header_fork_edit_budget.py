"""Prefix ceilings under arbitrary bounded permutation distance between header updates."""
from itertools import combinations,permutations
from pathlib import Path
import hashlib,json,random
from header_triple_forks import ROOT,lcp

def cost(left,right):
    m=dict(zip(left,right))
    if any(m[x]!=y for x,y in zip(left,right)) or len(set(m.values()))!=len(m):return None
    arcs={x:y for x,y in m.items() if x!=y}
    path_starts=set(arcs)-set(arcs.values())
    seen=set()
    for x in path_starts:
        while x in arcs:seen.add(x);x=arcs[x]
    cycles=0
    for x in arcs:
        if x in seen:continue
        cycles+=1
        while x not in seen:seen.add(x);x=arcs[x]
    return len(arcs)-cycles


def main():
    source=ROOT/'data/corpus.json';data=json.loads(source.read_text())
    rows={n:r[1:] for n,r in data['full'].items()}
    report=[]
    for a,b in combinations(rows,2):
        x,y=rows[a],rows[b]
        costs=[]
        for k in range(min(len(x),len(y))+1):
            c=cost(x[:k],y[:k])
            if c is None:break
            costs.append(c)
        assert sorted(costs)==costs
        limits=[max(i for i,c in enumerate(costs) if c<=j) for j in (0,1,2,3,4,8,82)]
        report.append(dict(pair=[a,b],lengths=limits))
    # Independent exhaustive permutation minimization on five labels, including incompatible charts.
    rng=random.Random(19220);n=5
    def swaps(p):
        seen=set();cy=0
        for x in range(n):
            if x in seen:continue
            cy+=1
            while x not in seen:seen.add(x);x=p[x]
        return n-cy
    pool=[(p,swaps(p)) for p in permutations(range(n))]
    for _ in range(512):
        x=rng.choices(range(n),k=rng.randrange(1,11))
        y=rng.choices(range(n),k=len(x)) if rng.randrange(2) else [pool[_%len(pool)][0][v] for v in x]
        candidates=[s for p,s in pool if all(p[a]==b for a,b in zip(x,y))]
        assert cost(x,y)==min(candidates,default=None)
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(bounds=report,budgets=[0,1,2,3,4,8,82],oracle=512,coordinates='raw0 header, body lengths measured from raw1. Per-pair upper bounds over arbitrary root label conjugators; no PT tie inferred.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,path.with_name('header_triple_forks.py'))})))
    print('max gains',[max(z['lengths'][k]-z['lengths'][0] for z in report) for k in range(7)])
    print([z for z in report if z['lengths'][0]>=20])
if __name__=='__main__':main()
