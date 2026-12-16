import hashlib
import itertools
import json
import time
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N927 = HERE.parent / "suffix_ring_jump"
N = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def walk(tree, a, c):
    queue = deque([(a,[])])
    seen = {a}
    while queue:
        node, path = queue.popleft()
        if node == c:
            return path
        for next_node, triplet, sign in tree[node]:
            if next_node not in seen:
                seen.add(next_node)
                queue.append((next_node,path+[(triplet,sign)]))
    return None


def geometry(triples, n):
    triples = sorted(set(triples))
    if any(a==c for a,_,c in triples):
        if any(a!=c for a,_,c in triples):
            return set(),{},[]
        return {0},{},[]
    jumps = set(range(1,n-1))
    by_start = defaultdict(dict)
    by_end = defaultdict(dict)
    required = {}
    tree = defaultdict(list)
    cycles = []
    for triplet in triples:
        a,_,c = triplet
        for from_map, source, dest in [(by_start,a,c),(by_end,c,a)]:
            for other,evidence in from_map[source].items():
                if other != dest:
                    required[tuple(sorted([dest,other]))] = [evidence,triplet]
            from_map[source][dest] = triplet
        path = walk(tree,a,c)
        if path is None:
            tree[a].append((c,triplet,1))
            tree[c].append((a,triplet,-1))
        else:
            loop = path + [(triplet,-1)]
            plus = sum(sign>0 for _,sign in loop)
            minus = sum(sign<0 for _,sign in loop)
            good = {j for j in jumps if (-j*(plus-minus)) % n in {e%n for e in range(-minus,plus+1)}}
            if good != jumps:
                cycles.append(dict(edges=loop,jumps=sorted(good)))
                jumps = good
    return jumps,required,cycles


def graph_conflict(edges,n):
    neighbors = defaultdict(set)
    for a,b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    for a,other in sorted(neighbors.items()):
        if len(other)>2:
            return dict(kind="DEGREE",label=a,neighbors=sorted(other))
    seen = set()
    for start in neighbors:
        if start in seen:
            continue
        component = {start}
        stack = [start]
        while stack:
            for other in neighbors[stack.pop()]:
                if other not in component:
                    component.add(other)
                    stack.append(other)
        seen |= component
        if len(component)<n and all(len(neighbors[a])==2 for a in component):
            return dict(kind="PROPER_CYCLE",labels=sorted(component))
    return None


def preflight():
    n = 5
    cases = 0
    for tail in itertools.permutations(range(1,n)):
        ring = (0,*tail)
        groups = defaultdict(list)
        for a,b,c in itertools.product(range(n),repeat=3):
            if a==b or c==b:
                continue
            reduced = [x for x in ring if x!=b]
            u = (reduced.index(c)-reduced.index(a))%(n-1)
            groups[u].append((a,b,c))
        for u,edges in groups.items():
            for subset in [edges,*itertools.combinations(edges,2)]:
                jumps,required,_ = geometry(subset,n)
                assert u in jumps
                for a,b in required:
                    assert (ring.index(a)-ring.index(b))%n in (1,n-1)
                assert graph_conflict(required,n) is None
                cases += 1
    assert graph_conflict({(0,1),(0,2),(0,3)},5)["kind"]=="DEGREE"
    assert graph_conflict({(0,1),(1,2),(0,2)},5)["kind"]=="PROPER_CYCLE"
    return cases


def evaluate(rows, windows, selected, ring):
    triples = {(name,t):tuple(row[t-2:t+1]) for name,row in rows.items() for t in range(3,len(row))}
    known = set(triples.values())
    parent = {triple:triple for triple in known}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for i in selected:
        a,p,b,q,n = windows[i]
        for k in range(1,n):
            x,y = triples[a,p+k],triples[b,q+k]
            parent[root(y)] = root(x)
    rank = {c:i for i,c in enumerate(ring)} if ring else None
    def jump(triple):
        a,b,c = triple
        distance = (rank[c]-rank[a])%N
        return distance-int(0 < (rank[b]-rank[a])%N < distance)
    rounds = 0
    while True:
        rounds+=1
        groups = defaultdict(list)
        for tri in sorted(known):
            groups[root(tri)].append(tri)
        records = []
        required = {}
        forced = {}
        distinct = []
        for representative, group in groups.items():
            jumps, edges, cycles = geometry(group,N)
            if rank is not None:
                values = {jump(tri) for tri in group}
                assert len(values)==1 and values<=jumps
                assert all((rank[a]-rank[b])%N in (1,N-1) for a,b in edges)
            if not jumps:
                return dict(status="CLASS_EMPTY",group=group,cycles=cycles,rounds=rounds)
            if len(jumps)==1:
                code = next(iter(jumps))
                if code in forced:
                    other = forced[code]
                    if root(other)!=root(representative):
                        parent[root(representative)] = root(other)
                        distinct.append((other,representative))
                else:
                    forced[code] = representative
            required.update(edges)
            if len(group)>1 and (edges or cycles or len(jumps)==1):
                records.append(dict(triples=group,jumps=sorted(jumps), cycles=cycles,
                                    edges=[[a,b,pair] for (a,b),pair in sorted(edges.items())]))
        bad = graph_conflict(required,N)
        if bad or not distinct:
            return dict(status="GRAPH_CONFLICT" if bad else "OPEN", conflict=bad, rounds=rounds,
                        required_edges=[[a,b,pair] for (a,b),pair in sorted(required.items())],
                        singleton_jumps=sorted(forced), restricted_classes=records,
                        input_classes=len(groups))


def main():
    output = HERE/"result.json"
    assert not output.exists()
    cases = preflight()
    source_path = N927/"sources.json"
    prior_path = N927/"result.json"
    corpus = ROOT/"data/corpus.json"
    raw = read(corpus)["full"]
    prior = read(prior_path)
    sources = read(source_path)
    witness = next(c["ring"] for c in prior["cases"] if c["label"]=="target2")
    outcomes = []
    for i,(rows,key) in enumerate([(s["rows"],s["ring"]) for s in sources]+[(raw,None)]):
        assert sum(map(len,rows.values()))==1036
        begin = time.monotonic()
        results = []
        for mask in range(1,8):
            selected = [j for j in range(3) if mask>>j&1]
            ring = key if i<2 else witness if mask==2 else None
            result = evaluate(rows,prior["windows"],selected,ring)
            if ring:
                assert result["status"]=="OPEN"
            results.append(dict(policy=selected,**result))
            assert time.monotonic()-begin < 60
        outcomes.append(results)
        print(i,[(r["policy"],r["status"],len(r.get("required_edges",[])),r.get("singleton_jumps")) for r in results],flush=True)
    files = [source_path,prior_path,corpus,HERE/"run.py",HERE/"PLAN.md"]
    output.write_text(json.dumps(dict(preflight=cases, outcomes=outcomes,
         hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}),indent=2))


if __name__=="__main__":
    main()
