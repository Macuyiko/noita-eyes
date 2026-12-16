import hashlib
import json
import runpy
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REL = HERE.parent/"landing_skip_relative_modes"
TRANS = HERE.parent/"landing_skip_translation_states"
DRIFT = HERE.parent/"landing_skip_isomorph_controls/drift.json"
code = runpy.run_path(str(REL/"run.py"))
driver = code["driver"]
core = code["core"]
proof_files = code["proof_files"]
proof_files.__globals__["HERE"] = HERE


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def branch_clauses(pairs,ids,locations,returns,drift,which):
    n,m = len(ids),len(pairs)
    head = n+2*m
    clauses = []
    for j,((left,right),loc) in enumerate(zip(pairs,locations,strict=True)):
        pos,neg = code["mode_vars"](n,j)
        if loc["policy"]==which:
            clauses.extend(((-pos,),(-neg,)))
        elif left in ids and right in ids:
            clauses.append(tuple(sorted(set((-(ids[left]+1),-(ids[right]+1))))))
    for restriction in drift["obligations"]:
        if restriction["window"]==which:
            continue
        for path in restriction["chains"]:
            clauses.append(tuple(x for j in path for x in code["mode_vars"](n,j)))
    for table in returns["entries"]:
        translated = int(table["window"]==which)
        selectors = []
        for entry in table["cases"][translated]["accepted"]:
            head += 1
            selectors.append(head)
            mask = set(entry["on"])
            clauses.extend(((-head,i+1 if i in mask else -(i+1)) for i in table["flags"]))
        clauses.append(tuple(selectors))
    return clauses,head


def fit(which,case,loc,common,bank,returns,drift):
    _,pairs,labels,available,ids = case
    extra,maximum = branch_clauses(pairs,ids,loc,returns,drift,which)
    cap = CardEnc.atmost(lits=list(range(1,len(ids)+1)),bound=7,top_id=maximum,encoding=EncType.seqcounter)
    clauses = common+extra+sorted(bank)+[tuple(c) for c in cap.clauses]
    local_bank = set(bank)
    q = core["Quotient"](pairs,labels,available,ids)
    fresh = []
    status = "UNKNOWN_TIME"
    witness = proof = None
    start = time.monotonic()
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as s:
        for k in range(2049):
            remain = 35-(time.monotonic()-start)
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
                status = "UNSAT_CANDIDATE"
                proof = s.get_proof()
                break
            if k==2048:
                status = "UNKNOWN_CERT_CAP"
                break
            selected = tuple(sorted(x-1 for x in s.get_model() if 0<x<=len(ids)))
            assert len(selected)<=7
            cert = q.find(selected)
            if cert is None:
                assert driver["certify"](pairs,labels,available,ids,selected) is None
                status = "SURVIVES"
                witness = selected
                break
            clue = code["blocking"](pairs,ids,selected,cert)
            assert clue not in local_bank
            local_bank.add(clue)
            fresh.append(dict(selected=selected,certificate=cert,clause=clue))
            s.add_clause(clue)
            clauses.append(clue)
    elapsed = time.monotonic()-start
    verification = proof_files(which+1,cap.nv,clauses,proof) if proof is not None else None
    if verification and verification["verified"]:
        status = "VERIFIED_UNSAT"
    print(which,status,len(fresh),round(elapsed,3),flush=True)
    return dict(translated=which,status=status,extra=extra,max_var=maximum,
                fresh=fresh,wall=elapsed,witness=witness,verify=verification,
                reconstruction=code["reconstruct"](case,witness) if witness is not None else None)


def main():
    path = HERE/"split.json"
    assert not path.exists()
    corpus,src,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    controls = read(src)
    rows = [p["rows"] for p in controls]+[read(corpus)["full"]]
    loc = read(policy)["retained"]
    old = HERE.parent/"landing_skip_low_rank/result.json"
    chord = HERE.parent/"landing_skip_chord_logs"
    log,audit = chord/"result.json",chord/"audit.json"
    local = HERE/"result.json"
    drifts = read(DRIFT)["cases"]
    check = []
    for i,(r,previous,forms,a,short) in enumerate(zip(rows,read(old)["cases"],read(log)["cases"],
            read(audit)["cases"],read(local)["cases"],strict=True)):
        assert sum(map(len,r.values()))==1036
        case = driver["prepare"](r,loc)
        _,pairs,_,available,ids = case
        assert short["available"]==[list(v) for v in available]
        tables = core["COMBINED"]["local_domains"](forms,a,available)
        base = code["links"](pairs,ids)+code["old"]["tables_clauses"](tables)
        bank = {code["blocking"](pairs,ids,p["selected"],p["rule"]["rank"])
                for p in previous["proofs"] if p["rule"].get("rank") is not None}
        if i<2:
            true = set(driver["control"](controls[i],*case)["skip_ids"])
            added,_ = branch_clauses(pairs,ids,loc,short,drifts[i],-1)
            with Solver(name="g4",bootstrap_with=base+added+sorted(bank)) as s:
                assert s.solve(assumptions=[j+1 if j in true else -(j+1) for j in range(len(ids))])
            check.append(dict(skips=len(true),added=len(added)))
    keeps = [REL/"result.json",TRANS/"sat.json"]
    past = [p for r in read(keeps[0])["cases"] for p in r["fresh"]]+read(keeps[1])["fresh"]
    for p in past:
        c = code["blocking"](pairs,ids,p["selected"],p["certificate"])
        assert list(c)==p["clause"]
        bank.add(c)
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(fit,k,case,loc,base,bank,short,drifts[-1]) for k in (-1,0,1,2)]
        outcomes = [job.result() for job in jobs]
    deps = [corpus,src,policy,old,log,audit,DRIFT,local,HERE/"audit.json",HERE/"SPLIT_PLAN.md",
            Path(__file__).resolve(),REL/"run.py",REL/"audit.json",TRANS/"sat_audit.json"]+keeps
    output = dict(cases=outcomes,planted=check,rank_clauses=len(bank),base_clauses=len(base),
                  hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    path.write_text(json.dumps(output,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
