import collections
import functools
import hashlib
import itertools
import json
import math
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def parts(n,maximum=None):
    if not n:
        return [()]
    maximum=min(n,n if maximum is None else maximum)
    return [(k,)+t for k in range(maximum,0,-1) for t in parts(n-k,k)]


def pair_inventory(v):
    counts=collections.Counter()
    for a in v:
        counts[a]+=(a-1)//2
        if a%2==0:
            counts[a//2]+=1
    for a,b in itertools.combinations(v,2):
        counts[math.lcm(a,b)]+=math.gcd(a,b)
    return tuple(sorted(counts.elements(),reverse=True))


def shape(m,vertices):
    graph={x:set() for x in vertices}
    for a,b in m.items():
        graph[a].add(b);graph[b].add(a)
    todo=set(vertices);closed=[];paths=[]
    while todo:
        found=set();stack=[min(todo)]
        while stack:
            x=stack.pop()
            if x not in found:
                found.add(x);stack.extend(graph[x]-found)
        todo-=found
        edges=sum(x in m for x in found)
        if edges==len(found):
            closed.append(len(found))
        elif edges:
            assert edges==len(found)-1
            paths.append(len(found))
    return tuple(sorted(closed,reverse=True)),tuple(sorted(paths,reverse=True))


@functools.lru_cache(None)
def feasible(closed,paths,host):
    remaining=collections.Counter(host)-collections.Counter(closed)
    if sum(remaining.values())!=len(host)-len(closed):
        return False
    @functools.lru_cache(None)
    def dp(items,histogram):
        if not items:
            return True
        counts=dict(histogram);item=items[0]
        for capacity,count in histogram:
            if capacity<item or count==0:
                continue
            new=counts.copy();new[capacity]-=1
            if capacity>item:
                new[capacity-item]=new.get(capacity-item,0)+1
            if dp(items[1:],tuple(sorted((a,b) for a,b in new.items() if b))):
                return True
        return False
    return dp(paths,tuple(sorted(remaining.items())))


def rawmaps(rows):
    answer=[]
    for a,s,b,t,n in WINDOWS:
        edges=[(rows[a][s+i],rows[b][t+i]) for i in range(1,n)]
        m=dict(edges)
        assert all(m[x]==y for x,y in edges) and len(set(m.values()))==len(m)
        answer.append(m)
    return answer


def auxsets(maps):
    graph={i:set() for i in range(83)}
    for m in maps:
        for a,b in m.items():
            graph[a].add(b);graph[b].add(a)
    todo=set(graph);blocks=[]
    while todo:
        seen=set();stack=[min(todo)]
        while stack:
            a=stack.pop()
            if a not in seen:
                seen.add(a);stack.extend(graph[a]-seen)
        todo-=seen
        if len(seen)<=5:
            blocks.append(seen)
    eligible=sorted(set().union(*blocks))
    return [list(c) for c in itertools.combinations(eligible,5)
            if all(not (set(c)&b) or b<=set(c) for b in blocks)]


def tiny():
    rng=random.Random(639000);checked=0
    for n in range(1,7):
        for partition in parts(n):
            host=[];offset=0
            for k in partition:
                host.extend(offset+(i+1)%k for i in range(k));offset+=k
            conjugates=set()
            for label in itertools.permutations(range(n)):
                p=[None]*n
                for a,b in enumerate(host):
                    p[label[a]]=label[b]
                conjugates.add(tuple(p))
            for _ in range(24):
                p=rng.sample(range(n),n);domain=rng.sample(range(n),rng.randrange(n+1))
                m={i:p[i] for i in domain};c,o=shape(m,set(range(n)))
                expected=any(all(q[a]==b for a,b in m.items()) for q in conjugates)
                assert feasible(c,o,tuple(sorted(partition,reverse=True)))==expected
                checked+=1
    return checked


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    assert {tuple(t['vertices']) for t in d['types']}=={tuple(sorted(p)) for p in parts(13)}
    for t in d['types']:
        assert tuple(t['pairs'])==pair_inventory(t['vertices'])
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    source=json.loads((ROOT/'experiments/pivot_inverse_lag/result.json').read_bytes())
    datasets=[([full[n] for n in NAMES],d['target'])]
    for c,s in zip(d['controls'],source['controls']):
        assert c['seed']==s['source']['seed'] and c['source_sha256']==s['source']['source_sha256']
        datasets.append((s['source']['rows'],c['records']))
    records=0;decisions=0
    for rows,rr in datasets:
        maps=rawmaps(rows)
        assert [r['auxiliary'] for r in rr]==auxsets(maps)
        for r in rr:
            aux=set(r['auxiliary'])
            for m,saved in zip(maps,r['maps']):
                c,o=shape({a:b for a,b in m.items() if a not in aux},set(range(83))-aux)
                assert list(c)==saved['closed'] and list(o)==saved['paths']
                yes=[i for i,t in enumerate(d['types']) if feasible(c,o,tuple(t['pairs']))]
                assert yes==saved['yes'] and not saved['unknown']
                decisions+=101
            assert r['status']=='YES_MARGINAL' and all(m['yes'] for m in r['maps'])
            records+=1
        print('dataset',len(rr),'auxiliary classes checked',flush=True)
    tests=tiny()
    report=dict(status='PASS',datasets=5,auxiliary_records=records,inventory_decisions=decisions,
                tiny_conjugacy_oracles=tests,cache=str(feasible.cache_info()),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
