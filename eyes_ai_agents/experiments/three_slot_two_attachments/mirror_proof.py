import json
import time
from unittest.mock import patch

from pysat.formula import IDPool
from pysat.solvers import Solver

import proof
from proof import CORPUS,HERE,RESULT,read,sha,verify_archive


def inspect(body,cap,known=None):
    created = []

    class Names(IDPool):
        def __init__(self):
            super().__init__()
            created.append(self)

    with patch.object(proof,"IDPool",Names):
        top,rows = proof.encode(body,[3,0,8,0],cap,known)
    names, = created
    return top,rows,names.obj2id


def build(body,cap,word=None):
    n = len(body)
    def image(u):
        return u^2 if u<4 else u

    mirrored = list(map(image,reversed(word))) if word else None
    gap,left,a = inspect(body,cap,word)
    high,right,b = inspect(body[::-1],cap,mirrored)
    clauses = left + [[lit+gap if lit>0 else lit-gap for lit in c] for c in right]

    def equate(x,y):
        if x is None and y is None:
            return
        if x is None:
            clauses.append([-y])
        elif y is None:
            clauses.append([-x])
        else:
            clauses.extend(([-x,y],[-y,x]))

    def from_b(key):
        v = b.get(key)
        return v+gap if v is not None else None

    for i in range(n):
        j = n-1-i
        for u in range(5):
            equate(a["type",i,u],from_b(("type",j,image(u))))
        for m in range(i+1,n):
            equate(a.get(("arc",i,m)),from_b(("arc",n-1-m,j)))

    def ends(term,typ,arrivals):
        # term iff generic and no arrivals at the reflected vertex.
        if term is not None:
            clauses.append([-term,typ])
            clauses.extend([-term,-edge] for edge in arrivals)
        clauses.append([-typ,*arrivals,*([term] if term is not None else [])])

    for i in range(n):
        j = n-1-i
        ends(a.get(("arc",i,n)),from_b(("type",j,4)),
             [v+gap for p in range(j) if (v:=b.get(("arc",p,j))) is not None])
        ends(from_b(("arc",j,n)),a["type",i,4],
             [v for p in range(i) if (v:=a.get(("arc",p,i))) is not None])
    return gap+high,clauses


def test(body,cap,word=None):
    top,clauses = build(body,cap,word)
    start = time.monotonic()
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as solver:
        deadline = time.monotonic()+45
        answer = None
        while answer is None and time.monotonic()<deadline:
            solver.conf_budget(5000)
            answer = solver.solve_limited()
        result = dict(status="SAT" if answer is True else "UNKNOWN",vars=top,
                      clauses=len(clauses),wall=time.monotonic()-start,cap=cap)
        if answer is True:
            model = set(solver.get_model())
            assert all(model.intersection(c) for c in clauses)
        if answer is not False:
            return result
        log = solver.get_proof() or []
    name = f"mirror_{int(cap)}"
    a,b,c = (HERE/(name+s) for s in (".cnf",".drat",".verify.log"))
    with a.open("x",encoding="ascii",newline="\n") as out:
        out.write(f"p cnf {top} {len(clauses)}\n")
        out.writelines(" ".join(map(str,row))+" 0\n" for row in clauses)
    if not log or log[-1].strip()!="0":
        log.append("0")
    b.write_text("\n".join(log)+"\n",encoding="ascii",newline="\n")
    result.update(status="VERIFIED_UNSAT" if verify_archive(a,b,c) else "UNVERIFIED",
                  files={x.name:sha(x) for x in (a,b,c)})
    return result


def main():
    prior, = (x for x in read(RESULT)["cases"] if x["name"]=="disjoint_HT")
    trial = read(HERE/"mirror.json")
    assert trial["eyes"]["status"]=="INFEASIBLE"
    control = test(prior["source"]["body"],True,prior["source"]["word"])
    assert control["status"]=="SAT"
    effects = []
    for cap in (False,True):
        actual = test(read(CORPUS)["full"]["W3"][3:],cap)
        effects.append(actual)
        print("bound",cap,actual["status"],actual["clauses"],round(actual["wall"],2),flush=True)
        if actual["status"]=="VERIFIED_UNSAT":
            break
    refs = (RESULT,CORPUS,HERE/"proof.py",HERE/"mirror.json",HERE/"MIRROR_PROOF_PLAN.md",HERE/"mirror_proof.py")
    (HERE/"mirror_proofs.json").write_text(json.dumps(dict(control=control,cases=effects,
           hashes={p.name:sha(p) for p in refs}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
