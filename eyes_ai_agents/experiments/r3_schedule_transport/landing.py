"""Retest each live landing of the surviving full schedules."""

import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from main import CORPUS, HERE, ROOT, bits, digest, propagate


def main():
    main = HERE/"result.json"
    receipt = json.loads(main.read_bytes())
    corpus = json.loads(CORPUS.read_bytes())
    rows = [corpus["full"][p] for p in corpus["names"]]
    assert sum(map(len,rows)) == 1036
    found = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = {}
        for head,out in receipt["results"]:
            kind,i,k,s,land,route,_ = head
            if kind == "plant":
                f = receipt["controls"][i]
                loaded = f["rows"]
                todo = [f["g"].index(0)]
            elif out["status"] in {"retained","cap"}:
                loaded = rows
                todo = list(bits(out["landing"]))
            else:
                continue
            label = f"{kind}{i}"
            found[label] = {}
            for d in todo:
                jobs[pool.submit(propagate,loaded,route,83,k,s,1<<d)] = label,d
        for job in as_completed(jobs):
            label,d = jobs[job]
            found[label][d] = job.result()
    for name,cases in found.items():
        status = [d for d,r in cases.items() if r["status"] in {"retained","cap"}]
        if name.startswith("plant"):
            assert len(status) == 1
        print(name,len(cases),len(status),sorted(status),flush=True)
    paths = (CORPUS,main,Path(__file__),HERE/"main.py",HERE/"LANDING_PLAN.md")
    out = dict(cases=found,hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"landing.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
