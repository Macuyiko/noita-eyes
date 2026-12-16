import hashlib
import itertools
import json
import runpy
from collections import defaultdict
from pathlib import Path

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
driver = runpy.run_path(str(HERE/"run.py"))
old = runpy.run_path(str(HERE.parent/"landing_skip_hidden_modes/check.py"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_profiles(rows,window,d):
    basis = {}
    rhs = []
    if window:
        (p,a,b),(q,c,e) = window["cells"]
        rhs.extend(({x:-1,y:1} if x!=y else {},d)
                   for x,y in zip(rows[p][a:b],rows[q][c:e],strict=True))
    rhs += [({17:1},0),({36:1},1)]
    for original,v in rhs:
        line = [original.get(i,0)%83 for i in range(83)]+[v%83]
        for i,prior in basis.items():
            if line[i]:
                line = [(a-line[i]*b)%83 for a,b in zip(line,prior,strict=True)]
        i = next((j for j in range(83) if line[j]),None)
        if i is None:
            if line[-1]:
                return None
            continue
        scale = pow(line[i],-1,83)
        basis[i] = [x*scale%83 for x in line]
    for i in reversed(basis):
        last = basis[i]
        for j,line in basis.items():
            if i!=j and line[i]:
                basis[j] = [(x-line[i]*y)%83 for x,y in zip(line,last,strict=True)]
    free = [i for i in range(83) if i not in basis]
    columns = []
    for i in range(83):
        if i in basis:
            line = basis[i]
            columns.append([-line[a]%83 for a in free]+[line[-1]])
        else:
            columns.append([int(a==i) for a in free]+[0])
    return np.array(columns,dtype=np.int64)


def audit_case(rows,ties,windows,which,answers):
    middles = defaultdict(set)
    for r in rows.values():
        for a,b,c in zip(r[1:],r[2:],r[3:]):
            if a!=c:
                middles[a,c].add(b)
    pairs = [tuple(tuple(rows[p][i-2:i+1]) for p,i in e["cells"]) for e in ties]
    triples = sorted({w for pair in pairs for w in pair if w[0]!=w[2] and len(middles[w[0],w[2]])==1})
    check_displacements = range(1,83) if which>=0 else (None,)
    assert [r["displacement"] for r in answers]==list(check_displacements)
    seen = []
    for r in answers:
        p = independent_profiles(rows,windows[which] if which>=0 else None,r["displacement"])
        d = r["displacement"]
        if r["status"]=="RANK":
            if r["certificate"]=="INCONSISTENT_ANCHORS":
                assert p is None
            else:
                a,b = r["certificate"]
                assert a!=b and np.array_equal(p[a],p[b])
            seen.append(d)
            continue
        assert p is not None and len(set(map(tuple,p)))==83
        assert r["fixed_labels"]==sum(not np.any(v[:-1]) for v in p)
        clauses,ids = driver["formula"](p,middles,pairs,which>=0)
        assert r["sha256"]==hashlib.sha256(json.dumps(clauses).encode()).hexdigest()
        assert r["clauses"]==len(clauses)
        if r["status"]=="BOOLEAN_UNSAT":
            assert list(map(list,clauses))==r["formula"]
            paths = r["certificate"]
            if paths:
                arcs = set()
                for clause in clauses:
                    x,y = clause*2 if len(clause)==1 else clause
                    arcs.update(((-x,y),(-y,x)))
                s,t = paths
                assert s[0]==t[-1] and s[-1]==t[0] and s[0]==-s[-1]
                assert all(edge in arcs for path in paths for edge in itertools.pairwise(path))
            else:
                assert () in clauses
            seen.append(d)
            continue
        assert r["status"]=="SURVIVES"
        bits = [ids[w[0],w[2]] for w in triples]
        with Solver(name="g4",bootstrap_with=clauses) as model:
            assert model.solve()
            assert r["tied_units"]==[-s*j for j,v in enumerate(bits,1) for s in (1,-1)
                                     if not model.solve(assumptions=[s*v])]
    valid = [set(x["tied_units"]) for x in answers if x["status"]=="SURVIVES"]
    return dict(excluded=seen,surviving=len(valid),common_units=sorted(set.intersection(*valid)) if valid else [])


def main():
    path = HERE/"result.json"
    saved = read(path)
    for rel,digest in saved["hashes"].items():
        assert sha(ROOT/rel)==digest
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    target = read(ROOT/"data/corpus.json")["full"]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    trees = read(HERE.parent/"landing_skip_translation_states/result.json")["cases"]
    controls = [audit_case(s["rows"],ties,t["windows"],-1,r) for s,t,r in zip(
        sources,trees[:2],saved["controls"],strict=True)]
    output = [audit_case(target,ties,trees[-1]["windows"],which,r) for which,r in enumerate(saved["target"])]
    _,_,_,_,base,bank,_ = old["context"](target,ties,2)
    previous = read(HERE.parent/"landing_skip_conditioned_rank/result.json")
    related = read(HERE.parent/"landing_skip_conditioned_rank/chords_audit.json")
    inherited = read(HERE.parent/"landing_skip_hidden_modes/result.json")["target"]
    shared = [tuple(p["clause"]) for cap in inherited for case in cap for p in case["fresh"]]
    for i,r in enumerate(output):
        earlier = previous["target"][0][i+1]
        assert earlier["which"]==i
        recent = [tuple(p["clause"]) for p in earlier["new"]]
        more = list(map(tuple,related["H1_new"])) if i==0 else []
        if i==0:
            recent += [tuple(p["clause"]) for p in read(HERE.parent/"landing_skip_conditioned_rank/h1.json")["outcome"]["new"]]
        with Solver(name="g4",bootstrap_with=[*base,*earlier["extra"],*sorted(bank),*shared,*recent,*more]) as solver:
            assert solver.solve()
            r["new_units"]= [lit for lit in r["common_units"] if solver.solve(assumptions=[-lit])]
    audit = dict(status="PASS",result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()),
                 controls=controls,target=output)
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(output)


if __name__=="__main__":
    main()
