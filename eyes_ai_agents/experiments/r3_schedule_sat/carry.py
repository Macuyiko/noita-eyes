"""Extend the shared-state echo constraint across arbitrary ordinary lags."""

import json
from collections import Counter,defaultdict
from itertools import permutations,product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
SOURCE = HERE.parent/"r3_schedule_transport/result.json"


def sha(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rules(rows,k,s,n):
    permitted = (tuple(range(1,k)),(0,))
    impossible = {}
    for lag in range(n):
        tests = []
        for before,after in product((0,1),repeat=2):
            prev = {(h-lag*s)%n for h in permitted[before]}
            if prev.isdisjoint(permitted[after]):
                tests.append((before,after))
        impossible[lag] = tests
    for target,line in enumerate(rows):
        by_card = defaultdict(list)
        for end,card in enumerate(line[1:],1):
            by_card[card].append(end)
        for source,row in enumerate(rows):
            if source==target:
                continue
            for t,card in enumerate(row[1:],1):
                for u in by_card[card]:
                    if u-t < 2:
                        continue
                    for a,b in impossible[(u-t)%n]:
                        yield source,target,t,u,a,b


def route_map(rows,route):
    mask = defaultdict(int)
    for t,p in route:
        mask[t] |= p
    return [[bool(mask[t]>>p&1) for t in range(len(row))] for p,row in enumerate(rows)]


def violated(rows,route,clauses):
    active = route_map(rows,route)
    same = {}
    for p,q in product(range(len(rows)),repeat=2):
        if p!=q:
            same[p,q] = next((t for t,(a,b) in enumerate(zip(active[p],active[q])) if a!=b),
                             min(len(rows[p]),len(rows[q]))-1)
    prefix = []
    for f in active:
        sums = [0]
        for h in f:
            sums.append(sums[-1]+h)
        prefix.append(sums)
    failed = []
    for p,q,t,u,a,b in clauses:
        if (t<=same[p,q] and active[p][t]==bool(a) and active[q][u]==bool(b)
                and prefix[q][u]==prefix[q][t]):
            failed.append((p,q,t,u,a,b))
    return failed


def physically_verify(rows,tapes,q,g,s):
    charts = []
    n = len(q)
    count = 0
    for row,tape in zip(rows,tapes,strict=True):
        current = q
        states = [None]
        for t,h in enumerate(tape,1):
            assert current[h]==row[t]
            states.append(current)
            current = current[s:]+current[:s] if h else tuple(current[i] for i in g)
        charts.append(states)
    for p,q in product(range(len(rows)),repeat=2):
        if p==q:
            continue
        for t in range(1,min(len(rows[p]),len(rows[q]))):
            if charts[p][t]!=charts[q][t]:
                continue
            for u in range(t+1,len(rows[q])):
                if not tapes[q][u-2]:
                    break
                if rows[p][t]==rows[q][u]:
                    assert tapes[q][u-1]==(tapes[p][t-1]-(u-t)*s)%n
                    count += 1
    return count


def tiny():
    keys = list(permutations(range(5)))
    tapes = ((1,0,1,0,1,1),(1,1,1,0,1,0))
    pairs = relations = 0
    for q,g,s in product(keys,[g for g in keys if g.index(0)>=2],(2,3)):
        rows = []
        route = []
        for p,tape in enumerate(tapes):
            state = q
            row = [0]
            for t,h in enumerate(tape,1):
                row.append(state[h])
                if not h:
                    route.append((t,1<<p))
                state = state[s:]+state[:s] if h else tuple(state[i] for i in g)
            rows.append(row)
        # The exact transport statement is also checked at lag 1.
        relations += physically_verify(rows,tapes,q,g,s)
        assert not violated(rows,route,rules(rows,2,s,5))
        pairs += 1
    return pairs,relations


def main():
    original = HERE/"result.json"
    cases = json.loads(original.read_bytes())["cases"]
    plants = json.loads(SOURCE.read_bytes())["controls"][:2]
    actual = json.loads(CORPUS.read_bytes())
    rows = [actual["full"][n] for n in actual["names"]]
    assert sum(map(len,rows))==1036
    diagnostic = {}
    clauses = {}
    for i,f in enumerate(plants):
        tag = f"plant{i}"
        k,s = f["k"],f["s"]
        calibration = list(rules(f["rows"],k,s,83))
        known = [(t,1<<p) for p,row in enumerate(f["tapes"]) for t,h in enumerate(row,1) if h==0]
        assert not violated(f["rows"],known,calibration)
        proofs = []
        for r in cases[tag]["iterations"]:
            if "route" not in r:
                continue
            failing = sorted(violated(f["rows"],r["route"],calibration),key=lambda x:(x[3],x))
            proofs.append(dict(violations=len(failing),first=failing[0] if failing else None))
        diagnostic[tag] = dict(proofs=proofs,clauses=len(calibration),physical_relations=
                               physically_verify(f["rows"],f["tapes"],tuple(f["root"]),f["g"],s))
        positions = Counter(u-t for p,q,t,u,a,b in rules(rows,k,s,83))
        clauses[f"{k}_{s}"] = dict(total=sum(positions.values()),lag_max=max(positions),lags=positions)
        print(tag,"rejected",sum(bool(p["violations"]) for p in proofs),"of",len(proofs),
              "clauses",clauses[f"{k}_{s}"]["total"],flush=True)
    keys,typed = tiny()
    paths = (original,SOURCE,CORPUS,Path(__file__),HERE/"CARRY_PLAN.md")
    out = dict(controls=diagnostic,target_counts=clauses,tiny_keys=keys,tiny_relations=typed,
               hashes={str(p.relative_to(ROOT)):sha(p) for p in paths})
    (HERE/"carry.json").write_text(json.dumps(out,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
