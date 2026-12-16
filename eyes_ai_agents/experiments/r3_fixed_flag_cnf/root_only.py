"""Run the same Boolean formulas with only the starting deck supplied."""

import json
import subprocess
import sys
from pathlib import Path
from time import monotonic

import pycryptosat

from encode import HERE,ROOT,digest
from launch import SOURCE,play,populate,selected


def worker(case):
    fixture = json.loads(SOURCE.read_bytes())["controls"][case]
    meta = json.loads((HERE/f"plant{case}_meta.json").read_bytes())
    chart = fixture["root"]
    assumptions = [slots[str(chart.index(int(c)))] for c,slots in meta["root"].items()]
    solver = pycryptosat.Solver(threads=16,verbose=1)
    populate(solver,HERE/f"plant{case}.cnf")
    print("solving with root-only assumptions",len(assumptions),flush=True)
    before = monotonic()
    result,solution = solver.solve(assumptions=assumptions,time_limit=40)
    now = monotonic()-before
    receipt = dict(status="SAT" if result is True else "UNSAT" if result is False else "UNKNOWN",
                   native_seconds=now,root_pins=len(assumptions),map_pins=0,key=None)
    if result:
        chosen = selected(meta["gamma"],solution)
        gamma = [chosen[p] for p in range(83)]
        frozen = HERE/f"root_only_{case}_key.json"
        frozen.write_text(json.dumps(dict(root=chart,gamma=gamma),separators=(",",":")),encoding="utf-8")
        assignment = HERE/f"root_only_{case}.model"
        assignment.write_bytes(bytes(bool(x) for x in solution))
        out = play(fixture["rows"],chart,gamma,meta["k"],meta["s"])
        for p in meta["training"]:
            assert [x==0 for x in out[p]]==[x==0 for x in fixture["tapes"][p]]
        matches = sum(x==y for p in meta["reserve"] for x,y in zip(out[p],fixture["tapes"][p]))
        receipt.update(key=json.loads(frozen.read_bytes()),model_sha256=digest(assignment),key_sha256=digest(frozen),
                       map_exact=gamma==[fixture["g"].index(p) for p in range(83)],
                       reserve_correct=matches,reserve_bodies=[out[p] for p in meta["reserve"]])
    print(receipt["status"],round(now,3),receipt.get("reserve_correct"),flush=True)
    (HERE/f"root_only_{case}_result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


def main():
    receipts = []
    for i in range(2):
        log = HERE/f"root_only_{i}.log"
        try:
            with log.open("wb") as stream:
                ans = subprocess.run([sys.executable,"-B","-u",str(Path(__file__).resolve()),str(i)],
                                     stdout=stream,stderr=subprocess.STDOUT,timeout=75)
            assert ans.returncode==0,log.read_text(encoding="utf-8",errors="replace")[-1800:]
            result = HERE/f"root_only_{i}_result.json"
            values = json.loads(result.read_bytes())
            values["artifact_sha256"] = digest(result)
        except subprocess.TimeoutExpired:
            values = dict(status="PARENT_CAP",key=None)
        values["log_sha256"] = digest(log)
        receipts.append(values)
        print(i,values["status"],round(values.get("native_seconds",0),3),values.get("reserve_correct"),flush=True)
    refs = (SOURCE,HERE/"result.json",Path(__file__),HERE/"launch.py",HERE/"encode.py",HERE/"ROOT_PLAN.md",
            *(HERE/f"plant{i}.cnf" for i in range(2)))
    evidence = dict(records=receipts,hashes={str(p.relative_to(ROOT)):digest(p) for p in refs})
    (HERE/"root_only.json").write_text(json.dumps(evidence,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv)==2:
        worker(int(sys.argv[1]))
    else:
        main()
