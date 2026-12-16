import hashlib
import itertools
import json
import runpy
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.parent/"landing_skip_low_rank"
old = runpy.run_path(str(PREVIOUS/"clauses.py"))
core = old["core"]
driver = old["OLD"]
TRIM = old["TRIM"]
CHORD = old["CHORD"]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mode_vars(first,j):
    return first+2*j+1,first+2*j+2


def links(pairs,ids):
    clauses = []
    for j,(left,right) in enumerate(pairs):
        flags = sorted({ids[w] for w in (left,right) if w in ids})
        pos,neg = mode_vars(len(ids),j)
        for bits in itertools.product((0,1),repeat=len(flags)):
            val = dict(zip(flags,bits,strict=True))
            premises = tuple(-(i+1) if val[i] else i+1 for i in flags)
            delta = val.get(ids.get(left),0)-val.get(ids.get(right),0)
            clauses.extend((premises+(pos if delta==1 else -pos,),
                            premises+(neg if delta==-1 else -neg,)))
    return clauses


def blocking(pairs,ids,selected,certificate):
    on = set(selected)
    result = set()
    for row,_ in certificate["weights"]:
        if row >= len(pairs):
            result.add(-(selected[row-len(pairs)]+1))
            continue
        pos,neg = mode_vars(len(ids),row)
        left,right = pairs[row]
        delta = int(ids.get(left) in on)-int(ids.get(right) in on)
        if delta==0:
            result.update((pos,neg))
        else:
            result.add(-pos if delta==1 else -neg)
    return tuple(sorted(result,key=abs))


def reconstruct(case,selected):
    words,pairs,labels,available,ids = case
    active = set(labels)
    matrix = driver["coefficients"](pairs,labels,available,ids,selected)
    assert driver["certify"](pairs,labels,available,ids,selected) is None
    a = np.column_stack((matrix,np.zeros(len(matrix),dtype=np.int64)))
    extras = np.zeros((2,len(labels)+1),dtype=np.int64)
    extras[0,labels.index(17)] = 1
    extras[1,labels.index(36)] = 1
    extras[1,-1] = 1
    form,_,pivot = core["reduce"](np.vstack((a,extras)))
    if len(labels) in pivot:
        return dict(normalization="INCONSISTENT",active=len(labels))
    free = sorted(set(range(len(labels)))-set(pivot))
    if len(free)>2:
        return dict(normalization="TOO_MANY_FREE",active=len(labels),free=len(free))
    meaningful = sorted({w for w in words.values() if set(w)<=active})
    physical = []
    placed = 0
    tied_words = {w for pair in pairs for w in pair}
    for varied in itertools.product(range(P),repeat=len(free)):
        coords = np.zeros(len(labels),dtype=np.int64)
        coords[free] = varied
        coords[pivot] = (form[:len(pivot),-1]-form[:len(pivot),free]@coords[free])%P
        if len(set(coords))!=len(coords):
            continue
        placed += 1
        assert not np.any(matrix@coords%P)
        rank = dict(zip(labels,map(int,coords),strict=True))
        options = []
        for w in meaningful:
            a,b,c = map(rank.__getitem__,w)
            direct = (c-a)%P
            skip = (b-a)%P
            midpoint = (c-b)%P==skip
            if w in tied_words:
                if ids.get(w) in selected:
                    assert midpoint
                    options.append(frozenset((skip,)))
                else:
                    options.append(frozenset((direct,)))
            else:
                options.append(frozenset((direct,skip)) if midpoint else frozenset((direct,)))
        clauses = [[-u-1,-(2*u%P)-1] for u in range(1,P)]
        clauses.extend([v+1 for v in sorted(o)] for o in set(options))
        with Solver(name="g4",bootstrap_with=clauses) as solver:
            if not solver.solve():
                continue
            book = {j-1 for j in solver.get_model() if j>0}
        assert all(len(book&o)==1 for o in options)
        decoded = {w:next(iter(book&o)) for w,o in zip(meaningful,options,strict=True)}
        assert all(decoded[l]==decoded[r] for l,r in pairs)
        for w,u in decoded.items():
            a,b,c = map(rank.__getitem__,w)
            v = (a+u)%P
            assert c==((v+u)%P if v==b else v)
            rev = (c-u)%P
            assert a==((rev-u)%P if rev==b else rev)
        physical.append(dict(rank=rank,book=sorted(book),tested_cells=sum(w in decoded for w in words.values())))
    return dict(normalization="ENUMERATED",active=len(labels),free=len(free),distinct_placements=placed,witnesses=physical)


def proof_files(cap,nv,clauses,proof):
    path = HERE/f"cap{cap}.cnf"
    with path.open("w",encoding="ascii") as f:
        f.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str,(*c,0)))+"\n")
    drat = path.with_suffix(".drat")
    if not proof or proof[-1].strip()!="0":
        proof.append("0")
    drat.write_text("\n".join(proof)+"\n",encoding="ascii")
    log = HERE/f"cap{cap}.verify.log"
    with log.open("wb") as h:
        try:
            subprocess.run([str(TRIM),str(path),str(drat)],stdout=h,stderr=subprocess.STDOUT,timeout=45)
        except subprocess.TimeoutExpired:
            pass
    return dict(verified=b"s VERIFIED" in log.read_bytes(),
                hashes={p.name:sha(p) for p in (path,drat,log)})


def search(case,base,book,cap):
    _,pairs,labels,available,ids = case
    limit = CardEnc.atmost(lits=list(range(1,len(ids)+1)),bound=cap,top_id=len(ids)+2*len(pairs),
                           encoding=EncType.seqcounter)
    clauses = base + sorted(book) + [tuple(c) for c in limit.clauses]
    q = core["Quotient"](pairs,labels,available,ids)
    fresh = []
    status = "UNKNOWN_TIME"
    start = time.monotonic()
    witness = proof = None
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as solver:
        for k in range(8193):
            remain = 40-(time.monotonic()-start)
            if remain<=0:
                break
            timer = threading.Timer(remain,solver.interrupt)
            timer.start()
            try:
                answer = solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if answer is None:
                break
            if not answer:
                status = "UNSAT_CANDIDATE"
                proof = solver.get_proof()
                break
            selected = tuple(sorted(v-1 for v in solver.get_model() if 0<v<=len(ids)))
            assert len(selected)<=cap
            if k==8192:
                status = "UNKNOWN_QUERY_LIMIT"
                break
            certificate = q.find(selected)
            if certificate is None:
                status = "SURVIVES"
                witness = selected
                break
            clause = blocking(pairs,ids,selected,certificate)
            assert clause not in book
            solver.add_clause(clause)
            clauses.append(clause)
            fresh.append(dict(selected=selected,certificate=certificate,clause=clause))
            book.add(clause)
    wall = time.monotonic()-start
    verification = proof_files(cap,limit.nv,clauses,proof) if proof is not None else None
    if verification and verification["verified"]:
        status = "VERIFIED_UNSAT"
    return dict(cap=cap,status=status,fresh=fresh,wall=wall,witness=witness,verify=verification,
                reconstruction=reconstruct(case,witness) if witness is not None else None)


def main():
    out = HERE/"result.json"
    assert not out.exists()
    corpus,sources,policy = (driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    src = read(sources)
    datasets = [s["rows"] for s in src]+[read(corpus)["full"]]
    locations = read(policy)["retained"]
    rank_file,rank_audit = PREVIOUS/"result.json",PREVIOUS/"audit.json"
    log_file,log_check = CHORD/"result.json",CHORD/"audit.json"
    before = HERE.parent/"landing_skip_sparse_modes/result.json"
    assert read(rank_audit)["result_sha256"]==sha(rank_file)
    inputs = [corpus,sources,policy,rank_file,rank_audit,log_file,log_check,before,HERE/"PLAN.md",Path(__file__).resolve(),
              PREVIOUS/"run.py",PREVIOUS/"clauses.py",TRIM]
    control = []
    for i,(rows,library,log,verified) in enumerate(zip(datasets,read(rank_file)["cases"],
            read(log_file)["cases"],read(log_check)["cases"],strict=True)):
        assert sum(map(len,rows.values()))==1036
        case = driver["prepare"](rows,locations)
        _,pairs,_,available,ids = case
        tables = core["COMBINED"]["local_domains"](log,verified,available)
        base = links(pairs,ids)+old["tables_clauses"](tables)
        rank_clauses = {blocking(pairs,ids,p["selected"],p["rule"]["rank"])
            for p in library["proofs"] if p["rule"].get("rank") is not None}
        if i<2:
            selected = set(read(before)["cases"][i]["control"]["skip_ids"])
            assignments = [j+1 if j in selected else -(j+1) for j in range(len(ids))]
            with Solver(name="g4",bootstrap_with=base+sorted(rank_clauses)) as model:
                assert model.solve(assumptions=assignments)
            control.append(dict(known_skips=len(selected),clauses=len(rank_clauses)))
    outcomes = []
    initial = len(rank_clauses)
    for cap in range(6,11):
        ans = search(case,base,rank_clauses,cap)
        outcomes.append(ans)
        print(cap,ans["status"],len(ans["fresh"]),round(ans["wall"],3),ans["witness"],flush=True)
        if ans["status"]!="VERIFIED_UNSAT":
            break
    result = dict(controls=control,starting_rank_clauses=initial,base_clauses=len(base),cases=outcomes,
                  hashes={p.relative_to(ROOT).as_posix():sha(p) for p in inputs})
    out.write_text(json.dumps(result,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
