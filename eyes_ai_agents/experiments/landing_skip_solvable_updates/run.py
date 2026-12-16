import hashlib
import itertools
import json
import random
from collections import defaultdict, deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
CONTROLS = HERE.parent/"suffix_ring_landing_skip/sources.json"
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def affine(state,parameters,p):
    a,b = state
    s,u = parameters
    first = (s*a+u)%p
    return (s*first+u)%p if first==b else first


def distinct_witness(left,right,p):
    s,u = left
    t,v = right
    assert left!=right
    if s!=t:
        x = (v-u)*pow((s-t)%p,-1,p)%p
        y = (s*x+u)%p
        return (x,next(b for b in range(p) if b not in (x,y)))
    if s!=1:
        x = (v-(s+1)*u)*pow(s*(s-1)%p,-1,p)%p
        return x,(s*x+u)%p
    if 2*u%p==v:
        return 0,u
    if 2*v%p==u:
        return 0,v
    return None


def small():
    all_pairs = 0
    for p in (3,5,7,11):
        states = list(itertools.permutations(range(p),2))
        maps = [(s,u) for s in range(1,p) for u in range(p)]
        readout = {code:tuple(affine(w,code,p) for w in states) for code in maps}
        for x,y in itertools.combinations(maps,2):
            witness = distinct_witness(x,y,p)
            observed = any(a==b for a,b in zip(readout[x],readout[y],strict=True))
            assert bool(witness)==observed
            if witness:
                assert witness[0]!=witness[1] and affine(witness,x,p)==affine(witness,y,p)
            all_pairs += 1
    inverse_checks = 0
    for perm in itertools.permutations(range(5)):
        inv = [perm.index(i) for i in range(5)]
        for x,b in itertools.permutations(range(5),2):
            plain = perm[x]
            c = perm[b] if plain==b else plain
            assert c!=b
            assert (inv[b] if inv[c]==b else inv[c])==x
            inverse_checks += 1
    return dict(affine_pairs=all_pairs,permutation_inverse=inverse_checks)


def two_orbits(template):
    rng = random.Random(961000)
    tail = sorted(set(range(P))-{66,5})
    rng.shuffle(tail)
    cycles = [[66,*tail[:40]],[5,*tail[40:]]]
    lookup = {x:(cycle,i) for cycle in cycles for i,x in enumerate(cycle)}
    rows = {}
    for p,row in template.items():
        output = row[:3]
        for _ in range(3,len(row)):
            x,b = output[-2:]
            ring,i = lookup[x]
            u = rng.choice((0,1,3))
            y = ring[(i+u)%len(ring)]
            if y==b:
                y = ring[(i+2*u)%len(ring)]
            output.append(y)
        rows[p] = output
    return dict(seed=961000,cycles=cycles,rows=rows)


def graph(rows):
    assert sum(map(len,rows.values()))==1036
    adjacency = defaultdict(list)
    continuation = defaultdict(lambda:defaultdict(list))
    for panel,row in rows.items():
        for i in range(3,len(row)):
            a,b,c = row[i-2:i+1]
            assert a!=b and b!=c
            adjacency[a].append((c,panel,i))
            adjacency[c].append((a,panel,i))
            continuation[a,b][c].append([panel,i])
    components = []
    trees = []
    left = set(range(P))
    while left:
        root = min(left)
        pending = deque([root])
        local = {root}
        links = []
        while pending:
            a = pending.popleft()
            for c,p,i in adjacency[a]:
                if c not in local:
                    pending.append(c)
                    local.add(c)
                    links.append([a,c,p,i])
        left -= local
        components.append(sorted(local))
        trees.append(links)
    most = max(continuation,key=lambda a:(len(continuation[a]),a))
    return dict(components=components,spanning_tree=trees,successors=dict(state=most,
        outcomes=sorted(continuation[most].items()),count=len(continuation[most])))


def main():
    path = HERE/"result.json"
    assert not path.exists()
    corpus = read(CORPUS)["full"]
    controls = read(CONTROLS)
    synthetic = two_orbits(corpus)
    sample = HERE/"two_orbits.json"
    sample.write_text(json.dumps(synthetic,separators=(",",":"))+"\n",encoding="ascii")
    cases = [graph(d) for d in [s["rows"] for s in controls]+[synthetic["rows"],corpus]]
    assert [len(c["components"]) for c in cases]==[1,1,2,1]
    assert sorted(cases[2]["components"])==sorted(sorted(x) for x in synthetic["cycles"])
    assert cases[-1]["successors"]["count"]>1
    sizes = [(list(map(len,r["components"])),r["successors"]["state"],r["successors"]["count"]) for r in cases]
    files = [CORPUS,CONTROLS,sample,Path(__file__).resolve(),HERE/"PLAN.md"]
    out = dict(preflight=small(),cases=cases,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files})
    path.write_text(json.dumps(out,separators=(",",":"))+"\n",encoding="ascii")
    print(sizes,flush=True)


if __name__=="__main__":
    main()
