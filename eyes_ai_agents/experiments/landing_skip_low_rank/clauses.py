import hashlib
import itertools
import json
import runpy
import subprocess
import threading
import time
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
core = runpy.run_path(str(HERE/"run.py"))
OLD = core["OLD"]
CHORD = core["CHORD"]
TRIM = HERE.parent/"ordered_unsat_proof/drat-trim.exe"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rank_clause(pairs,modes,selected,cert):
    relevant = set()
    for i,w in cert["weights"]:
        if i<len(pairs):
            relevant.update(modes[word] for word in pairs[i] if word in modes)
        else:
            relevant.add(selected[i-len(pairs)])
    return tuple(-(i+1) if i in selected else i+1 for i in sorted(relevant))


def tables_clauses(tables):
    out = []
    for flags,allowed in tables:
        idx = sorted(flags)
        for values in itertools.product((0,1),repeat=len(idx)):
            bits = frozenset(x for x,b in zip(idx,values,strict=True) if b)
            if bits not in allowed:
                out.append(tuple(-(x+1) if b else x+1 for x,b in zip(idx,values,strict=True)))
    return out


def main():
    out = HERE/"clauses.json"
    assert not out.exists()
    all_rows = read(OLD["CORPUS"])["full"]
    assert sum(map(len,all_rows.values()))==1036
    _,pairs,labels,available,modes = OLD["prepare"](all_rows,read(OLD["POLICY"])["retained"])
    q = core["Quotient"](pairs,labels,available,modes)
    logs = read(CHORD/"result.json")["cases"][-1]
    mode_audit = read(CHORD/"audit.json")["cases"][-1]
    tables = core["COMBINED"]["local_domains"](logs,mode_audit,available)
    limit = CardEnc.atmost(lits=list(range(1,len(available)+1)),bound=5,encoding=EncType.seqcounter)
    state = HERE/"result.json"
    rank_proofs = read(state)["cases"][-1]["proofs"]
    collision_rows = {rank_clause(pairs,modes,p["selected"],p["rule"]["rank"])
        for p in rank_proofs if p["rule"].get("rank") is not None}
    clauses = [tuple(c) for c in limit.clauses]+tables_clauses(tables)+sorted(collision_rows)
    initial_size = len(clauses)
    known = set(clauses)
    fresh = []
    status = "UNKNOWN_TIME"
    survivor = None
    proof = None
    start = time.monotonic()
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as solver:
        for i in range(4097):
            remain = 60-(time.monotonic()-start)
            if remain<=0:
                break
            timer = threading.Timer(remain,solver.interrupt)
            timer.start()
            try:
                found = solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if found is None:
                break
            if not found:
                status = "UNSAT_CANDIDATE"
                proof = solver.get_proof()
                break
            selected = tuple(sorted(x-1 for x in solver.get_model() if 0<x<=len(available)))
            assert len(selected)<=5 and all(set(selected)&f in a for f,a in tables)
            if i==4096:
                status = "UNKNOWN_CERT_LIMIT"
                break
            cert = q.find(selected)
            if cert is None:
                status = "SURVIVES"
                assert OLD["certify"](pairs,labels,available,modes,selected) is None
                survivor = selected
                break
            clause = rank_clause(pairs,modes,selected,cert)
            assert clause not in known
            fresh.append(dict(selected=selected,certificate=cert,clause=clause))
            solver.add_clause(clause)
            clauses.append(clause)
            known.add(clause)
    elapsed = time.monotonic()-start
    cnf = HERE/"cap5.cnf"
    with cnf.open("w",encoding="ascii") as handle:
        handle.write(f"p cnf {limit.nv} {len(clauses)}\n")
        for clause in clauses:
            handle.write(" ".join(map(str,(*clause,0)))+"\n")
    verify = None
    if proof is not None:
        check_proof = HERE/"cap5.drat"
        if not proof or proof[-1].strip()!="0":
            proof.append("0")
        check_proof.write_text("\n".join(proof)+"\n",encoding="ascii")
        log = HERE/"cap5.verify.log"
        with log.open("wb") as stdout:
            try:
                subprocess.run([str(TRIM),str(cnf),str(check_proof)],stdout=stdout,stderr=subprocess.STDOUT,timeout=60)
            except subprocess.TimeoutExpired:
                pass
        verified = b"s VERIFIED" in log.read_bytes()
        status = "VERIFIED_UNSAT" if verified else status
        verify = dict(proof_sha256=sha(check_proof),log_sha256=sha(log),verified=verified)
    paths = [state,HERE/"audit.json",CHORD/"result.json",CHORD/"audit.json",OLD["CORPUS"],
             OLD["POLICY"],HERE/"CLAUSE_PLAN.md",Path(__file__).resolve(),HERE/"run.py",TRIM,cnf]
    record = dict(status=status,seconds=elapsed,survivor=survivor,variables=limit.nv,
        initial=initial_size,old_rank_clauses=len(collision_rows),table_clauses=len(tables_clauses(tables)),
        cardinality_clauses=len(limit.clauses),final=len(clauses),fresh=fresh,
        verify=verify,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths})
    out.write_text(json.dumps(record,separators=(",",":"))+"\n",encoding="ascii")
    print(status,round(elapsed,3),len(fresh),survivor,flush=True)


if __name__=="__main__":
    main()
