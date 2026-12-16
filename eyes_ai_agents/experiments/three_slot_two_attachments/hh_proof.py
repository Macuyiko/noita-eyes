import json
import time
from unittest.mock import patch

from pysat.formula import IDPool
from pysat.solvers import Solver

import proof
from proof import CORPUS,HERE,RESULT,read,sha,verify_archive


def variables(body,third,word):
    saved = []

    class Names(IDPool):
        def __init__(self):
            super().__init__()
            saved.append(self.obj2id)

    with patch.object(proof,"IDPool",Names):
        top,clauses = proof.encode(body,third,False,word)
    return top,clauses,saved[0]


def formula(body,word=None):
    first = [3,0,7,0]
    back = [4,0,8,0]
    size,one,a = variables(body,first,word)
    extra,two,b = variables(body[::-1],back,word[::-1] if word else None)
    lines = one + [[x+size if x>0 else x-size for x in row] for row in two]

    def match(left,right):
        if left is None and right is None:
            return
        if left is None:
            lines.append([-right-size])
        elif right is None:
            lines.append([-left])
        else:
            lines.extend(([-left,right+size],[-right-size,left]))

    n = len(body)
    for i in range(n):
        j = n-1-i
        for u in range(5):
            match(a["type",i,u],b["type",j,u])
        for k in range(i+1,n):
            match(a.get(("arc",i,k)),b.get(("arc",n-1-k,j)))
    return size+extra,lines


def check(body,word=None):
    terms,clauses = formula(body,word)
    start = time.monotonic()
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as s:
        answer = None
        while answer is None and time.monotonic()<start+75:
            s.conf_budget(5000)
            answer = s.solve_limited()
        out = dict(status="SAT" if answer is True else "UNKNOWN",vars=terms,
                   clauses=len(clauses),wall=time.monotonic()-start)
        if answer is True:
            example = set(s.get_model())
            assert all(example.intersection(c) for c in clauses)
        if answer is not False:
            return out
        derivation = s.get_proof() or []
    cnf,drat,log = (HERE/("hh_bidi"+suffix) for suffix in (".cnf",".drat",".verify.log"))
    with cnf.open("x",encoding="ascii",newline="\n") as stream:
        stream.write(f"p cnf {terms} {len(clauses)}\n")
        stream.writelines(" ".join(map(str,line))+" 0\n" for line in clauses)
    if not derivation or derivation[-1].strip()!="0":
        derivation.append("0")
    drat.write_text("\n".join(derivation)+"\n",encoding="ascii",newline="\n")
    out.update(status="VERIFIED_UNSAT" if verify_archive(cnf,drat,log) else "UNVERIFIED",
               files={p.name:sha(p) for p in (cnf,drat,log)})
    return out


def main():
    row, = (x for x in read(RESULT)["cases"] if x["name"]=="disjoint_HH")
    assert row["third"]==[3,0,7,0]
    source = row["source"]
    control = check(source["body"],source["word"])
    assert control["status"]=="SAT"
    actual = check(read(CORPUS)["full"]["W3"][3:])
    print(actual["status"],actual["clauses"],actual["wall"],flush=True)
    files = (RESULT,CORPUS,HERE/"proof.py",HERE/"HH_PROOF_PLAN.md",HERE/"hh_proof.py")
    (HERE/"hh_proofs.json").write_text(json.dumps(dict(control=control,actual=actual,
          hashes={p.name:sha(p) for p in files}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
