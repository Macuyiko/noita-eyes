import itertools
import json
import runpy
from collections import defaultdict
from pathlib import Path

import numpy as np
from pysat.solvers import Solver

from geometry import CORE,state_rows


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
driver = CORE["OLD"]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(row):
    at = np.flatnonzero(row)
    if not len(at):
        return None,0
    head = int(row[at[0]])
    key = (row*pow(head,-1,P)%P).tobytes()
    return key,head


def build(rows,loc,windows,which):
    words,_,_,available,_ = driver["prepare"](rows,loc)
    matrix = []
    for group,_,((a,_,c),(b,_,d)) in state_rows(rows,windows):
        if group!=which:
            continue
        v = np.zeros(P,dtype=np.int64)
        for x,w in [(a,-1),(c,1),(b,1),(d,-1)]:
            v[x] += w
        matrix.append(v%P)
    raw = np.array(matrix,dtype=np.int64).reshape(-1,P)
    form,_,pivots = CORE["reduce"](raw)
    free = sorted(set(range(P))-set(pivots))
    basis = np.eye(P,dtype=np.int64)[:,free]
    basis[pivots] = -form[:len(pivots),free]%P
    assert len({row.tobytes() for row in basis})==P
    unequal_forms = {normalize((basis[a]-basis[b])%P)[0] for a,b in itertools.combinations(range(P),2)}
    endings = defaultdict(set)
    for a,b,c in set(words.values()):
        if a!=c:
            endings[a,c].add(b)
    ids = {k:i+1 for i,k in enumerate(sorted(endings))}
    groups = defaultdict(list)
    clauses = set()
    forced = {}
    for (a,c),i in ids.items():
        if len(endings[a,c])>1:
            clauses.add((-i,))
            forced[i] = "different_middle"
            chart = [0]
        else:
            b = next(iter(endings[a,c]))
            midpoint = normalize((basis[a]+basis[c]-2*basis[b])%P)[0]
            if midpoint in unequal_forms:
                clauses.add((-i,))
                forced[i] = "midpoint_collision"
                chart = [0]
            else:
                chart = [0,1]
        key,value = normalize((basis[c]-basis[a])%P)
        assert key is not None
        groups[key].append((i,value,chart))
    for nodes in groups.values():
        for (i,ai,mi),(j,aj,mj) in itertools.combinations(nodes,2):
            for b,c in itertools.product(mi,mj):
                x,y = ai*(42 if b else 1)%P,aj*(42 if c else 1)%P
                if x==2*y%P or y==2*x%P:
                    clauses.add((i if not b else -i,j if not c else -j))
    return clauses,[ids[a,c] for a,_,c in available],ids,forced


def project(clauses,source):
    involved = {abs(v) for c in clauses for v in c}
    singles,pairs = [],[]
    with Solver(name="g4",bootstrap_with=sorted(clauses)) as sat:
        if not sat.solve():
            return None
        decided = {}
        for j,l in enumerate(source,1):
            if l not in involved:
                continue
            for sign in (+1,-1):
                if not sat.solve(assumptions=[sign*l]):
                    decided[j] = -sign
                    singles.append((-sign*j,))
        remaining = [(j,l) for j,l in enumerate(source,1) if l in involved and j not in decided]
        for (j,a),(k,b) in itertools.combinations(remaining,2):
            for s,t in itertools.product((1,-1),repeat=2):
                if not sat.solve(assumptions=[s*a,t*b]):
                    pairs.append((-s*j,-t*k))
    return sorted(singles+pairs)


def preflight():
    checks = 0
    for a,b in itertools.combinations([(x,y) for x,y in itertools.product((1,-1,2,-2,3,-3),repeat=2)
                                       if abs(x)!=abs(y)],2):
        clauses = {a,b}
        valid = [dict(zip(range(1,4),signs,strict=True)) for signs in itertools.product((1,-1),repeat=3)
                 if all(any(row[abs(v)]*v>0 for v in c) for c in clauses
                        for row in [dict(zip(range(1,4),signs,strict=True))])]
        result = project(clauses,[1,3])
        assert (result is None)==(not valid)
        if valid:
            projected = [dict(zip((1,2),v,strict=True)) for v in itertools.product((1,-1),repeat=2)]
            for x in projected:
                assert (any(a[1]==x[1] and a[3]==x[2] for a in valid))==all(
                    any(x[abs(v)]*v>0 for v in c) for c in result)
        checks += 1
    return checks


def main():
    out = HERE/"chords.json"
    assert not out.exists()
    corpus,src,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    origins = read(src)
    rows = [s["rows"] for s in origins]+[read(corpus)["full"]]
    loc = read(policy)["retained"]
    geom = HERE.parent/"landing_skip_translation_states/result.json"
    shapes = [p["windows"] for p in read(geom)["cases"]]
    results = []
    for i,(data,w) in enumerate(zip(rows,shapes,strict=True)):
        cases = []
        for which in ((-1,) if i<2 else (0,1,2)):
            clauses,tied,ids,forced = build(data,loc,w,which)
            proj = project(clauses,tied)
            if i<2:
                s = origins[i]
                q = {x:j for j,x in enumerate(s["ring"])}
                book = set(s["codes"])
                flags = {z:bool((q[c]-q[a])%83 not in book) for (a,c),z in ids.items()}
                assert all(any(flags[abs(v)]==(v>0) for v in clause) for clause in clauses)
                assert proj is not None
            cases.append(dict(which=which,projected=proj,clauses=sorted(clauses),
                              forced=forced,chords=[list(k) for k in ids],tied=tied))
            print(i,which,len(clauses),len(proj) if proj is not None else None,flush=True)
        results.append(cases)
    deps = [corpus,src,policy,geom,Path(__file__).resolve(),HERE/"CHORD_PLAN.md",HERE/"geometry.py"]
    out.write_text(json.dumps(dict(cases=results,small_checks=preflight(),
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps}),separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
