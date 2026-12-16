import hashlib
import json
import runpy
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

from geometry import Geometry


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent/"landing_skip_hidden_modes"
sys.path.insert(0,str(PREV))
prior = runpy.run_path(str(PREV/"run.py"))
proof_files = prior["proof_files"]
proof_files.__globals__["HERE"] = HERE
driver,code,split = (prior[k] for k in ("driver","code","split"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def solve(label,which,cap,rows,loc,windows,parameters,returned,drift,known,branch_bank=()):
    case,base,library = parameters
    _,pairs,_,available,ids = case
    bank = library|set(known)|set(branch_bank)
    extras,top = split["branch_clauses"](pairs,ids,loc,returned,drift,which)
    counter = CardEnc.atmost(list(range(1,len(ids)+1)),bound=cap,top_id=top,encoding=EncType.seqcounter)
    start_clauses = base+extras+sorted(bank)+[tuple(c) for c in counter.clauses]
    clauses = start_clauses[:]
    geom = Geometry(rows,case,windows,which)
    new,completions = [],[]
    state = "UNKNOWN_TIME"
    proof = None
    start = time.monotonic()
    end = start+65
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as sat:
        for attempt in range(4097):
            remain = end-time.monotonic()
            if remain<=0:
                break
            timer = threading.Timer(remain,sat.interrupt)
            timer.start()
            try:
                res = sat.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if res is None:
                break
            if not res:
                state = "UNKNOWN_AFTER_DIAGNOSTIC_CUT" if completions else "UNSAT_CANDIDATE"
                if not completions:
                    proof = sat.get_proof()
                break
            if attempt==4096:
                state = "UNKNOWN_QUERY_CAP"
                break
            selected = tuple(sorted(v-1 for v in sat.get_model() if 0<v<=len(ids)))
            assert len(selected)<=cap
            certificate = geom.certificate(selected)
            if certificate is not None:
                clause = geom.clause(selected,certificate,code["blocking"])
                assert clause not in bank
                bank.add(clause)
                new.append(dict(selected=selected,certificate=certificate,clause=clause))
            else:
                answer = prior["complete"](rows,case,loc,windows,which,selected,min(end,time.monotonic()+5))
                completions.append(dict(selected=selected,value=answer))
                if answer["status"]=="REPLAY":
                    state = "FULL_REPLAY"
                    break
                on = set(selected)
                clause = tuple(-i-1 if i in on else i+1 for i in range(len(ids)))
            clauses.append(clause)
            sat.add_clause(clause)
    elapsed = time.monotonic()-start
    filename = f"{label}_{cap}_{which+1}"
    check = proof_files(filename,counter.nv,clauses,proof) if proof is not None else None
    if check and check["verified"]:
        state = "VERIFIED_UNSAT"
    print(label,cap,which,state,len(new),len(completions),round(elapsed,3),flush=True)
    return dict(label=label,cap=cap,which=which,status=state,filename=filename,
        wall=elapsed,fixed_rows=len(geom.fixed),checked_state_forms=len(geom.other),
        rank0=geom.space.rank,new=new,completions=completions,verify=check,
        initial_clauses=len(start_clauses),extra=extras)


def main():
    path = HERE/"result.json"
    assert not path.exists()
    corpus,source,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    rows = [s["rows"] for s in read(source)]+[read(corpus)["full"]]
    loc = read(policy)["retained"]
    library,log,record,short = [prior[x]/name for x,name in [
        ("LOW","result.json"),("LOG","result.json"),("LOG","audit.json"),("SHORT","result.json")]]
    short_cases = read(short)["cases"]
    drift = read(prior["DRIFT"])["cases"]
    window_file = prior["TRANS"]/"result.json"
    windows = [c["windows"] for c in read(window_file)["cases"]]
    held = PREV/"result.json"
    receipt = PREV/"audit.json"
    assert read(receipt)["result_sha256"]==sha(held)
    prev = read(held)
    shared = [tuple(c["clause"]) for group in prev["target"] for case in group for c in case["fresh"]]
    ctx = [prior["context"](data,loc,a,b,c,d,i) for i,(data,a,b,c,d) in enumerate(zip(
        rows,*(read(x)["cases"] for x in (library,log,record,short)),strict=True))]
    controls = []
    for i,cap in enumerate((2,3)):
        controls.append(solve(f"control{i}",-1,cap,rows[i],loc,windows[i],ctx[i],short_cases[i],drift[i],[]))
    target = []
    if all(r["status"]=="FULL_REPLAY" for r in controls):
        past = {j:[] for j in (-1,0,1,2)}
        for cap in (10,11):
            with ThreadPoolExecutor(max_workers=4) as pool:
                work = [pool.submit(solve,"eyes",j,cap,rows[2],loc,windows[2],ctx[2],
                                    short_cases[2],drift[2],shared,past[j]) for j in (-1,0,1,2)]
                found = [f.result() for f in work]
            target.append(found)
            if not all(x["status"]=="VERIFIED_UNSAT" for x in found):
                break
            for x in found:
                past[x["which"]].extend(tuple(c["clause"]) for c in x["new"])
    deps = [corpus,source,policy,library,log,record,short,prior["DRIFT"],window_file,held,receipt,
            PREV/"run.py",PREV/"complete.py",Path(__file__).resolve(),HERE/"PLAN.md",HERE/"geometry.py"]
    path.write_text(json.dumps(dict(controls=controls,target=target,hashes={
        p.relative_to(ROOT).as_posix():sha(p) for p in deps}),separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
