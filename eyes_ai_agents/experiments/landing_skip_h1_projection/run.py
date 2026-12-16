import hashlib
import json
import runpy
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent/"landing_skip_book_conflicts"
COND = HERE.parent/"landing_skip_conditioned_rank"
sys.path.insert(0,str(PREV))
pinned = runpy.run_path(str(PREV/"run.py"))
old,driver,prior,code,split = (pinned[k] for k in ("old","driver","prior","code","split"))
archive = pinned["archive"]
archive.__globals__["HERE"] = HERE
Geometry = old["Geometry"]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as h:
        return hashlib.file_digest(h,"sha256").hexdigest()


def solve(polarity,branches,selected_var,geom,pairs,_,available,ids,retained,counter):
    clauses = branches+[tuple(c) for c in counter.clauses]+[(polarity*selected_var,)]
    initial = len(clauses)
    known = set(clauses)
    proofs = []
    start = time.monotonic()
    end = start+100
    verdict = "UNKNOWN_TIME"
    proof = survivor = None
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as s:
        for attempt in range(4097):
            seconds = end-time.monotonic()
            if seconds<=0:
                break
            timer = threading.Timer(seconds,s.interrupt)
            timer.start()
            try:
                answer = s.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if answer is None:
                break
            if not answer:
                verdict = "UNSAT_CANDIDATE"
                proof = s.get_proof()
                break
            if attempt==4096:
                verdict = "UNKNOWN_QUERY_CAP"
                break
            selected = tuple(sorted(i-1 for i in s.get_model() if i in retained))
            assert len(selected)<=11 and (selected_var-1 in selected)==(polarity>0)
            certificate = geom.certificate(selected)
            if certificate is None:
                verdict = "SURVIVES"
                survivor = selected
                break
            clue = geom.clause(selected,certificate,code["blocking"])
            assert all(abs(i) in retained or abs(i)>len(ids) for i in clue)
            assert clue not in known
            known.add(clue)
            s.add_clause(clue)
            clauses.append(clue)
            proofs.append(dict(selected=selected,certificate=certificate,clause=clue))
    elapsed = time.monotonic()-start
    print("search",polarity,verdict,len(proofs),round(elapsed,3),flush=True)
    name = "positive" if polarity>0 else "negative"
    receipt = archive(name,counter.nv,clauses,proof) if proof is not None else None
    if receipt and receipt["verified"]:
        verdict = "VERIFIED_UNSAT"
        print("verified",polarity,round(receipt["check"]["wall"],3),flush=True)
    return dict(polarity=polarity,status=verdict,initial=initial,proofs=proofs,survivor=survivor,
                name=name,verify=receipt,wall=elapsed)


def main():
    path = HERE/"result.json"
    assert not path.exists()
    corpus,source,coords = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    plants = read(source)
    rows = [s["rows"] for s in plants]+[read(corpus)["full"]]
    ties = read(coords)["retained"]
    geomfile = prior["TRANS"]/"result.json"
    windows = [w["windows"] for w in read(geomfile)["cases"]]
    decomp = read(PREV/"result.json")
    receipt = read(PREV/"audit.json")
    assert receipt["status"]=="PASS" and receipt["result_sha256"]==sha(PREV/"result.json")
    for i,data in enumerate(rows[:2]):
        p = decomp["controls"][i]["completions"][-1]
        assert p["value"]["status"]=="REPLAY"
        case = driver["prepare"](data,ties)
        g = Geometry(data,case,windows[i],-1)
        assert g.certificate(tuple(p["selected"])) is None
    data = rows[-1]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    deps = [prior[p]/f for p,f in [("LOW","result.json"),("LOG","result.json"),("LOG","audit.json"),("SHORT","result.json")]]
    library,log,log_audit,short = (read(f)["cases"][-1] for f in deps)
    case,base,bank = prior["context"](data,ties,library,log,log_audit,short,2)
    words,pairs,labels,available,ids = case
    h1 = {ids[w]+1 for p,e in zip(pairs,ties,strict=True) if e["policy"]==0 for w in p if w in ids}
    others = {ids[w]+1 for p,e in zip(pairs,ties,strict=True) if e["policy"]!=0 for w in p if w in ids}
    assert len(h1)==51 and len(others)==90 and not h1&others
    sheets = read(prior["DRIFT"])["cases"][-1]
    extra,top = split["branch_clauses"](pairs,ids,ties,short,sheets,0)
    caps = prior["HERE"]/"result.json"
    earlier = [tuple(p["clause"]) for group in read(caps)["target"] for r in group for p in r["fresh"]]
    local = next(r for r in read(COND/"result.json")["target"][0] if r["which"]==0)["new"]
    local = local+read(COND/"h1.json")["outcome"]["new"]
    last = next(r for r in decomp["target"][0] if r["which"]==0)
    assert last["status"]=="UNKNOWN_TIME"
    known = bank|set(earlier)|{tuple(c["clause"]) for c in local+last["new"]}
    known |= set(map(tuple,read(COND/"chords_audit.json")["H1_new"]))
    old_clauses = base+extra+sorted(known)
    projected = [c for c in old_clauses if not any(abs(v) in h1 for v in c)]
    picks = Counter(i+1 for p in last["new"] for i in p["selected"])
    k = min(others,key=lambda v:(abs(2*picks[v]-len(last["new"])),v))
    print("PROJECTED",len(old_clauses),len(projected),"split",k,picks[k],len(last["new"]),flush=True)
    q = Geometry(data,case,windows[-1],0)
    remainder = CardEnc.atmost(sorted(others),bound=11,top_id=top,encoding=EncType.seqcounter)
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks = [pool.submit(solve,p,projected,k,q,pairs,labels,available,ids,others,remainder) for p in (-1,1)]
        branches = [f.result() for f in tasks]
    inputs = [corpus,source,coords,geomfile,*deps,prior["DRIFT"],caps,COND/"result.json",COND/"h1.json",
              COND/"chords_audit.json",PREV/"result.json",PREV/"audit.json",PREV/"run.py",HERE/"PLAN.md",
              Path(__file__).resolve()]
    answer = dict(omitted=sorted(h1),retained=sorted(others),chosen=k,transcript_count=picks[k],
                  total_transcript=len(last["new"]),old=len(old_clauses),base=len(projected),branches=branches,
                  hashes={p.relative_to(ROOT).as_posix():sha(p) for p in inputs})
    path.write_text(json.dumps(answer,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
