import hashlib
import itertools
import json
from pathlib import Path
import random
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def closure(maps,labels,pair,trace=False):
    parent = {x:x for x in labels}
    def root(x):
        while x != parent[x]:
            x = parent[x]
        return x
    proof = []
    def merge(a,b,reason):
        a,b = root(a),root(b)
        if a == b:
            return False
        parent[max(a,b)] = min(a,b)
        if trace:
            proof.append(reason)
        return True
    merge(*pair,[-1,*pair])
    operations = maps+[{y:x for x,y in m.items()} for m in maps]
    while True:
        changed = False
        for j,m in enumerate(operations):
            representative = {}
            for x,y in m.items():
                r = root(x)
                if r in representative:
                    u,v = representative[r]
                    changed |= merge(y,v,[j,u,x,v,y])
                else:
                    representative[r] = x,y
        if not changed:
            break
    groups = {}
    for x in labels:
        groups.setdefault(root(x),[]).append(x)
    return sorted(groups.values()),proof


def bounds(maps,labels):
    out = []
    for a,b in itertools.combinations(labels,2):
        groups,_ = closure(maps,labels,(a,b))
        out.append([a,b,max(map(len,groups))])
    return out


def clique(labels,forbidden,target=10):
    indices = {x:k for k,x in enumerate(labels)}
    neighbors = [0]*len(labels)
    for a,b in forbidden:
        x,y = indices[a],indices[b]
        neighbors[x] |= 1<<y
        neighbors[y] |= 1<<x
    calls = 0
    def coloring(candidates):
        order,colors,color = [],[],0
        remaining = candidates
        while remaining:
            color += 1
            available = remaining
            while available:
                bit = available & -available
                v = bit.bit_length()-1
                order.append(v); colors.append(color)
                remaining &= ~bit
                available &= ~bit & ~neighbors[v]
        return order,colors
    def visit(chosen,candidates):
        nonlocal calls
        calls += 1
        if len(chosen) >= target:
            return chosen
        order,colors = coloring(candidates)
        for k in range(len(order)-1,-1,-1):
            if len(chosen)+colors[k] < target:
                return None
            v = order[k]
            found = visit(chosen+[v],candidates & neighbors[v])
            if found is not None:
                return found
            candidates &= ~(1<<v)
        return None
    found = visit([], (1<<len(labels))-1)
    return {'clique':[labels[k] for k in found] if found else None,'calls':calls}


def plant(seed):
    rng = random.Random(seed)
    chart = rng.sample(list(itertools.product(range(9),repeat=2)),81)
    index = {p:k for k,p in enumerate(chart)}
    actions = [(rng.sample(range(9),9),rng.sample(range(9),9)) for _ in range(3)]
    actions.append(([0,1,2,3,4,5,7,8,6],
                    [0,1,2,3,4,5,7,8,6] if seed%2 == 0 else [0,1,2,3,4,6,7,8,5]))
    full = [{x:index[r[a],c[b]] for x,(a,b) in enumerate(chart)} for r,c in actions]
    maps = []
    for m,size in zip(full[:3],(26,28,27)):
        domain = rng.sample([x for x in range(68) if m[x] < 68],size)
        maps.append({x:m[x] for x in domain})
    m = full[-1]
    fixed = rng.sample([x for x in range(68) if m[x] == x],8)
    first = next(x for x in rng.sample(range(68),68)
                 if m[x] < 68 and m[m[x]] < 68 and len({x,m[x],m[m[x]]}) == 3)
    chain = {first,m[first],m[m[first]]}
    other = next(x for x in rng.sample(range(68),68)
                 if m[x] < 68 and m[x] != x and x not in chain and m[x] not in chain)
    maps.append({**{x:x for x in fixed},first:m[first],m[first]:m[m[first]],other:m[other]})
    return {'seed':seed,'chart':chart,'actions':actions,'maps':maps}


def tiny():
    rng = random.Random(696)
    results = []
    pairs = list(itertools.product(range(3),repeat=2))
    index = {p:k for k,p in enumerate(pairs)}
    for _ in range(8):
        generators = []
        for _ in range(2):
            r,c = rng.sample(range(3),3),rng.sample(range(3),3)
            generators.append(tuple(index[r[a],c[b]] for a,b in pairs))
        identity = tuple(range(9))
        group,queue = {identity},[identity]
        while queue:
            current = queue.pop()
            for op in generators:
                new = tuple(op[x] for x in current)
                if new not in group:
                    group.add(new); queue.append(new)
        maps = [dict(enumerate(p)) for p in generators]
        for a,b in itertools.combinations(range(9),2):
            edges = [(g[a],g[b]) for g in group]
            todo = set(range(9)); expected = []
            while todo:
                found = {min(todo)}
                while True:
                    bigger = found | {y for x,y in edges if x in found} | {x for x,y in edges if y in found}
                    if bigger == found:
                        break
                    found = bigger
                expected.append(sorted(found)); todo -= found
            actual,_ = closure(maps,list(range(9)),(a,b))
            assert actual == sorted(expected)
        results.append({'maps':maps,'group_size':len(group)})
    return results


def main():
    start = time.monotonic()
    sources = [plant(seed) for seed in range(696000,696016)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    small = tiny()
    controls = []
    for source in sources:
        b = bounds(source['maps'],list(range(68)))
        for a,c,size in b:
            if any(source['chart'][a][axis] == source['chart'][c][axis] for axis in (0,1)):
                assert size <= 9
        q = clique(list(range(68)),[(a,c) for a,c,size in b if size > 9])
        assert q['clique'] is None
        controls.append({'bounds':b,'search':q})
    negative = [{x:(x+1)%10 for x in range(10)},{x:1-x if x < 2 else x for x in range(10)}]
    nb = bounds(negative,list(range(10)))
    nq = clique(list(range(10)),[(a,b) for a,b,size in nb if size > 9])
    assert nq['clique'] is not None
    old = json.loads((ROOT/'experiments/ordered_joint_chart/result.json').read_text())
    maps = [{int(k):v for k,v in m.items()} for m in old['actual_maps']]
    labels = old['actual_labels']
    b = bounds(maps,labels)
    q = clique(labels,[(a,c) for a,c,size in b if size > 9])
    certificates = []
    if q['clique']:
        for pair in itertools.combinations(q['clique'],2):
            groups,proof = closure(maps,labels,pair,True)
            certificates.append({'initial':pair,'groups':groups,'proof':proof})
    result = {'tiny':small,'controls':controls,'negative':{'maps':negative,'bounds':nb,'search':nq},
              'actual':{'maps':maps,'labels':labels,'bounds':b,'search':q,'certificates':certificates},
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (ROOT/'data/corpus.json',ROOT/'experiments/ordered_joint_chart/result.json',
                                  HERE/'PLAN.md',HERE/'run.py',HERE/'sources.json')}}
    (HERE/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'seconds':result['seconds'],'actual_clique':q,'forbidden':sum(size>9 for _,_,size in b),
                      'control_calls':[c['search']['calls'] for c in controls]}))


if __name__ == '__main__':
    main()
