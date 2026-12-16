import hashlib
import itertools
import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
SOURCES = HERE.parent/"suffix_ring_landing_skip/sources.json"
POLICY = HERE.parent/"suffix_ring_all_inside/result.json"
P = 83
CAP = 4


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(rows, locations):
    words = {(p,t):tuple(row[t-2:t+1]) for p,row in rows.items() for t in range(3,len(row))}
    assert len(words)==1009
    middles = defaultdict(set)
    for a,b,c in words.values():
        middles[a,c].add(b)
    pairs = [tuple(words[tuple(cell)] for cell in e["cells"]) for e in locations]
    triples = sorted(set(itertools.chain.from_iterable(pairs)))
    labels = sorted({x for w in triples for x in w})
    available = [w for w in triples if w[0]!=w[2] and len(middles[w[0],w[2]])==1]
    modes = {w:i for i,w in enumerate(available)}
    return words,pairs,labels,available,modes


def coefficients(pairs, labels, available, modes, chosen):
    index = {v:i for i,v in enumerate(labels)}
    result = np.zeros((len(pairs)+len(chosen),len(labels)),dtype=np.int64)
    for i,(left,right) in enumerate(pairs):
        for triple,sign in [(left,1),(right,-1)]:
            a,_,c = triple
            unit = (42 if modes.get(triple) in chosen else 1)*sign
            result[i,index[c]] += unit
            result[i,index[a]] -= unit
    for i,j in enumerate(chosen,len(pairs)):
        a,b,c = available[j]
        result[i,index[a]] += 1
        result[i,index[b]] -= 2
        result[i,index[c]] += 1
    return result%P


def elimination(matrix):
    m,n = matrix.shape
    a = np.concatenate((matrix,np.eye(m,dtype=np.int64)),axis=1)
    pivots = {}
    for j in range(n):
        r = len(pivots)
        found = np.flatnonzero(a[r:,j])
        if not len(found):
            continue
        cand = r+int(found[0])
        if cand!=r:
            a[[r,cand]] = a[[cand,r]]
        pivot = a[r] * pow(int(a[r,j]),-1,P) % P
        a = (a-a[:,j,None]*pivot)%P
        a[r] = pivot
        pivots[j] = r
    remain = [j for j in range(n) if j not in pivots]
    profiles = defaultdict(list)
    expression = np.zeros((n,m),dtype=np.int64)
    for j in range(n):
        if j in pivots:
            r = pivots[j]
            profile = tuple((-a[r,remain])%P)
            expression[j] = a[r,n:]
        else:
            profile = tuple(int(c==j) for c in remain)
        profiles[profile].append(j)
    collisions = [pair for g in profiles.values() for pair in itertools.combinations(g,2)]
    return collisions,expression


def certify(pairs,labels,available,modes,chosen):
    matrix = coefficients(pairs,labels,available,modes,chosen)
    collisions,expr = elimination(matrix)
    if not collisions:
        return None
    supports = [set(modes[w] for w in pair if w in modes)-set(chosen) for pair in pairs]
    xs,ys = np.array(collisions).T
    differential = (expr[xs]-expr[ys])%P
    counts = (differential!=0).sum(axis=1)
    winner = None
    for i in np.argsort(counts,kind="stable")[:64]:
        row = differential[i]
        support = np.flatnonzero(row).tolist()
        children = sorted(set().union(*(supports[j] for j in support if j<len(pairs))))
        data = dict(pair=[labels[int(xs[i])],labels[int(ys[i])]],
                    weights=[[j,int(row[j])] for j in support], children=children)
        if winner is None or len(children)<len(winner["children"]):
            winner = data
        if not children:
            break
    return winner


def control(source, words, pairs, labels, available, modes):
    ring,code = source["ring"],set(source["codes"])
    rank = {x:i for i,x in enumerate(ring)}
    selected = set()
    inputs = {}
    for loc,(x,y,z) in words.items():
        a,b,c = rank[x],rank[y],rank[z]
        allowed = []
        for u in code:
            d = (a+u)%P
            if (d if d!=b else (d+u)%P)==c:
                allowed.append(u)
        assert len(allowed)==1
        u = allowed[0]
        inputs[loc] = u
        if (a+u)%P==b:
            selected.add((x,y,z))
    involved = set(itertools.chain.from_iterable(pairs))
    assert selected&involved <= set(available)
    selected_ids = tuple(sorted(modes[w] for w in selected&involved))
    matrix = coefficients(pairs,labels,available,modes,selected_ids)
    assert not np.any(matrix @ np.array([rank[x] for x in labels]) % P)
    return dict(actual_distinct_skips=len(selected_ids),
                actual_skipped_cells=sum((rank[w[0]]+inputs[t])%P==rank[w[1]] for t,w in words.items()),
                skip_ids=selected_ids)


def search(rows, locations, source):
    words,pairs,labels,available,modes = prepare(rows,locations)
    started = time.monotonic()
    proofs = {}
    checks = []

    def explore(chosen,limit,seen):
        if time.monotonic()-started>=45:
            raise TimeoutError
        if chosen in seen:
            return None
        seen.add(chosen)
        if chosen not in proofs:
            proof = certify(pairs,labels,available,modes,chosen)
            proofs[chosen] = proof
        else:
            proof = proofs[chosen]
        if proof is None:
            return chosen
        if len(chosen)<limit:
            for child in proof["children"]:
                found = explore(tuple(sorted((*chosen,child))),limit,seen)
                if found is not None:
                    return found
        return None

    for limit in range(CAP+1):
        seen = set()
        try:
            found = explore((),limit,seen)
        except TimeoutError:
            checks.append(dict(limit=limit,status="UNKNOWN",visited=len(seen)))
            break
        checks.append(dict(limit=limit,status="SURVIVES" if found is not None else "COLLISIONS",
                           visited=len(seen),survivor=found))
        if found is not None:
            break
    return dict(available=available,checks=checks,
                proofs=[dict(chosen=key,certificate=proof) for key,proof in sorted(proofs.items())],
                control=control(source,words,pairs,labels,available,modes) if source else None,
                elapsed=time.monotonic()-started)


def main():
    output = HERE/"result.json"
    assert not output.exists()
    shape = read(CORPUS)["full"]
    sources = read(SOURCES)
    locations = read(POLICY)["retained"]
    assert [sum(e["policy"]==k for e in locations) for k in range(3)]==[30,31,32]
    cases = []
    for i,rows in enumerate([p["rows"] for p in sources]+[shape]):
        assert sum(map(len,rows.values()))==1036
        result = search(rows,locations,sources[i] if i<2 else None)
        cases.append(result)
        print(i,len(result["available"]),result["checks"],result["control"],round(result["elapsed"],3),flush=True)
    deps = [CORPUS,SOURCES,POLICY,Path(__file__).resolve(),HERE/"PLAN.md"]
    data = dict(cases=cases,hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in deps},
                key_hashes=[sha(bytes(p["ring"])) for p in sources],numpy=np.__version__)
    output.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
