"""Necessary one-break test for two fixed perfect interleaves."""
import hashlib
import json
import random
from itertools import permutations
from pathlib import Path

import networkx as nx

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / 'data/corpus.json'
BASE = 1577836800
WINDOWS = [(2,2,40,71,35),(1,2,30,57,5),(6,8,58,90,1),(6,7,69,102,3)]


def deck(seed):
    r = [seed]
    for _ in range(30):
        r.append(16807*r[-1] % 2147483647)
    r.extend(r[:3])
    for _ in range(34,426):
        r.append((r[-31]+r[-3]) % 2**32)
    p = list(range(83))
    for i in range(82,0,-1):
        j = (r[426-i]//2) % (i+1)
        p[i],p[j] = p[j],p[i]
    return p


def tokens(row, p):
    slots = {c:i for i,c in enumerate(p[1:])}
    top = p[0]
    result = []
    for c in row:
        h = slots.pop(c)
        slots[top] = h
        result.append(h)
        top = c
    return result


def signed(pairs,n=82):
    m, inv = {}, {}
    for x,y in pairs:
        for a,b in [(x,y),(n-1-x,n-1-y)]:
            if m.setdefault(a,b)!=b or inv.setdefault(b,a)!=a:
                return None
    return m


def switch(before,after,n=82):
    # For an involution F on target slots, before and F(after) must be
    # restrictions of the same bijection. Build allowed edges of F.
    ia={v:k for k,v in before.items()}
    ib={v:k for k,v in after.items()}
    def allowed(a,b):
        return (a not in ia or b not in ib or ia[a]==ib[b]) and (
            a not in ib or b not in ia or ib[a]==ia[b]) and (
            a not in ia or ia[a] not in after or after[ia[a]]==b) and (
            a not in ib or ib[a] not in before or before[ib[a]]==b)
    def pair(a,b):
        return allowed(a,b) and allowed(b,a)
    # Add a dummy vertex: matching it designates the unique flipped mirror pair.
    half=n//2
    graph=nx.Graph()
    graph.add_nodes_from(range(half+1))
    for a in range(half):
        if pair(a,n-1-a):
            graph.add_edge(a,half)
        for b in range(a):
            if pair(a,b) or pair(a,n-1-b):
                graph.add_edge(a,b)
    matching=nx.max_weight_matching(graph,maxcardinality=True)
    if len(matching)!=(half+1)//2:
        return False
    f={}
    for a,b in matching:
        if half in (a,b):
            x=min(a,b); f[x]=n-1-x; f[n-1-x]=x
        else:
            if not pair(a,b):
                b=n-1-b
            for u,v in [(a,b),(n-1-a,n-1-b)]:
                f[u]=v;f[v]=u
    assert all(f[f[i]]==i and f[i]!=i and f[n-1-i]==n-1-f[i] for i in range(n))
    assert sum(f[i]==n-1-i for i in range(half))==1
    assert signed(list(before.items())+[(k,f[v]) for k,v in after.items()],n) is not None
    return True


def test(pairs):
    if signed(pairs) is not None:
        return ['exact-compatible']
    kept=[]
    for k in range(len(pairs)):
        a,b=signed(pairs[:k]),signed(pairs[k+1:])
        if a is None or b is None:
            continue
        if signed(pairs[:k]+pairs[k+1:]) is not None or switch(a,b):
            kept.append(k)
    return kept


def physical(rows,p,rule,encode):
    out=[]
    for row in rows:
        top,*lower=p
        word=[]
        for c in row:
            h=c if encode else lower.index(c)
            word.append(lower[h] if encode else h)
            lower[h],top=top,lower[h]
            a,b=lower[:41],lower[41:]
            if rule[h]:
                a,b=b,a
            lower=[v for pair in zip(a,b) for v in pair]
        out.append(word)
    return out


def make_plant(raw,skip,dirty):
    ranks=[[x%37 for x in row[skip:]] for row in raw]
    parents={}
    def root(x):
        while x in parents and parents[x]!=x:
            x=parents[x]
        return x
    for a,b,l,u,d in WINDOWS:
        for i in range(l,u):
            parents[root((b,i+d-skip))]=root((a,i-skip))
    heads=[[ranks[p][q] for p,q in (root((a,t)) for t in range(len(r)))] for a,r in enumerate(ranks)]
    if dirty:
        for p,t in [(2,90),(2,35),(8,80),(7,90)]:
            heads[p][t-skip]=(heads[p][t-skip]+1)%37
    rule=[i%3==1 for i in range(82)]
    rows=physical(heads,deck(BASE+179),rule,True)
    assert physical(rows,deck(BASE+179),rule,False)==heads
    return rows


def main():
    tiny=[f for f in permutations(range(6)) if all(f[f[i]]==i and
          f[i]!=i and f[5-i]==5-f[i] for i in range(6)) and
          sum(f[i]==5-i for i in range(3))==1]
    rng=random.Random(1362001)
    for _ in range(640):
        maps=[]
        for t in range(2):
            dest=rng.sample(range(3),3)
            for i in range(3):
                if rng.randrange(2):
                    dest[i]=5-dest[i]
            maps.append(signed([(k,dest[k]) for k in rng.sample(range(3),rng.randrange(4))],6))
        a,b=maps
        direct=any(signed(list(a.items())+[(k,f[v]) for k,v in b.items()],6) is not None for f in tiny)
        assert switch(a,b,6)==direct
    d=json.loads(CORPUS.read_bytes())
    raw=[d['full'][n] for n in d['names']]
    earlier=HERE/'result.json'
    results=[]
    for case in json.loads(earlier.read_bytes())['cases']:
        j,skip=case['j'],case['skip']
        rows=[r[skip:] for r in raw]
        if j<=-2:
            rows=make_plant(raw,skip,j==-3)
        elif j>=0:
            perm=deck(1700000042+j)
            rows=[[perm[c] for c in row] for row in rows]
        for candidate in case['finalists']:
            seed=candidate['seed']
            p=deck(seed)
            q=[tokens(r,p) for r in rows]
            cuts=[test(list(zip(q[a][l-skip:u-skip],q[b][l+d-skip:u+d-skip])))
                  for a,b,l,u,d in WINDOWS]
            if j<=-2 and seed==BASE+179:
                assert all(cuts)
            item=dict(j=j,skip=skip,seed=seed,cuts=cuts)
            if j==-1 or (j==-3 and seed==BASE+179):
                rules=[[int((h>=k)^flip) for h in range(82)] for k in range(83) for flip in (0,1)]
                rules.extend([[int((h%mod==r)^flip) for h in range(82)]
                              for mod in (2,3) for r in range(mod) for flip in (0,1)])
                rules=sorted({tuple(rule) for rule in rules})
                trials=[]
                for rule in rules:
                    h=physical(rows,p,rule,False)
                    scores=[sum(h[a][i-skip]==h[b][i+d-skip] for i in range(l,u))
                            for a,b,l,u,d in WINDOWS]
                    trials.append((sum(scores),scores,rule))
                total,scores,rule=max(trials)
                decoded=physical(rows,p,rule,False)
                assert physical(decoded,p,rule,True)==rows
                item.update(rules=len(rules),total=total,scores=scores,rule=rule,
                            heads=len(set().union(*map(set,decoded))))
            results.append(item)
            if j==-1 or (j==-3 and seed==BASE+179):
                print(j,skip,seed,[len(c) for c in cuts],item['scores'],item['total'],item['rules'],flush=True)
    (HERE/'one_break.json').write_text(json.dumps(dict(results=results,coordinates='raw zero-based; cuts local to trimmed windows',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [CORPUS,earlier,Path(__file__)]}),indent=2)+'\n')


if __name__=='__main__':
    main()
