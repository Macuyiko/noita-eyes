"""Shrink singleton cores to window rules and transport them by relabeling."""

import json
from pathlib import Path

from learn import CORPUS, HERE, ROOT, at_cut, digest


def pattern(row):
    keys = {}
    return tuple(keys.setdefault(c,len(keys)) for c in row)


def shorten(rows,rule):
    [p] = rule["panels"]
    [marks] = rule["flags"]
    cutoff = rule["cut"]
    for start in range(cutoff,0,-1):
        window = rows[p][start:cutoff+1]
        route = [(t-start+1,1) for t in marks if t>=start]
        closed = at_cut([[0,*window]],route,len(window),rule["k"],rule["s"],rule["land"])["closed"]
        if closed:
            return start,window,[v for v,_ in route]
    raise AssertionError("original window must be excluded")


def main():
    data = json.loads(CORPUS.read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    assert sum(map(len,rows)) == 1036
    learned = HERE/"learned.json"
    first = json.loads(learned.read_bytes())
    local = {}
    unique = {}
    for r in first["rules"]:
        if len(r["panels"])!=1:
            continue
        start,text,flags = shorten(rows,r)
        sig = pattern(text)
        positions = [[p,i] for p,row in enumerate(rows) for i in range(1,len(row)-len(text)+1)
                     if pattern(row[i:i+len(text)])==sig]
        local[r["index"]] = dict(start=start,width=r["k"],stride=r["s"],land=r["land"],
                               pattern=sig,heads=flags,positions=positions)
        for p,i in positions:
            cut = i+len(text)-1
            at = [i+t-1 for t in flags]
            item = r["k"],r["s"],r["land"],p,i,cut,tuple(at)
            unique.setdefault(item,[]).append(r["index"])
    print("local rules",len(local),"lengths",sorted(len(v["pattern"]) for v in local.values()),
          "distinct positions",len(unique),flush=True)
    out = dict(local=local,applied=[[*k,from_] for k,from_ in sorted(unique.items())],
               hashes={str(p.relative_to(ROOT)):digest(p) for p in
                       (CORPUS,learned,Path(__file__),HERE/"LOCAL_PLAN.md",HERE/"learn.py")})
    (HERE/"local.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
