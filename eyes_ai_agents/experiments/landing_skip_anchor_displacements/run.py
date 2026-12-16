import hashlib
import itertools
import json
import runpy
import time
from collections import defaultdict, deque
from pathlib import Path

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
rank = runpy.run_path(str(HERE.parent/"landing_skip_low_rank/run.py"))
driver = rank["OLD"]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def row(entries,rhs=0):
    d = np.zeros(P+1,dtype=np.int64)
    for label,c in entries:
        d[label] += c
    d[-1] = rhs
    return d%P


def coordinates(panel,window,offset):
    equations = [row([(17,1)]),row([(36,1)],1)]
    if window:
        (a,b,c),(d,e,f) = window["cells"]
        equations.extend(row([(x,-1),(y,1)],offset)
                         for x,y in zip(panel[a][b:c],panel[d][e:f],strict=True))
    form,_,pivot = rank["reduce"](np.array(equations))
    if P in pivot:
        return None,"INCONSISTENT_ANCHORS"
    free = sorted(set(range(P))-set(pivot))
    profiles = np.zeros((P,len(free)+1),dtype=np.int64)
    profiles[free,:-1] = np.eye(len(free),dtype=np.int64)
    profiles[pivot,:-1] = -form[:len(pivot),free]%P
    profiles[pivot,-1] = form[:len(pivot),-1]
    first = {}
    for label,q in enumerate(profiles):
        old = first.setdefault(q.tobytes(),label)
        if label!=old:
            return None,[old,label]
    return profiles,None


def canonical(vector):
    indices = np.flatnonzero(vector)
    if not len(indices):
        return None,0
    first = int(vector[indices[0]])
    return (vector*pow(first,-1,P)%P).tobytes(),first


def formula(profiles,middles,pairs,target):
    ids = {ac:i for i,ac in enumerate(sorted(middles),1)}
    n = len(ids)
    clauses = set()

    def add(*clause):
        s = set(clause)
        if any(-v in s for v in s):
            return
        clauses.add(tuple(sorted(s,key=lambda x:(abs(x),x))))

    def forbid(i,b,j,c):
        add(i if not b else -i,j if not c else -j)

    def book(u):
        return n+u+1

    add(book(0))
    if target:
        add(book(1))
        add(book(82))
    for u in range(1,P):
        add(-book(u),-book(2*u%P))
    unequal = {canonical((profiles[a]-profiles[b])%P)[0]
               for a,b in itertools.combinations(range(P),2)}

    def cannot_zero(expr):
        return (not np.any(expr[:-1]) and expr[-1]!=0) or canonical(expr)[0] in unequal

    groups = defaultdict(list)
    inputs = {}
    for (a,c),i in ids.items():
        arc = (profiles[c]-profiles[a])%P
        midd = middles[a,c]
        choices = [0]
        if len(midd)==1:
            b = next(iter(midd))
            if not cannot_zero((profiles[a]+profiles[c]-2*profiles[b])%P):
                choices.append(1)
        if choices==[0]:
            add(-i)
        inputs[a,c] = []
        for bit in choices:
            expr = arc*(42 if bit else 1)%P
            inputs[a,c].append((bit,expr))
            family,factor = canonical(expr)
            assert family is not None
            groups[family].append((i,bit,factor))
            if not np.any(expr[:-1]):
                value = int(expr[-1])
                assert value!=0
                add(i if not bit else -i,book(value))
    for entries in groups.values():
        for (i,b,u),(j,c,v) in itertools.combinations(entries,2):
            if i!=j and (2*u%P==v or 2*v%P==u):
                forbid(i,b,j,c)
    for (a,_,c),(x,_,z) in pairs:
        if (a==c)!=(x==z):
            add()
        elif a!=c:
            for (left,u),(right,v) in itertools.product(inputs[a,c],inputs[x,z]):
                if cannot_zero((u-v)%P):
                    forbid(ids[a,c],left,ids[x,z],right)
    return sorted(clauses),ids


def contradiction(clauses):
    if () in clauses:
        return []
    adj = defaultdict(set)
    for c in clauses:
        a,b = c*2 if len(c)==1 else c
        adj[-a].add(b)
        adj[-b].add(a)

    def bfs(start,last):
        todo = deque([start])
        seen = {start:None}
        while todo and last not in seen:
            x = todo.popleft()
            for y in sorted(adj[x]):
                if y not in seen:
                    seen[y] = x
                    todo.append(y)
        if last not in seen:
            return []
        path = []
        while last is not None:
            path.append(last)
            last = seen[last]
        return path[::-1]

    for i in sorted(abs(i) for i in adj.keys()):
        a,b = bfs(i,-i),bfs(-i,i)
        if a and b:
            return [a,b]
    raise AssertionError("expected contradictory implication paths")


def examine(rows,locations,windows,which,source):
    words,pairs,_,available,_ = driver["prepare"](rows,locations)
    middles = defaultdict(set)
    for a,b,c in words.values():
        if a!=c:
            middles[a,c].add(b)
    start = time.monotonic()
    outcomes = []
    for d in range(1,83) if which>=0 else (None,):
        assert time.monotonic()-start<120
        profiles,error = coordinates(rows,windows[which] if which>=0 else None,d)
        if error:
            outcomes.append(dict(displacement=d,status="RANK",certificate=error))
            continue
        clauses,ids = formula(profiles,middles,pairs,source is None)
        if source:
            q = {x:i for i,x in enumerate(source["ring"])}
            scale = pow((q[36]-q[17])%P,-1,P)
            used = {x*scale%P for x in source["codes"]}
            modes = {i:((q[c]-q[a])*scale%P not in used) for (a,c),i in ids.items()}
            modes.update({len(ids)+u+1:u in used for u in range(P)})
            assert all(any(modes[abs(v)]==(v>0) for v in clause) for clause in clauses)
        checks = dict(displacement=d,clauses=len(clauses),sha256=hashlib.sha256(json.dumps(clauses).encode()).hexdigest(),
            fixed_labels=sum(not np.any(row[:-1]) for row in profiles))
        with Solver(name="g4",bootstrap_with=clauses) as solve:
            if not solve.solve():
                checks.update(status="BOOLEAN_UNSAT",certificate=contradiction(clauses),formula=clauses)
            else:
                bits = [ids[a,c] for a,_,c in available]
                units = [-sign*i for i,l in enumerate(bits,1) for sign in (1,-1)
                         if not solve.solve(assumptions=[sign*l])]
                checks.update(status="SURVIVES",tied_units=units)
        outcomes.append(checks)
    print(which,{s:sum(x["status"]==s for x in outcomes) for s in ("RANK","BOOLEAN_UNSAT","SURVIVES")},
          round(time.monotonic()-start,2),flush=True)
    return outcomes


def main():
    out = HERE/"result.json"
    assert not out.exists()
    corpus,source,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    geom = HERE.parent/"landing_skip_translation_states/result.json"
    controls = read(source)
    target = read(corpus)["full"]
    ties = read(policy)["retained"]
    locals_ = [p["windows"] for p in read(geom)["cases"]]
    assert all(sum(map(len,r.values()))==1036 for r in [s["rows"] for s in controls]+[target])
    proofs = [examine(s["rows"],ties,w,-1,s) for s,w in zip(controls,locals_[:2],strict=True)]
    cases = [examine(target,ties,locals_[2],which,None) for which in (0,1)]
    deps = [corpus,source,policy,geom, Path(__file__).resolve(),HERE/"PLAN.md",
            HERE.parent/"landing_skip_low_rank/run.py"]
    data = dict(controls=proofs,target=cases,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    out.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
