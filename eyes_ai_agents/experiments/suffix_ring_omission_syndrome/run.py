import hashlib
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N933 = HERE.parent/"suffix_ring_all_inside/result.json"
N927 = HERE.parent/"suffix_ring_jump"
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def row(eq):
    a,_,c = eq["left"]
    b,_,d = eq["right"]
    v = [0]*P
    for i,s in [(a,-1),(c,1),(b,1),(d,-1)]:
        v[i] = (v[i]+s)%P
    return v


def solve_system(matrix):
    m = len(matrix)
    a = [v[:] + [int(i==j) for j in range(m)] for i,v in enumerate(matrix)]
    pivots = {}
    k = 0
    for c in range(P):
        pick = next((i for i in range(k,m) if a[i][c]),None)
        if pick is None:
            continue
        a[k],a[pick] = a[pick],a[k]
        divisor = pow(a[k][c],-1,P)
        a[k] = [(v*divisor)%P for v in a[k]]
        for i,v in enumerate(a):
            if i!=k and v[c]:
                a[i] = [(x-v[c]*y)%P for x,y in zip(v,a[k])]
        pivots[c] = k
        k += 1
    free = [j for j in range(P) if j not in pivots]
    groups = defaultdict(list)
    expressions = {}
    for c in range(P):
        if c in pivots:
            line = a[pivots[c]]
            profile = tuple(-line[j]%P for j in free)
            expressions[c] = line[P:]
        else:
            profile = tuple(int(c==j) for j in free)
            expressions[c] = [0]*m
        groups[profile].append(c)
    forbidden = []
    for labels in groups.values():
        for x,y in itertools.combinations(labels,2):
            weights = [(b-a)%P for a,b in zip(expressions[x],expressions[y])]
            forbidden.append(dict(labels=[x,y],weights=[[i,v] for i,v in enumerate(weights) if v]))
    return dict(rank=k,left_nullspace=[v[P:] for v in a[k:]],collisions=forbidden)


def add(a,b):
    return tuple((x+y)%P for x,y in zip(a,b))


def neg(a):
    return tuple(-x%P for x in a)


def candidates(m, left, maximum):
    columns = [tuple(v[i] for v in left) for i in range(m)]
    signed = {(i,s):columns[i] if s==1 else neg(columns[i]) for i in range(m) for s in (1,-1)}
    zero = (0,)*len(left)
    if maximum==0:
        yield ()
    elif maximum==1:
        yield from ((t,) for t,v in signed.items() if v==zero)
    else:
        singles = defaultdict(list)
        if maximum==3:
            for t,v in signed.items():
                singles[v].append(t)
        for i,j in itertools.combinations(range(m),2):
            for s,t in itertools.product([1,-1],repeat=2):
                first,second = (i,s),(j,t)
                rhs = add(signed[first],signed[second])
                if maximum==2:
                    if rhs==zero:
                        yield (first,second)
                else:
                    for k,u in singles.get(neg(rhs),[]):
                        if k>j:
                            yield (first,second,(k,u))


def tiny():
    rng = random.Random(935000)
    for _ in range(120):
        m = 6
        parity = [[rng.randrange(4) for _ in range(m)] for _ in range(rng.randrange(4))]
        for k in range(4):
            expected = set()
            for ids in itertools.combinations(range(m),k):
                for signs in itertools.product([1,-1],repeat=k):
                    v = tuple(zip(ids,signs))
                    if all(sum(line[i]*s for i,s in v)%P==0 for line in parity):
                        expected.add(v)
            assert set(candidates(m,parity,k))==expected
    return 480


def validate_plant(system,eqs,key):
    index = {c:i for i,c in enumerate(key)}
    def bit(word):
        a,b,c = map(index.__getitem__,word)
        return int(0<(b-a)%P<(c-a)%P)
    rhs = [bit(e["left"])-bit(e["right"]) for e in eqs]
    for e,w in zip(eqs,rhs,strict=True):
        assert (sum(i*index[c] for c,i in enumerate(row(e)))-w)%P==0
    assert all(sum(a*b for a,b in zip(v,rhs))%P==0 for v in system["left_nullspace"])
    for c in system["collisions"]:
        x,y = c["labels"]
        assert sum(v*rhs[i] for i,v in c["weights"])%P == (index[y]-index[x])%P
    return sum(x!=0 for x in rhs)


def minimum(eqs,s,begin):
    m = len(eqs)
    checks = []
    collision_rows = [dict(c["weights"]) for c in s["collisions"]]
    witness = None
    for k in range(4):
        count = 0
        for rhs in candidates(m,s["left_nullspace"],k):
            count += 1
            if all(sum(line.get(i,0)*delta for i,delta in rhs)%P for line in collision_rows):
                witness = rhs
                break
        checks.append(dict(weight=k,consistent_examined=count,relaxed_survivor=witness is not None))
        assert time.monotonic()-begin<60
        if witness is not None:
            break
    return dict(search=checks,first=checks[-1]["weight"] if witness is not None else None,vector=witness)


def main():
    output = HERE/"result.json"
    assert not output.exists()
    corpus = ROOT/"data/corpus.json"
    rows = read(corpus)["full"]
    source_path = N927/"sources.json"
    sources = read(source_path)
    retained = read(N933)["retained"]
    check = tiny()
    cases = []
    for i,data in enumerate([s["rows"] for s in sources]+[rows]):
        assert sum(map(len,data.values()))==1036
        eqs = [dict(policy=t["policy"],cells=t["cells"],left=data[t["cells"][0][0]][t["cells"][0][1]-2:t["cells"][0][1]+1],
            right=data[t["cells"][1][0]][t["cells"][1][1]-2:t["cells"][1][1]+1]) for t in retained]
        begin = time.monotonic()
        policies = []
        for mask in range(1,8):
            use = [e for e in eqs if mask>>e["policy"]&1]
            system = solve_system([row(e) for e in use])
            plant_weight = validate_plant(system,use,sources[i]["ring"]) if i<2 else None
            policies.append(dict(mask=mask,plant_weight=plant_weight,**system))
        joint = minimum(eqs,policies[-1],begin)
        cases.append(dict(equations=eqs,policies=policies,joint=joint))
        print(i,[(s["rank"],len(s["collisions"])) for s in policies],joint,flush=True)
    deps = [corpus,source_path,N933,HERE/"run.py",HERE/"PLAN.md"]
    output.write_text(json.dumps(dict(cases=cases,tiny_checks=check,
        source_key_hashes=[hashlib.sha256(bytes(s["ring"])).hexdigest() for s in sources],
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps}),indent=2))


if __name__=="__main__":
    main()
