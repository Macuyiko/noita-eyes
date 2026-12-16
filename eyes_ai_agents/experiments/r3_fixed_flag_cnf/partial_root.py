"""Rank root clues from observed training reads, then reveal their true slots."""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from time import monotonic

import pycryptosat

from encode import HERE,ROOT,digest
from launch import SOURCE,play,populate,selected


def ranking(fixture,meta):
    triggers,others = Counter(),Counter()
    for i in meta["training"]:
        for label,head in zip(fixture["rows"][i][1:],fixture["tapes"][i],strict=True):
            (triggers if not head else others)[label] += 1
    open_labels = [int(c) for c,sites in meta["root"].items() if len(sites)>1]
    return sorted(open_labels,key=lambda c:(-triggers[c],-others[c],c))


def solve(case,count):
    fixture = json.loads(SOURCE.read_bytes())["controls"][case]
    meta = json.loads((HERE/f"plant{case}_meta.json").read_bytes())
    keep = ranking(fixture,meta)[:count]
    assert len(keep)==count
    start = fixture["root"]
    pins = [meta["root"][str(c)][str(start.index(c))] for c in keep]
    solver = pycryptosat.Solver(threads=16,verbose=1)
    populate(solver,HERE/f"plant{case}.cnf")
    print("solving with partial root pins",len(pins),flush=True)
    before = monotonic()
    value,solution = solver.solve(assumptions=pins,time_limit=40)
    res = dict(status="SAT" if value is True else "UNSAT" if value is False else "UNKNOWN",
               native_seconds=monotonic()-before,key=None,clues=keep,pins=pins)
    prefix = HERE/f"partial_{case}_{count}"
    if value:
        root_slots,gamma_map = (selected(meta[tag],solution) for tag in ("root","gamma"))
        occupied = {p:c for c,p in root_slots.items()}
        left = iter(sorted(set(range(83)).difference(root_slots)))
        root = [occupied[p] if p in occupied else next(left) for p in range(83)]
        gamma = [gamma_map[p] for p in range(83)]
        assert sorted(root)==sorted(gamma)==list(range(83)) and all(root.index(c)==start.index(c) for c in keep)
        key = dict(root=root,gamma=gamma)
        key_file = prefix.with_suffix(".key.json")
        key_file.write_text(json.dumps(key,separators=(",",":")),encoding="utf-8")
        model = prefix.with_suffix(".model")
        model.write_bytes(bytes(bool(v) for v in solution))
        decoded = play(fixture["rows"],root,gamma,meta["k"],meta["s"])
        assert all([h==0 for h in decoded[p]]==[h==0 for h in fixture["tapes"][p]] for p in meta["training"])
        res.update(key=key,key_sha256=digest(key_file),model_sha256=digest(model),root_exact=root==start,
                   map_exact=gamma==[fixture["g"].index(x) for x in range(83)],reserve=[decoded[p] for p in meta["reserve"]],
                   reserve_correct=sum(a==b for p in meta["reserve"] for a,b in zip(decoded[p],fixture["tapes"][p])))
    prefix.with_suffix(".json").write_text(json.dumps(res,separators=(",",":")),encoding="utf-8")
    print(res["status"],res["native_seconds"],res.get("reserve_correct"),flush=True)


def main():
    cases = []
    for i in range(2):
        series = []
        for count in (24,48):
            bound = HERE/f"partial_{i}_{count}"
            log = bound.with_suffix(".log")
            try:
                with log.open("wb") as stream:
                    ran = subprocess.run([sys.executable,"-B","-u",str(Path(__file__).resolve()),str(i),str(count)],
                                         stdout=stream,stderr=subprocess.STDOUT,timeout=75)
                assert ran.returncode==0,log.read_text(encoding="utf-8",errors="replace")[-1800:]
                file = bound.with_suffix(".json")
                out = json.loads(file.read_bytes())
                out["artifact_sha256"] = digest(file)
            except subprocess.TimeoutExpired:
                out = dict(status="PARENT_CAP",key=None)
            out.update(log_sha256=digest(log),count=count)
            series.append(out)
            print(i,count,out["status"],round(out.get("native_seconds",0),3),out.get("reserve_correct"),flush=True)
            if out.get("root_exact") and out.get("map_exact") and out.get("reserve_correct")==232:
                break
        cases.append(series)
    deps = (SOURCE,Path(__file__),HERE/"PARTIAL_PLAN.md",HERE/"root_only.json",HERE/"launch.py",HERE/"encode.py",
            *(HERE/f"plant{i}{suffix}" for i in range(2) for suffix in (".cnf","_meta.json")))
    complete = dict(cases=cases,hashes={str(p.relative_to(ROOT)):digest(p) for p in deps})
    (HERE/"partial_root.json").write_text(json.dumps(complete,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv)==3:
        solve(*map(int,sys.argv[1:]))
    else:
        main()
