"""Freeze Boolean formulas and run the native portfolio in child processes."""

import json
import subprocess
import sys
from pathlib import Path
from time import monotonic

import pycryptosat

from encode import CORPUS,HERE,ROOT,TRANSPORT,digest,pinned,prepare


SOURCE = TRANSPORT/"result.json"


def populate(solver,path):
    with path.open("rb") as stream:
        header = stream.readline().split()
        assert header[:2]==[b"p",b"cnf"]
        batch,count = [],0
        for line in stream:
            ls = list(map(int,line.split()))
            assert ls.pop()==0
            batch.append(ls)
            if len(batch)==10000:
                solver.add_clauses(batch)
                count += len(batch)
                batch.clear()
        if batch:
            solver.add_clauses(batch)
            count += len(batch)
        assert count==int(header[3])
    return count


def selected(words,solution):
    kept = {}
    for name,choices in words.items():
        [p] = [int(p) for p,lit in choices.items() if solution[lit]]
        kept[int(name)] = p
    return kept


def play(rows,key,gamma,k,s):
    out = []
    for row in rows:
        slots = [key.index(c) for c in range(83)]
        heads = []
        for c in row[1:]:
            h = slots[c]
            if h>=k:
                break
            heads.append(h)
            slots = [(p-s)%83 if h else gamma[p] for p in slots]
        out.append(heads)
    return out


def worker(case,mode):
    raw = SOURCE.read_bytes()
    fixture = json.loads(raw)["controls"][case]
    path = HERE/f"plant{case}.cnf"
    meta = json.loads((HERE/f"plant{case}_meta.json").read_bytes())
    with_pins = mode=="pinned"
    budget = 15 if with_pins else 90
    workers = 1 if with_pins else 16
    solver = pycryptosat.Solver(threads=workers,verbose=1)
    start = monotonic()
    count = populate(solver,path)
    elapsed_loading = monotonic()-start
    true = [fixture["g"].index(x) for x in range(83)]
    if with_pins:
        normalized = {tag:{int(x):{int(z):v for z,v in sites.items()} for x,sites in meta[tag].items()}
                      for tag in ("gamma","root")}
        assumptions = pinned(normalized,fixture["root"],true)
    else:
        assumptions = []
    print(f"solving {count} clauses on {workers} threads",flush=True)
    start = monotonic()
    result,solution = solver.solve(assumptions=assumptions,time_limit=budget)
    end = monotonic()-start
    response = dict(status="SAT" if result is True else "UNSAT" if result is False else "UNKNOWN",
                    native_seconds=end,loading_seconds=elapsed_loading,workers=workers,
                    assumptions=len(assumptions),solver=pycryptosat.__version__,key=None)
    if result:
        frame = selected(meta["root"],solution)
        inv = selected(meta["gamma"],solution)
        reverse = {p:c for c,p in frame.items()}
        rest = iter(sorted(set(range(83)).difference(frame)))
        root = [reverse[i] if i in reverse else next(rest) for i in range(83)]
        gamma = [inv[i] for i in range(83)]
        assert sorted(gamma)==sorted(root)==list(range(83))
        key = dict(root=root,gamma=gamma)
        freeze = HERE/f"plant{case}_{mode}_key.json"
        freeze.write_text(json.dumps(key,separators=(",",":")),encoding="utf-8")
        file = HERE/f"plant{case}_{mode}.model"
        file.write_bytes(bytes(bool(v) for v in solution))
        full = play(fixture["rows"],root,gamma,meta["k"],meta["s"])
        tapes = fixture["tapes"]
        for i in meta["training"]:
            assert len(tapes[i])==len(full[i]) and all((a==0)==(b==0) for a,b in zip(tapes[i],full[i],strict=True))
        response.update(key=key,key_sha256=digest(freeze),assignment_sha256=digest(file),
                        root_exact=root==fixture["root"],map_exact=gamma==true,
                        reserve=[full[i] for i in meta["reserve"]],
                        reserve_correct=sum(x==y for i in meta["reserve"] for x,y in zip(full[i],tapes[i])))
    print(mode,response["status"],f"{end:.3f}",flush=True)
    (HERE/f"plant{case}_{mode}.json").write_text(json.dumps(response,separators=(",",":")),encoding="utf-8")


def child(case,mode):
    trace = HERE/f"plant{case}_{mode}.log"
    try:
        with trace.open("wb") as stream:
            ran = subprocess.run([sys.executable,"-B","-u",str(Path(__file__).resolve()),str(case),mode],
                                 stdout=stream,stderr=subprocess.STDOUT,timeout=135 if mode=="blind" else 45)
        assert ran.returncode==0,trace.read_text(encoding="utf-8",errors="replace")[-1800:]
    except subprocess.TimeoutExpired:
        return dict(status="PARENT_CAP",log_sha256=digest(trace),key=None)
    p = HERE/f"plant{case}_{mode}.json"
    values = json.loads(p.read_bytes())
    return dict(values,log_sha256=digest(trace),artifact_sha256=digest(p))


def main():
    data = json.loads(CORPUS.read_bytes())
    assert sum(map(len,data["full"].values()))==1036
    controls = json.loads(SOURCE.read_bytes())["controls"][:2]
    trials = []
    for i,f in enumerate(controls):
        meta = prepare(i,f)
        print(i,"CNF",meta["variables"],meta["clauses"],meta["bytes"],flush=True)
        fixed = child(i,"pinned")
        assert fixed["status"]=="SAT" and fixed["root_exact"] and fixed["map_exact"] and fixed["reserve_correct"]==232
        print(i,"pinned",fixed["status"],round(fixed["native_seconds"],3),flush=True)
        blind = child(i,"blind")
        print(i,"blind",blind["status"],round(blind.get("native_seconds",0),3),blind.get("reserve_correct"),flush=True)
        trials.append(dict(case=i,meta_sha256=digest(HERE/f"plant{i}_meta.json"),pinned=fixed,blind=blind))
    files = (CORPUS,SOURCE,Path(__file__),HERE/"encode.py",HERE/"PLAN.md",TRANSPORT/"main.py")
    receipt = dict(records=trials,hashes={str(p.relative_to(ROOT)):digest(p) for p in files})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv)==3:
        worker(int(sys.argv[1]),sys.argv[2])
    else:
        main()
