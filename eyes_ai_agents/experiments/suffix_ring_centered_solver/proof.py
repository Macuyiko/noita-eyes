import hashlib
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path

import z3
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N927 = HERE.parent/"suffix_ring_jump"
N929 = HERE.parent/"suffix_ring_short_sums"
TRIM = HERE.parent/"ordered_unsat_proof/drat-trim.exe"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cnf(eqs, bounds, ring, target):
    q = [z3.BitVec(f"q{i}",9) for i in range(83)]
    goal = z3.Goal()
    goal.add(*[z3.ULT(x,83) for x in q])
    goal.add(*[q[a]!=q[b] for a,b in itertools.combinations(range(83),2)])
    if target:
        goal.add(q[26]==0,z3.ULT(q[79],q[5]),q[57]==q[5]+1,z3.ULT(q[57],q[63]))
    if ring:
        for pos, symbol in enumerate(ring):
            goal.add(q[symbol]==pos)
    def rank_without(a,b):
        return q[a]-z3.If(z3.UGT(q[a],q[b]),z3.BitVecVal(1,9),z3.BitVecVal(0,9))
    def jump(word):
        a,b,c = word
        return rank_without(c,b)-rank_without(a,b)
    for eq in eqs:
        raw = jump(eq["left"])-jump(eq["right"])
        goal.add(z3.Or(raw==0,raw==82,raw==-82))
    for b in bounds:
        x,y = b["labels"]
        values = [p for p in range(-82,83) if p%83 in b["residues"]]
        goal.add(z3.Or(*[q[x]-q[y]==value for value in values]))
    out = z3.Then("simplify","bit-blast","tseitin-cnf")(goal)
    assert len(out)==1
    raw = out[0].dimacs()
    return raw


def cnf_rows(path):
    clauses = []
    for line in path.read_text().splitlines():
        if line and line[0] not in "cp":
            row = list(map(int,line.split()))
            assert row.pop()==0
            clauses.append(row)
    return clauses


def produce(cnf_path, proof_path):
    start = time.perf_counter()
    with Solver(name="g4",bootstrap_with=cnf_rows(cnf_path),with_proof=True) as solver:
        sat = solver.solve()
        if sat is False:
            lines = solver.get_proof() or []
            if not lines or lines[-1].strip()!="0":
                lines.append("0")
            proof_path.write_text("\n".join(lines)+"\n",encoding="ascii")
        print(json.dumps(dict(status="SAT" if sat else "UNSAT",statistics=solver.accum_stats(),
                              seconds=time.perf_counter()-start)),flush=True)


def run_wall(args,log,seconds):
    try:
        with log.open("w",encoding="utf8") as handle:
            result = subprocess.run(args,stdout=handle,stderr=subprocess.STDOUT,timeout=seconds)
        return dict(exitcode=result.returncode, timeout=False,log_sha256=sha(log))
    except subprocess.TimeoutExpired:
        return dict(exitcode=None, timeout=True, log_sha256=sha(log))


def small():
    checks = 0
    for tail in itertools.permutations(range(1,5)):
        ring = (0,*tail)
        q = {c:i for i,c in enumerate(ring)}
        expressions = []
        for a,b,c in itertools.product(range(5),repeat=3):
            if a==b or b==c:
                continue
            omitted = [x for x in ring if x!=b]
            actual = (omitted.index(c)-omitted.index(a))%4
            encoded = q[c]-(q[c]>q[b])-q[a]+(q[a]>q[b])
            expressions.append((actual,encoded))
        for (a,b),(c,d) in itertools.product(expressions,repeat=2):
            assert (a==c)==((b-d)%512 in (0,4,508))
            checks+=1
    for x in range(-162,163):
        assert (x%82==0)==(x%512 in (0,82,430))
        checks+=1
    return checks


def main():
    if len(sys.argv)>1:
        produce(Path(sys.argv[1]),Path(sys.argv[2]))
        return
    assert not(HERE/"proof_result.json").exists()
    tiny = small()
    fixture = HERE/"proof_fixture.cnf"
    fixture.write_text("p cnf 2 4\n1 2 0\n1 -2 0\n-1 2 0\n-1 -2 0\n",encoding="ascii")
    fp = HERE/"proof_fixture.drat"
    produce(fixture,fp)
    positive_proof = run_wall([str(TRIM),str(fixture),str(fp)],HERE/"proof_fixture.log",10)
    assert not positive_proof["timeout"] and "s VERIFIED" in (HERE/"proof_fixture.log").read_text()
    eq_file, bound_file = N929/"result.json",N929/"chain.json"
    source_file = N927/"sources.json"
    eqs, bounds, sources = read(eq_file)["results"],read(bound_file)["outcomes"],read(source_file)
    corpus = ROOT/"data/corpus.json"
    rows = read(corpus)["full"]
    assert sum(map(len,rows.values()))==1036 and all(sum(map(len,s["rows"].values()))==1036 for s in sources)
    control = []
    for i, source in enumerate(sources):
        path = HERE/f"proof_control{i}.cnf"
        path.write_text(cnf(eqs[i]["equations"],bounds[i][-1]["restricted"],source["ring"],False),encoding="ascii")
        with Solver(name="g4",bootstrap_with=cnf_rows(path)) as solver:
            assert solver.solve() is True
        control.append(dict(case=i,status="SAT_PINNED",cnf_sha256=sha(path)))
    target = HERE/"proof_target.cnf"
    target.write_text(cnf(eqs[2]["equations"],bounds[2][-1]["restricted"],None,True),encoding="ascii")
    proof_path = HERE/"proof_target.drat"
    solve_log = HERE/"proof_target_native.log"
    native = run_wall([sys.executable,"-B",str(HERE/"proof.py"),str(target),str(proof_path)],solve_log,60)
    native_status = "TIMEOUT" if native["timeout"] else "ERROR"
    if native["exitcode"]==0:
        native_status = json.loads(solve_log.read_text().splitlines()[-1])["status"]
    verdict = "UNVERIFIED"
    verifier = None
    if native_status=="UNSAT" and proof_path.exists():
        verifier_log = HERE/"proof_target_verify.log"
        verifier = run_wall([str(TRIM),str(target),str(proof_path)],verifier_log,60)
        if not verifier["timeout"] and "s VERIFIED" in verifier_log.read_text():
            verdict = "VERIFIED_DRAT_UNSAT"
    deps = [HERE/"PROOF_PLAN.md",HERE/"proof.py",TRIM,eq_file,bound_file,source_file,corpus,target]
    result = dict(tiny_checks=tiny, controls=control, fixture=positive_proof, native=native,native_status=native_status,
                  proof_status=verdict, verifier=verifier, proof_sha256=sha(proof_path) if proof_path.exists() else None,
                  hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    (HERE/"proof_result.json").write_text(json.dumps(result,indent=2))
    print(native_status,verdict,flush=True)


if __name__=="__main__":
    main()
