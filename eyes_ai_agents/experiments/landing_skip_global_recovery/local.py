import hashlib
import itertools
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
driver = runpy.run_path(str(HERE/"run.py"))
audit = runpy.run_path(str(HERE/"check.py"))
read,sha = audit["read"],audit["sha"]


def scan(p,case):
    words = driver["pack"](p["rows"])
    book = {0,*p["book"]}
    ring = case["best"][:]
    score = audit["replay"](words,ring,book)[0]
    assert score==case["best_score"]
    best = score
    gains = unchanged = losses = 0
    for i,j in itertools.combinations(range(2,83),2):
        ring[i],ring[j] = ring[j],ring[i]
        new = audit["replay"](words,ring,book)[0]
        ring[i],ring[j] = ring[j],ring[i]
        gains += new<score
        unchanged += new==score
        losses += new>score
        best = min(best,new)
    assert gains+unchanged+losses==3240
    return dict(improvements=gains,same=unchanged,worse=losses,start=score,best=best)


def main():
    path = HERE/"local.json"
    assert not path.exists()
    sources = read(driver["SOURCES"])
    cases = [HERE/f"case{i}.json" for i in range(2)]
    record = dict(cases=[scan(p,read(c)) for p,c in zip(sources,cases,strict=True)],
        hashes={p.relative_to(driver["ROOT"]).as_posix():sha(p.read_bytes())
                for p in cases+[driver["SOURCES"],HERE/"LOCAL_PLAN.md",HERE/"check.py",Path(__file__).resolve()]})
    driver["save"](path,record)
    print(record["cases"])


if __name__=="__main__":
    main()
