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

from book_geometry import BookGeometry


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COND = HERE.parent/"landing_skip_conditioned_rank"
BIN = HERE.parent/"landing_skip_binary_proof"
sys.path.insert(0,str(COND))
old = runpy.run_path(str(COND/"run.py"))
bin_check = runpy.run_path(str(BIN/"windows.py"))
prior,driver,split,code = (old[k] for k in ("prior","driver","split","code"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as h:
        return hashlib.file_digest(h,"sha256").hexdigest()


def archive(name,nv,clauses,proof):
    formula,ascii,binary,log = [HERE/f"{name}.{ext}" for ext in ("cnf","drat","bin","log")]
    with formula.open("w",encoding="ascii") as f:
        f.write(f"p cnf {nv} {len(clauses)}\n")
        for row in clauses:
            f.write(" ".join(map(str,(*row,0)))+"\n")
    if not proof or proof[-1].strip()!="0":
        proof.append("0")
    ascii.write_text("\n".join(proof)+"\n",encoding="ascii")
    codec = bin_check["core"]["codec"]
    first = codec(BIN/"codec.exe","encode",ascii,binary)
    second = codec(BIN/"codec.exe","check",ascii,binary)
    assert first["counts"]==second["counts"]
    answer = bin_check["check"](BIN/"drat-trim-binary.exe",formula,binary,log,240)
    return dict(verified=answer["status"]=="VERIFIED_UNSAT",check=answer,
        binary=first,comparison=second,hashes={p.name:sha(p) for p in (formula,ascii,binary,log)})


def solve(label,which,cap,rows,loc,windows,parameters,local,drift,global_,conditional):
    case,base,library = parameters
    _,pairs,_,_,ids = case
    ctx = library|set(global_)|set(conditional)
    extra,top = split["branch_clauses"](pairs,ids,loc,local,drift,which)
    bound = CardEnc.atmost(list(range(1,len(ids)+1)),bound=cap,top_id=top,encoding=EncType.seqcounter)
    clauses = base+extra+sorted(ctx)+[tuple(x) for x in bound.clauses]
    init = len(clauses)
    geom = BookGeometry(rows,case,windows,which)
    proofs,completion = [],[]
    start = time.monotonic()
    stop = start+75
    verdict = "UNKNOWN_TIME"
    proof = None
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as engine:
        for i in range(4097):
            remaining = stop-time.monotonic()
            if remaining<=0:
                break
            timer = threading.Timer(remaining,engine.interrupt)
            timer.start()
            try:
                observed = engine.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if observed is None:
                break
            if not observed:
                verdict = "UNSAT_CANDIDATE" if not completion else "UNKNOWN_AFTER_DIAGNOSTIC_CUT"
                if not completion:
                    proof = engine.get_proof()
                break
            if i==4096:
                verdict = "UNKNOWN_QUERY_CAP"
                break
            selected = tuple(sorted(x-1 for x in engine.get_model() if 0<x<=len(ids)))
            assert len(selected)<=cap
            cert = geom.certificate(selected)
            if cert is not None:
                added = geom.clause(selected,cert,code["blocking"])
                assert added not in ctx
                ctx.add(added)
                proofs.append(dict(selected=selected,certificate=cert,clause=added))
            else:
                actual = prior["complete"](rows,case,loc,windows,which,selected,min(stop,time.monotonic()+5))
                completion.append(dict(selected=selected,value=actual))
                if actual["status"]=="REPLAY":
                    verdict = "FULL_REPLAY"
                    break
                on = set(selected)
                added = tuple(-j-1 if j in on else j+1 for j in range(len(ids)))
            engine.add_clause(added)
            clauses.append(added)
    elapsed = time.monotonic()-start
    name = f"{label}_{cap}_{which+1}"
    print(label,cap,which,verdict,len(proofs),len(completion),round(elapsed,3),flush=True)
    verified = archive(name,bound.nv,clauses,proof) if proof is not None else None
    if verified and verified["verified"]:
        verdict = "VERIFIED_UNSAT"
        print("verified",name,round(verified["check"]["wall"],3),flush=True)
    return dict(label=label,which=which,cap=cap,wall=elapsed,status=verdict,new=proofs,
        completions=completion,fixed_rows=len(geom.fixed),checked_state_forms=len(geom.other),
        name=name,verify=verified,extra=extra,initial_clauses=init)


def main():
    path = HERE/"result.json"
    assert not path.exists()
    corpus,source,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    rows = [s["rows"] for s in read(source)]+[read(corpus)["full"]]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    ties = read(policy)["retained"]
    files = [prior[x]/f for x,f in [("LOW","result.json"),("LOG","result.json"),("LOG","audit.json"),("SHORT","result.json")]]
    library,logs,receipt,returned = (read(f)["cases"] for f in files)
    where = prior["TRANS"]/"result.json"
    windows = [w["windows"] for w in read(where)["cases"]]
    drifts = read(prior["DRIFT"])["cases"]
    context = [prior["context"](data,ties,a,b,c,d,i) for i,(data,a,b,c,d) in enumerate(
        zip(rows,library,logs,receipt,returned,strict=True))]
    old_caps = prior["HERE"]/"result.json"
    general = [tuple(c["clause"]) for group in read(old_caps)["target"] for branch in group for c in branch["fresh"]]
    previous = read(COND/"result.json")
    banks = {r["which"]:[tuple(c["clause"]) for c in r["new"]] for r in previous["target"][0]}
    h1 = read(COND/"h1.json")["outcome"]
    banks[0].extend(tuple(c["clause"]) for c in h1["new"])
    h1_units = read(COND/"chords_audit.json")["H1_new"]
    h2_receipt = HERE.parent/"landing_skip_anchor_displacements/audit.json"
    h2_units = [[v] for v in read(h2_receipt)["target"][1]["new_units"]]
    banks[0].extend(map(tuple,h1_units))
    banks[1].extend(map(tuple,h2_units))
    controls = [solve(f"control{i}",-1,cap,rows[i],ties,windows[i],context[i],
                      returned[i],drifts[i],[],[]) for i,cap in enumerate((2,3))]
    target = []
    if all(c["status"]=="FULL_REPLAY" for c in controls):
        for cap in (11,12):
            with ThreadPoolExecutor(max_workers=3) as pool:
                jobs = [pool.submit(solve,"eyes",i,cap,rows[2],ties,windows[2],context[2],
                                    returned[2],drifts[2],general,banks[i]) for i in (-1,0,1)]
                group = [j.result() for j in jobs]
            target.append(group)
            if not all(x["status"]=="VERIFIED_UNSAT" for x in group):
                break
            for x in group:
                banks[x["which"]].extend(tuple(p["clause"]) for p in x["new"])
    deps = [corpus,source,policy,*files,where,prior["DRIFT"],old_caps,COND/"result.json",COND/"audit.json",
            COND/"h1.json",COND/"h1_audit.json",COND/"chords_audit.json",h2_receipt,BIN/"audit.json",
            BIN/"codec.exe",BIN/"drat-trim-binary.exe",HERE/"PLAN.md",HERE/"book_geometry.py",Path(__file__).resolve()]
    out = dict(controls=controls,target=target,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    path.write_text(json.dumps(out,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
