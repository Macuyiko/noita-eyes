"""Propagate state disequalities and certify lower bounds by cliques."""
from collections import defaultdict,deque
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83


def ties(windows,gap,trim):
    result=[]
    for i,(a,p,b,q,n) in enumerate(windows):
        if trim and i in (1,2):
            continue
        result.extend([((a,p+k),(b,q+k)) for k in range(int(trim),n)])
    copies=(("E2",45),("E2",80),("W1",40),("W1",70))
    result.extend([tuple((n,s+k+2*(n=="W1" and k>=gap)) for n,s in copies)
                   for k in range(int(trim),24)])
    groups=[]
    for g in result:
        group=set(g)
        joined=[s for s in groups if s&group]
        groups=[s for s in groups if not s&group]
        groups.append(group.union(*joined))
    return sorted(map(sorted,groups))


def graph(rows,groups,start):
    prefix={():0}
    node={}
    name={}
    for n,a in rows.items():
        path=()
        for i in range(start,len(a)+1):
            j=prefix.setdefault(path,len(prefix))
            node[n,i]=j
            name.setdefault(j,(n,i))
            if i<len(a):
                path+=(a[i],)
    def pair(x,y):
        a,b=node[x],node[y]
        return (min(a,b),max(a,b))
    def hop(x):
        return x[0],x[1]+1
    def eye(x):
        return rows[x[0]][x[1]]
    arcs=defaultdict(set)
    forced=set()
    for g in groups:
        for x,y in combinations(g,2):
            a,b=pair(x,y),pair(hop(x),hop(y))
            arcs[a].add(b)
            arcs[b].add(a)
            if eye(x)!=eye(y):
                forced.add(a)
    by=defaultdict(list)
    for n,a in rows.items():
        for i in range(start,len(a)):
            by[a[i]].append((n,i))
    for cells in by.values():
        for x,y in combinations(cells,2):
            arcs[pair(hop(x),hop(y))].add(pair(x,y))
    seeds=len(forced)
    queue=deque(sorted(forced))
    while queue:
        a=queue.popleft()
        for b in sorted(arcs[a]):
            if b not in forced:
                forced.add(b)
                queue.append(b)
    return node,name,forced,seeds


def maximum(edges):
    neighbors=defaultdict(set)
    for a,b in edges:
        assert a!=b
        neighbors[a].add(b)
        neighbors[b].add(a)
    best=[]
    def search(candidates,chosen):
        nonlocal best
        if len(chosen)>len(best):
            best=chosen
        pool=set(candidates)
        while len(chosen)+len(pool)>len(best):
            v=max(pool,key=lambda x:(len(pool&neighbors[x]),-x))
            pool.remove(v)
            search(pool&neighbors[v],chosen+[v])
    search(set(neighbors),[])
    return best or [0]


def plant(rows,groups,start):
    rng=Random(51183)
    gmap={cell:i for i,g in enumerate(groups) for cell in g}
    enc=[rng.sample(range(P),P) for _ in range(5)]
    table=[rng.sample(range(5),5) for _ in range(P)]
    controls={}
    states={}
    for n,seq in rows.items():
        a=seq[:start]
        s=0
        for i in range(start,len(seq)):
            states[n,i]=s
            u=gmap.get((n,i),i)%P
            a.append(enc[s][u])
            s=table[u][s]
        states[n,len(seq)]=s
        controls[n]=a
    return controls,states


def main():
    data=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(data.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    results={}
    for gap,trim,start in product((11,12),(False,True),(0,1)):
        g=ties(windows,gap,trim)
        node,ids,bad,seeds=graph(rows,g,start)
        assert all(a!=b for a,b in bad)
        clique=maximum(bad)
        ctrl,states=plant(rows,g,start)
        node0,ids0,bad0,_=graph(ctrl,g,start)
        assert all(states[ids0[a]]!=states[ids0[b]] for a,b in bad0)
        assert len(maximum(bad0))<=5
        result=dict(gap=gap,trim=trim,start=start,seeds=seeds,edges=len(bad),
                    clique=[ids[v] for v in clique],groups=len(g))
        results[f"{gap}_{int(trim)}_{start}"]=result
        print(result,flush=True)
    paths=(data,rel,HERE/"PLAN.md",Path(__file__))
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
