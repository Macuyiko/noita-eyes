import hashlib
import itertools
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import z3
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N927 = HERE.parent/"suffix_ring_jump"
N929 = HERE.parent/"suffix_ring_short_sums"
TRIM = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
OUT = HERE/"corrected"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path,value):
    path.write_text(json.dumps(value,indent=2))


def encode(equations,bounds, mask, pin=None, orient_h3=True):
    q = []
    for c in range(83):
        rank = z3.Concat(*[z3.If(z3.Bool(f"rank_{c}_{b}"),z3.BitVecVal(1,1),z3.BitVecVal(0,1))
                          for b in reversed(range(7))])
        q.append(z3.ZeroExt(2,rank))
    goal = z3.Goal()
    goal.add(*[z3.ULT(r,83) for r in q])
    goal.add(*[a!=b for a,b in itertools.combinations(q,2)])
    if mask & 4 and orient_h3:
        goal.add(q[26]==0,q[57]==q[5]+1,z3.ULT(q[79],q[5]),z3.ULT(q[57],q[63]))
    else:
        goal.add(q[0]==0)
    if pin:
        assert len(pin)==83
        goal.add(*[q[code]==rank for rank,code in enumerate(pin)])
    def readout(word):
        a,b,c = word
        return (q[c]-q[a]-z3.If(z3.UGT(q[c],q[b]),z3.BitVecVal(1,9),z3.BitVecVal(0,9))
                +z3.If(z3.UGT(q[a],q[b]),z3.BitVecVal(1,9),z3.BitVecVal(0,9)))
    for tie in equations:
        if mask >> tie["policy"] & 1:
            v = readout(tie["left"])-readout(tie["right"])
            goal.add(z3.Or(v==0,v==82,v==-82))
    for b in bounds:
        x,y = b["labels"]
        goal.add(z3.Or(*[q[x]-q[y]==i for i in range(-82,83) if i%83 in b["residues"]]))
    out = z3.Then("simplify","bit-blast","tseitin-cnf")(goal)
    assert len(out)==1
    for clause in out[0]:
        for lit in clause.children() if z3.is_or(clause) else [clause]:
            atom = lit.arg(0) if z3.is_not(lit) else lit
            assert z3.is_bool(atom) and z3.is_const(atom)
    original = out[0].dimacs().encode("ascii")
    first,body = original.split(b"\n",1)
    _,_,reported,header_m = first.split()
    count = maximum = 0
    for line in body.splitlines():
        if line and not line.startswith(b"c"):
            tokens = list(map(int,line.split()))
            assert tokens.pop()==0
            maximum = max(maximum,max(map(abs,tokens),default=0))
            count += 1
    assert count==int(header_m)
    return f"p cnf {maximum} {count}\n".encode()+body, dict(declared=int(reported), maximum=maximum, clauses=count,
                         body_sha256=hashlib.sha256(body).hexdigest())


def load(path):
    clauses, names = [], {}
    for line in path.read_text().splitlines():
        if line.startswith("c "):
            _,index,name = line.split(maxsplit=2)
            if name.startswith("rank_"):
                names[name] = int(index)
        elif line and not line.startswith("p"):
            clause = list(map(int,line.split()))
            assert clause.pop()==0
            clauses.append(clause)
    return clauses,names


def child(path, base):
    clauses,names = load(path)
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as solver:
        begin = time.perf_counter()
        ok = solver.solve()
        elapsed = time.perf_counter()-begin
        result = dict(status="SAT" if ok else "UNSAT",seconds=elapsed,stats=solver.accum_stats())
        if ok:
            values = set(solver.get_model())
            assert all(any(x in values for x in clause) for clause in clauses)
            assert len(names)==83*7
            ranks = [sum(1<<b for b in range(7) if names[f"rank_{c}_{b}"] in values) for c in range(83)]
            assert sorted(ranks)==list(range(83))
            ring = sorted(range(83),key=lambda c:ranks[c])
            save(base.with_suffix(".assignment.json"),sorted(values,key=abs))
            result["ring"] = ring
        else:
            proof = solver.get_proof() or []
            if not proof or proof[-1].strip()!="0":
                proof.append("0")
            (base.with_suffix(".drat")).write_text("\n".join(proof)+"\n",encoding="ascii")
        save(base.with_suffix(".native.json"),result)
        print(result["status"],result["seconds"],result["stats"],flush=True)


def guarded(args,log,timeout):
    try:
        with log.open("w") as f:
            process = subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
        return process.returncode
    except subprocess.TimeoutExpired:
        return None


def attempt(case):
    mask,path,metadata = case
    base = OUT/f"policy{mask}"
    log = base.with_suffix(".log")
    status = guarded([sys.executable,"-B",str(HERE/"run.py"),str(path),str(base)],log,45)
    record = dict(mask=mask,cnf=metadata,cnf_sha256=sha(path),native_log_sha256=sha(log),exitcode=status)
    if status is None:
        record["status"] = "UNKNOWN_TIMEOUT"
    elif status:
        record["status"] = "WORKER_ERROR"
    else:
        native = read(base.with_suffix(".native.json"))
        record.update(native)
        if native["status"]=="UNSAT":
            proof = base.with_suffix(".drat")
            check = base.with_suffix(".verify.log")
            exitcode = guarded([str(TRIM),str(path),str(proof)],check,60)
            record.update(proof_sha256=sha(proof),proof_log_sha256=sha(check),
                          verified=exitcode==0 and "s VERIFIED" in check.read_text())
        else:
            record["assignment_sha256"] = sha(base.with_suffix(".assignment.json"))
    print(mask,record["status"],record.get("verified"),record.get("seconds"),flush=True)
    return record


def main():
    if len(sys.argv)>1:
        child(Path(sys.argv[1]),Path(sys.argv[2]))
        return
    OUT.mkdir()
    sources = read(N927/"sources.json")
    old = read(N927/"result.json")
    basis = read(N929/"result.json")["results"]
    bounds = read(N929/"chain.json")["outcomes"]
    corpus = ROOT/"data/corpus.json"
    full = read(corpus)["full"]
    assert all(sum(map(len,rows.values()))==1036 for rows in [full]+[s["rows"] for s in sources])
    pins = []
    h2 = next(case["ring"] for case in old["cases"] if case["label"]=="target2")
    for i,(ring,case,scope) in enumerate([(s["ring"],j,7) for j,s in enumerate(sources)]+[(h2,2,2)]):
        start = ring.index(0)
        ring = ring[start:]+ring[:start]
        dirs = basis[case]["equations"]
        # The source controls use the generic gauge instead of Eyes-only geometry.
        cnf,_ = encode(dirs,[],scope,ring,orient_h3=False)
        path = OUT/f"pinned{i}.cnf"
        path.write_bytes(cnf)
        with Solver(name="g4",bootstrap_with=load(path)[0]) as solver:
            assert solver.solve() is True
        pins.append(dict(cnf_sha256=sha(path),scope=scope))
    prepared = []
    for mask in range(1,7):
        path = OUT/f"policy{mask}.cnf"
        sat,meta = encode(basis[-1]["equations"],bounds[-1][mask-1]["restricted"],mask)
        path.write_bytes(sat)
        prepared.append((mask,path,meta))
    with ThreadPoolExecutor(max_workers=6) as pool:
        cases = list(pool.map(attempt,prepared))
    paths = [corpus,N927/"sources.json",N927/"result.json",N929/"result.json",N929/"chain.json",
             HERE/"PLAN.md",HERE/"ENCODING_CORRECTION.md",HERE/"run.py",HERE/"result.json",
             HERE/"invalid_export_run.py",TRIM]
    save(OUT/"result.json",dict(cases=cases,pin_checks=pins,
         hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}))


if __name__=="__main__":
    main()
