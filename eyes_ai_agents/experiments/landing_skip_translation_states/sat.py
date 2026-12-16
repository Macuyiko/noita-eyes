import hashlib
import itertools
import json
import runpy
import threading
import time
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REL = HERE.parent/"landing_skip_relative_modes"
code = runpy.run_path(str(REL/"run.py"))
core, driver = code["core"],code["driver"]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def translation(pairs,ids,locations,joint):
    m,n = len(pairs),len(ids)
    T = [n+2*m+i+1 for i in range(3)]
    clauses = []
    for entry in joint:
        mask = entry["mask"]
        if entry["proof"] and mask.bit_count()<=2:
            clauses.append(tuple(-T[i] for i in range(3) if mask>>i&1))
    for j,((left,right),loc) in enumerate(zip(pairs,locations,strict=True)):
        flag = T[loc["policy"]]
        pos,neg = code["mode_vars"](n,j)
        clauses.extend(((-flag,-pos),(-flag,-neg)))
        if left in ids and right in ids:
            clauses.append(tuple(sorted({-(ids[left]+1),-(ids[right]+1)})+[flag]))
    return clauses


def main():
    out = HERE/"sat.json"
    assert not out.exists()
    corpus,source,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    old_result = HERE.parent/"landing_skip_low_rank/result.json"
    chord = HERE.parent/"landing_skip_chord_logs"
    log_file,log_audit = chord/"result.json",chord/"audit.json"
    planted = read(source)
    datasets = [s["rows"] for s in planted]+[read(corpus)["full"]]
    joint = read(HERE/"joint.json")["cases"]
    loc = read(policy)["retained"]
    control = []
    for i,(rows,proofs,logs,auditable) in enumerate(zip(datasets,read(old_result)["cases"],
            read(log_file)["cases"],read(log_audit)["cases"],strict=True)):
        assert sum(map(len,rows.values()))==1036
        case = driver["prepare"](rows,loc)
        _,pairs,labels,available,ids = case
        tables = core["COMBINED"]["local_domains"](logs,auditable,available)
        base = code["links"](pairs,ids)+code["old"]["tables_clauses"](tables)
        extra = translation(pairs,ids,loc,joint[i])
        rank_clauses = {code["blocking"](pairs,ids,p["selected"],p["rule"]["rank"])
            for p in proofs["proofs"] if p["rule"].get("rank") is not None}
        if i<2:
            known = driver["control"](planted[i],*case)["skip_ids"]
            assignment = [j+1 if j in known else -(j+1) for j in range(len(ids))]
            with Solver(name="g4",bootstrap_with=base+extra+sorted(rank_clauses)) as s:
                assert s.solve(assumptions=assignment)
            control.append(dict(codes=len(known),extra=len(extra)))
    prior = REL/"result.json"
    for cap in read(prior)["cases"]:
        for p in cap["fresh"]:
            clause = code["blocking"](pairs,ids,p["selected"],p["certificate"])
            assert list(clause)==p["clause"]
            rank_clauses.add(clause)
    slot = len(ids)+2*len(pairs)+3
    cap = CardEnc.atmost(lits=list(range(1,len(ids)+1)),bound=7,top_id=slot,encoding=EncType.seqcounter)
    clauses = base+extra+sorted(rank_clauses)+[tuple(c) for c in cap.clauses]
    initial = len(rank_clauses)
    q = core["Quotient"](pairs,labels,available,ids)
    fresh = []
    witness = proof = None
    status = "UNKNOWN_TIME"
    start = time.monotonic()
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as s:
        for k in range(4097):
            remain = 45-(time.monotonic()-start)
            if remain<=0:
                break
            timer = threading.Timer(remain,s.interrupt)
            timer.start()
            try:
                answer = s.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if answer is None:
                break
            if not answer:
                proof = s.get_proof()
                status = "UNSAT_CANDIDATE"
                break
            if k==4096:
                status = "UNKNOWN_CERT_CAP"
                break
            selected = tuple(sorted(v-1 for v in s.get_model() if 0<v<=len(ids)))
            assert len(selected)<=7
            cert = q.find(selected)
            if cert is None:
                assert driver["certify"](pairs,labels,available,ids,selected) is None
                witness = selected
                status = "SURVIVES"
                break
            clause = code["blocking"](pairs,ids,selected,cert)
            assert clause not in rank_clauses
            rank_clauses.add(clause)
            clauses.append(clause)
            fresh.append(dict(selected=selected,certificate=cert,clause=clause))
            s.add_clause(clause)
    elapsed = time.monotonic()-start
    if proof is not None:
        write = code["proof_files"]
        write.__globals__["HERE"] = HERE
        verification = write(7,cap.nv,clauses,proof)
        if verification["verified"]:
            status = "VERIFIED_UNSAT"
    else:
        verification = None
    deps = [corpus,source,policy,prior,REL/"audit.json",REL/"run.py",old_result,log_file,log_audit,
            HERE/"joint.json",HERE/"result.json",HERE/"SAT_PLAN.md",Path(__file__).resolve()]
    data = dict(status=status,elapsed=elapsed,witness=witness,initial_rank_clauses=initial,
        extra=extra,controls=control,fresh=fresh,verify=verification,
        reconstruction=code["reconstruct"](case,witness) if witness is not None else None,
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    out.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")
    print(status,round(elapsed,3),len(fresh),len(extra),witness,flush=True)


if __name__=="__main__":
    main()
