"""Measure cross-branch literal matches and exactly test a shared R3 clock."""

import hashlib
import json
import random
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
P = 83
ALL = (1<<P)-1
GROUPS = (("E1","W1","E2"),("W2","E3","W3"),("E4","W4","E5"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rates(rows,start,stop):
    pairs = []
    width = stop-start
    for i,j in combinations(range(3),2):
        for x,y in product(GROUPS[i],GROUPS[j]):
            a,b = rows[x],rows[y]
            fork = next(t for t in range(1,min(len(a),len(b))) if a[t] != b[t])
            begin = max(start,fork)
            aa,bb = a[begin:stop],b[begin:stop]
            length = len(aa)
            assert length > 0
            same = [sum(aa[t] == bb[(t+k)%length] for t in range(length)) for k in range(length)]
            hits = [begin+t for t in range(length) if aa[t] == bb[t]]
            pairs.append(dict(panels=[x,y],groups=[i,j],fork=fork,start=begin,
                              circular_counts=same,matched=hits))
    distribution = []
    for i,j in product(range(width),repeat=2):
        phase = [0,i,j]
        distribution.append(sum(p["circular_counts"][(phase[p["groups"][1]]-phase[p["groups"][0]])%
                                                       len(p["circular_counts"])] for p in pairs))
    return dict(interval=[start,stop],pairs=pairs,phases=distribution,
                opportunities=sum(len(p["circular_counts"]) for p in pairs),
                uniform_pair_expectation=sum(sum(p["circular_counts"])/len(p["circular_counts"]) for p in pairs))


def slot_indices(mask):
    while mask:
        value = mask & -mask
        yield value.bit_length()-1
        mask -= value


def inject(domains):
    assigned = [-1]*P
    for c in sorted(domains,key=lambda v:(domains[v].bit_count(),v)):
        seen = set()
        reached = set()

        def extend(x):
            reached.add(x)
            for slot in slot_indices(domains[x]):
                if slot in seen:
                    continue
                seen.add(slot)
                if assigned[slot] < 0 or extend(assigned[slot]):
                    assigned[slot] = x
                    return True
            return False

        if not extend(c):
            allowed = set().union(*(set(slot_indices(domains[x])) for x in reached))
            assert len(allowed) < len(reached)
            return None,[sorted(reached),sorted(allowed)]
    return assigned,None


def valid_strides(k):
    return [s for s in range(1,P) if all((h-s)%P >= k for h in range(1,k))]


def horizon(rows,k,stride):
    domains = {}
    last = None
    maximum = min(map(len,rows))
    for at in range(1,maximum):
        active = sum(1<<((h+(at-1)*stride)%P) for h in range(1,k))
        for row in rows:
            c = row[at]
            domains[c] = domains.get(c,ALL) & active
        key,bound = inject(domains)
        if key is None:
            return dict(stop=at,previous=last,hall=bound)
        last = key
    return dict(stop=maximum,previous=last,hall=None)


def calibrate(rows,k,stride,seed):
    rng = random.Random(seed)
    root = rng.sample(range(P),P)
    plain = [[rng.randrange(1,k) for _ in row[1:]] for row in rows]
    cipher = [[rng.randrange(P)]+[root[(h+i*stride)%P] for i,h in enumerate(out)] for out in plain]
    assert all(a != b for row in cipher for a,b in zip(row[1:],row[2:]))
    positive = horizon(cipher,k,stride)
    assert positive["hall"] is None
    altered = [list(row) for row in cipher]
    altered[0][21] = altered[0][20]
    negative = horizon(altered,k,stride)
    assert negative["stop"] == 21 and negative["hall"]
    return dict(chart=root,rows=cipher,altered=altered,width=k,stride=stride,positive=positive,negative=negative)


def main():
    raw = json.loads(CORPUS.read_bytes())
    rows = raw["full"]
    names = raw["names"]
    assert sum(len(rows[q]) for q in names) == 1036
    compare = [rates(rows,a,b) for a,b in ((3,25),(37,59))]
    for data in compare:
        tallies = data["phases"]
        print(data["interval"],tallies[0],data["opportunities"],data["uniform_pair_expectation"],
              sum(t >= tallies[0] for t in tallies),max(tallies[1:]),flush=True)
    scopes = {"joint":names} | {f"group-{i}":g for i,g in enumerate(GROUPS,1)}
    results = {}
    for size in (27,37):
        family = {}
        for scope,chosen in scopes.items():
            family[scope] = {s:horizon([rows[p] for p in chosen],size,s) for s in valid_strides(size)}
        results[size] = family
        print(size,{scope:max(r["stop"] for r in result.values()) for scope,result in family.items()},flush=True)
    controls = [calibrate([rows[p] for p in names],k,s,115400+i)
                for i,(k,s) in enumerate(((27,29),(37,37)))]
    receipt = dict(comparisons=compare,clock=results,controls=controls,
                   hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in
                           (CORPUS,Path(__file__),HERE/"PLAN.md")})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
