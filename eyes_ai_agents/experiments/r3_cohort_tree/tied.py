"""Jointly impose both published proposed opening histories."""

import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from run import CORPUS, HERE, PRIOR, ROOT, digest, probe

PAIRS = (("E1","W1",50),("E4","E5",44))
SOURCES = [HERE.parent/"r3_shape_recovery"/f"{i}.json" for i in range(2)]


def ties(names):
    return [(sum(1 << names.index(p) for p in pair),stop) for *pair,stop in PAIRS]


def main():
    data = json.loads(CORPUS.read_bytes())
    names = data["names"]
    rows = [data["full"][p] for p in names]
    assert sum(map(len,rows)) == 1036
    conditions = ties(names)
    old = json.loads(PRIOR.read_bytes())["target"]
    controls = []
    for src in SOURCES:
        f = json.loads(src.read_bytes())
        for a,b,stop in PAIRS:
            assert [h == 0 for h in f["tapes"][a][:stop-1]] == [h == 0 for h in f["tapes"][b][:stop-1]]
        control = [[0]+f["ciphertext"][p] for p in names]
        assert sum(map(len,control)) == 1036
        d = f["updates"][1].index(0)
        solved = probe(control,83,37,37,list(range(37,83)),preferred=d,ties=conditions)
        assert solved["possible"] >> d & 1
        print("plant",d,solved["possible"].bit_count(),solved["unknown"].bit_count(),flush=True)
        controls.append(solved)
    target = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = {pool.submit(probe,rows,83,int(k),int(s),entry["landings"],ties=conditions): (k,s)
                for k,settings in old.items() for s,entry in settings.items()}
        for job in as_completed(jobs):
            k,s = jobs[job]
            out = job.result()
            target.setdefault(k,{})[s] = out
            print(k,s,*[out[x].bit_count() for x in ('possible','failed','unknown')],out['stop'],flush=True)
    paths = (CORPUS,PRIOR,Path(__file__),HERE/"run.py",HERE/"TIES_PLAN.md",*SOURCES)
    out = dict(target=target,controls=controls,conditions=conditions,
               hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"tied.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
