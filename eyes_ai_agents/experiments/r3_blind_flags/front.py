"""Precompile the exact first post-trigger frames before lazy refinement."""

import json
import subprocess
import sys
from pathlib import Path
from time import monotonic

from lazy import CORPUS,HERE,ROOT,SOURCE,Lazy,digest,pycryptosat,tape


def worker(index):
    f = json.loads(SOURCE.read_bytes())["controls"][index]
    base,k,s = (f[x] for x in ("root","k","s"))
    train,reserve = f["rows"][:7],f["rows"][7:]
    d = f["g"].index(0)
    assert sum(len(r)-1 for r in train)==795 and sum(len(r)-1 for r in reserve)==232
    started = monotonic()
    master = Lazy(train,base,k,s,d)
    for p,first in enumerate(master.first):
        if first is not None:
            for t in range(first+1,len(train[p])):
                assert master.learn(p,t,(first,))
    prefilled = len(master.learned)
    initial = master.cnf.clauses
    engine = pycryptosat.Solver(threads=16,verbose=1)
    added = 0
    traces = []
    end = "ROUND_CAP"
    fit = None
    for turn in range(48):
        budget = min(15,120-(monotonic()-started))
        if budget<1:
            end = "TIME_CAP"
            break
        cnf = master.cnf.data
        for batch in range(added,len(cnf),10000):
            engine.add_clauses([list(c) for c in cnf[batch:batch+10000]])
        added = len(cnf)
        native_start = monotonic()
        sat,assignment = engine.solve(time_limit=budget)
        rec = dict(round=turn,clauses=added,native=monotonic()-native_start,
                   native_status="SAT" if sat is True else "UNSAT" if sat is False else "UNKNOWN")
        traces.append(rec)
        if sat is not True:
            end = rec["native_status"]
            break
        gamma,flags = master.solution(assignment)
        assert sorted(gamma)==list(range(83)) and gamma[0]==d
        found = tape(train,base,gamma,k,s)
        rec.update(prefixes=list(map(len,found)),gamma=gamma,flags=flags)
        if all(len(heads)==len(row)-1 for heads,row in zip(found,train,strict=True)):
            path = HERE/f"front{index}_key.json"
            path.write_text(json.dumps(dict(root=base,gamma=gamma),separators=(",",":")),encoding="utf-8")
            predicted = tape(reserve,base,gamma,k,s)
            fit = dict(gamma=gamma,key_sha256=digest(path),prediction=predicted,
                       exact=gamma==[f["g"].index(c) for c in range(83)],reserve_correct=sum(
                           a==b for u,v in zip(predicted,f["tapes"][7:],strict=True) for a,b in zip(u,v)))
            end = "PHYSICAL_TRAIN_SAT"
            break
        learned = []
        for p,(actual,wanted) in enumerate(zip(found,flags,strict=True)):
            bad = next((t for t,(a,b) in enumerate(zip(actual,wanted),1) if (a==0)!=b),len(actual)+1)
            if bad>=len(train[p]):
                continue
            past = tuple(t for t in range(1,bad) if wanted[t-1])
            assert len(past)>=2
            for t in range(bad,min(bad+8,len(train[p]))):
                if master.learn(p,t,past):
                    learned.append([p,t,list(past)])
                if wanted[t-1]:
                    past = (*past,t)
        assert learned
        rec["learned"] = learned
        print(turn,"sum prefix",sum(rec["prefixes"]),"added",len(learned),flush=True)
    formula = HERE/f"front{index}.cnf"
    master.cnf.save(formula)
    output = dict(status=end,result=fit,rounds=traces,frame_positions=len(master.positions),
                  initial_clauses=initial,initial_reads=prefilled,clauses=master.cnf.clauses,variables=master.cnf.vars,
                  cnf_sha256=digest(formula),decoded_first_flags=master.first,elapsed=monotonic()-started)
    (HERE/f"front{index}.json").write_text(json.dumps(output,separators=(",",":")),encoding="utf-8")


def main():
    assert sum(map(len,json.loads(CORPUS.read_bytes())["full"].values()))==1036
    trials = []
    for i in range(2):
        log = HERE/f"front{i}.log"
        try:
            with log.open("wb") as stream:
                out = subprocess.run([sys.executable,"-B","-u",str(Path(__file__).resolve()),str(i)],stdout=stream,
                                     stderr=subprocess.STDOUT,timeout=155)
            assert out.returncode==0,log.read_text(encoding="utf-8",errors="replace")[-2000:]
            p = HERE/f"front{i}.json"
            r = json.loads(p.read_bytes())
            info = dict(status=r["status"],artifact_sha256=digest(p))
            print(i,r["status"],len(r["rounds"]),r["clauses"],flush=True)
        except subprocess.TimeoutExpired:
            info = dict(status="PARENT_CAP")
            print(i,"PARENT_CAP",flush=True)
        info["log_sha256"] = digest(log)
        trials.append(info)
    deps = (SOURCE,CORPUS,Path(__file__),HERE/"lazy.py",HERE/"FRONT_PLAN.md",HERE/"result.json")
    receipt = dict(cases=trials,hashes={str(p.relative_to(ROOT)):digest(p) for p in deps})
    (HERE/"front_result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    if len(sys.argv)==2:
        worker(int(sys.argv[1]))
    else:
        main()
