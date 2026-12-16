"""Find a shorter prefix that certifies each complete schedule is impossible."""

import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import monotonic

from main import CORPUS, HERE, ROOT, bits, digest, propagate


OPEN = {"cap","retained"}


def at_cut(rows,route,cut,k,s,land):
    r = [v[:cut+1] for v in rows]
    tr = [(t,p) for t,p in route if t <= cut]
    merged = propagate(r,tr,83,k,s,land)
    if merged["status"] not in OPEN:
        return dict(closed=True,merged=merged["status"],tested=0)
    pending = list(bits(merged["landing"]))
    tried = []
    for d in pending:
        done = propagate(r,tr,83,k,s,1<<d)
        tried.append((d,done["status"]))
        if done["status"] in OPEN:
            return dict(closed=False,merged=merged["status"],read=tried[-1],tested=len(tried))
    return dict(closed=True,merged=merged["status"],tested=len(tried),cases=tried)


def locate(rows,route,k,s,land):
    start = monotonic()
    lo,hi = 0,max(map(len,rows))-1
    tested = {}
    while hi-lo>1:
        if monotonic()-start >= 90:
            break
        mid = (hi+lo)//2
        answer = at_cut(rows,route,mid,k,s,land)
        tested[mid] = answer
        if answer["closed"]:
            hi = mid
        else:
            lo = mid
    for q in (lo,hi):
        if q not in tested:
            tested[q] = at_cut(rows,route,q,k,s,land)
    assert not tested[lo]["closed"] and tested[hi]["closed"]
    return dict(last_open=lo,rejected_by=hi,tested=tested,seconds=monotonic()-start)


def main():
    file = HERE/"result.json"
    out = json.loads(file.read_bytes())
    data = json.loads(CORPUS.read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    assert sum(map(len,rows)) == 1036
    bound = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = {}
        for head,r in out["results"]:
            if head[0] != "eyes":
                continue
            _,i,k,s,land,route,_ = head
            jobs[pool.submit(locate,rows,route,k,s,land)] = i
        for job in as_completed(jobs):
            out = job.result()
            bound[jobs[job]] = out
            print(jobs[job],out["last_open"],out["rejected_by"],flush=True)
    paths = (CORPUS,file,Path(__file__),HERE/"main.py",HERE/"BOUNDARY_PLAN.md",HERE/"landing.json")
    evidence = dict(cases=bound,hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"boundary.json").write_text(json.dumps(evidence,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
