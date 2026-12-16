import hashlib
import json
import runpy
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

from complete import complete


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHORT = HERE.parent/"landing_skip_short_returns"
TRANS = HERE.parent/"landing_skip_translation_states"
REL = HERE.parent/"landing_skip_relative_modes"
DRIFT = HERE.parent/"landing_skip_isomorph_controls/drift.json"
LOW = HERE.parent/"landing_skip_low_rank"
LOG = HERE.parent/"landing_skip_chord_logs"
split = runpy.run_path(str(SHORT/"split.py"))
code,core,driver = (split[k] for k in ("code","core","driver"))
proof_files = code["proof_files"]
proof_files.__globals__["HERE"] = HERE


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def context(rows,loc,library,ell,receipt,short,index):
    case = driver["prepare"](rows,loc)
    _,pairs,_,available,ids = case
    assert [list(w) for w in available]==short["available"]
    local = core["COMBINED"]["local_domains"](ell,receipt,available)
    base = code["links"](pairs,ids)+code["old"]["tables_clauses"](local)
    bank = {code["blocking"](pairs,ids,p["selected"],p["rule"]["rank"]) for p in library["proofs"]
            if p["rule"].get("rank") is not None}
    if index==2:
        paths = [REL/"result.json",TRANS/"sat.json",SHORT/"split.json"]
        additions = [c for p in (paths[0],paths[2]) for r in read(p)["cases"] for c in r["fresh"]]
        additions += read(paths[1])["fresh"]
        for clause in additions:
            assert tuple(clause["clause"])==code["blocking"](pairs,ids,clause["selected"],clause["certificate"])
            bank.add(tuple(clause["clause"]))
    return case,base,bank


def fit(label,filename,rows,parameters,loc,returned,drift,windows,which,cap,previous=(),guard=60,queries=4096):
    case,base,bank = parameters
    _,pairs,labels,available,ids = case
    bank = bank|set(previous)
    extra,top = split["branch_clauses"](pairs,ids,loc,returned,drift,which)
    counter = CardEnc.atmost(list(range(1,len(ids)+1)),bound=cap,top_id=top,encoding=EncType.seqcounter)
    clauses = base+extra+sorted(bank)+[tuple(c) for c in counter.clauses]
    initial = len(clauses)
    q = core["Quotient"](pairs,labels,available,ids)
    start = time.monotonic()
    deadline = start+guard
    fresh,completions = [],[]
    state = "UNKNOWN_TIME"
    proof = None
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as engine:
        for attempt in range(queries+1):
            remain = deadline-time.monotonic()
            if remain<=0:
                break
            timer = threading.Timer(remain,engine.interrupt)
            timer.start()
            try:
                answer = engine.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if answer is None:
                break
            if not answer:
                state = "UNKNOWN_AFTER_DIAGNOSTIC_CUT" if completions else "UNSAT_CANDIDATE"
                if not completions:
                    proof = engine.get_proof()
                break
            if attempt==queries:
                state = "UNKNOWN_QUERY_CAP"
                break
            s = tuple(sorted(j-1 for j in engine.get_model() if 0<j<=len(ids)))
            assert len(s)<=cap
            clue = q.find(s)
            if clue is None:
                assert driver["certify"](pairs,labels,available,ids,s) is None
                value = complete(rows,case,loc,windows,which,s,min(deadline,time.monotonic()+5))
                completions.append(dict(selected=s,value=value))
                if value["status"]=="REPLAY":
                    state = "FULL_REPLAY"
                    break
                selection = set(s)
                clause = tuple(-j-1 if j in selection else j+1 for j in range(len(ids)))
            else:
                clause = code["blocking"](pairs,ids,s,clue)
                assert clause not in bank
                bank.add(clause)
                fresh.append(dict(selected=s,certificate=clue,clause=clause))
            engine.add_clause(clause)
            clauses.append(clause)
    elapsed = time.monotonic()-start
    verified = proof_files(filename,counter.nv,clauses,proof) if proof is not None else None
    if verified and verified["verified"]:
        state = "VERIFIED_UNSAT"
    print(label,cap,state,len(fresh),len(completions),round(elapsed,3),flush=True)
    return dict(label=label,filename=filename,cap=cap,translated=which,status=state,
        wall=elapsed,initial_clauses=initial,additional=extra,top=top,
        fresh=fresh,completions=completions,verify=verified)


def main():
    out = HERE/"result.json"
    assert not out.exists()
    corpus,source,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    rows = [s["rows"] for s in read(source)]+[read(corpus)["full"]]
    names = [LOW/"result.json",LOG/"result.json",LOG/"audit.json",SHORT/"result.json"]
    loc = read(policy)["retained"]
    returned = read(names[-1])["cases"]
    drifts = read(DRIFT)["cases"]
    windows = [x["windows"] for x in read(TRANS/"result.json")["cases"]]
    inputs = [context(r,loc,p,f,u,w,i) for i,(r,p,f,u,w) in enumerate(
        zip(rows,*(read(file)["cases"] for file in names),strict=True))]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    results = []
    for i in range(2):
        runs = []
        start = time.monotonic()
        previous = []
        for cap in range(8):
            remaining = 60-(time.monotonic()-start)
            limit = 4096-len(previous)
            if remaining<=0 or limit<=0:
                break
            label = f"control{i}"
            record = fit(label,f"control{i}_{cap}",rows[i],inputs[i],loc,returned[i],drifts[i],windows[i],
                         -1,cap,previous=previous,guard=remaining,queries=limit)
            runs.append(record)
            previous.extend(tuple(x["clause"]) for x in record["fresh"])
            if record["status"]!="VERIFIED_UNSAT":
                break
        results.append(runs)
    fits = []
    if all(r and r[-1]["status"]=="FULL_REPLAY" for r in results):
        past = []
        for cap in (8,9):
            with ThreadPoolExecutor(max_workers=4) as pool:
                futures = [pool.submit(fit,"eyes",f"eyes_{cap}_{branch+1}",rows[2],inputs[2],loc,returned[2],
                    drifts[2],windows[2],branch,cap,previous=past) for branch in (-1,0,1,2)]
                branch_results = [f.result() for f in futures]
            fits.append(branch_results)
            if not all(x["status"]=="VERIFIED_UNSAT" for x in branch_results):
                break
            past.extend(tuple(p["clause"]) for ans in branch_results for p in ans["fresh"])
    files = [corpus,source,policy,*names,DRIFT,TRANS/"result.json",TRANS/"sat.json",REL/"result.json",
             SHORT/"split.json",SHORT/"split.py",HERE/"PLAN.md",Path(__file__).resolve(),HERE/"complete.py",
             HERE.parent/"landing_skip_full_codec/decompose.py"]
    out.write_text(json.dumps(dict(controls=results,target=fits,
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}),separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
