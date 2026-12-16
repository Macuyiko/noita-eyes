"""Propagate universal no-double disequalities across observed state visits."""
from collections import defaultdict,deque
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path
from random import Random
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/"experiments/finite_permutation_state"
sys.path.insert(0,str(OLD))
from run import ties,graph,maximum


def layout(rows,groups,start):
    node,ids,old,_=graph(rows,groups,start)
    by=defaultdict(list)
    for n,a in rows.items():
        for i in range(start,len(a)):
            by[a[i]].append((n,i))
    def pair(a,b):
        return tuple(sorted((a,b)))
    def edge(x):
        n,i=x
        return node[n,i],node[n,i+1]
    links=defaultdict(set)
    for g in groups:
        for x,y in combinations(g,2):
            a,b=edge(x)
            c,d=edge(y)
            p,q=pair(a,c),pair(b,d)
            links[p].add(q)
            links[q].add(p)
    seed=set(old)
    for g in by.values():
        for x,y in combinations(g,2):
            a,b=edge(x)
            c,d=edge(y)
            links[pair(b,d)].add(pair(a,c))
        for x,y in product(g,repeat=2):
            _,b=edge(x)
            c,_=edge(y)
            seed.add(pair(b,c))
    bad=set(seed)
    queue=deque(sorted(seed))
    while queue:
        p=queue.popleft()
        for q in sorted(links[p]):
            if q not in bad:
                bad.add(q)
                queue.append(q)
    return node,ids,bad,len(seed)


def plant(rows,g,start):
    rng=Random(51383)
    k=6
    m=38
    enc=[rng.sample(range(0,41) if s<3 else range(41,83),m) for s in range(k)]
    move=[rng.sample(range(3,6),3)+rng.sample(range(3),3) for _ in range(m)]
    for s,u in product(range(k),range(m)):
        assert enc[s][u] not in enc[move[u][s]]
    code={cell:i%m for i,g0 in enumerate(g) for cell in g0}
    output={}
    state={}
    for n,a in rows.items():
        seq=a[:start]
        s=0
        for t in range(start,len(a)):
            state[n,t]=s
            u=code.get((n,t),rng.randrange(m))
            seq.append(enc[s][u])
            s=move[u][s]
        state[n,len(a)]=s
        output[n]=seq
    return output,state


def main():
    source=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    results={}
    for gap,trim,start in product((11,12),(False,True),(0,1)):
        g=ties(windows,gap,trim)
        _,ids,bad,seeds=layout(rows,g,start)
        diag=[ids[a] for a,b in bad if a==b]
        clique=[] if diag else [ids[v] for v in maximum(bad)]
        ctrl,state=plant(rows,g,start)
        _,original,edges,_=layout(ctrl,g,start)
        assert all(state[original[a]]!=state[original[b]] for a,b in edges)
        k=f"{gap}_{int(trim)}_{start}"
        results[k]=dict(clique=clique,diagonal=diag,edges=len(bad),seeds=seeds)
        print(k,len(clique),len(diag),len(bad),flush=True)
    paths=(source,rel,HERE/"PLAN.md",OLD/"run.py",Path(__file__))
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
