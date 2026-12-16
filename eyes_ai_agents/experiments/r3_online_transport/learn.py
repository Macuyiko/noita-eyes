"""Turn verified fixed-map prefix failures into smaller schedule rules."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRANSPORT = HERE.parent/"r3_schedule_transport"
sys.path.insert(0,str(TRANSPORT))
from boundary import at_cut
from main import CORPUS, digest


def subset(rows,route,members):
    selected = [rows[p] for p in members]
    projected = []
    for t,mask in route:
        folded = sum(1<<i for i,p in enumerate(members) if mask >> p & 1)
        if folded:
            projected.append((t,folded))
    return selected,projected


def learn(rows,head,boundary):
    _,index,k,s,land,route,_ = head
    cutoff = boundary["rejected_by"]
    short = [r[:cutoff+1] for r in rows]
    marks = [(t,p) for t,p in route if t<=cutoff]
    all_landings = (1<<83)-(1<<k)
    wide = at_cut(short,marks,cutoff,k,s,all_landings)["closed"]
    land = all_landings if wide else land
    cache = {}

    def excludes(members):
        key = tuple(members)
        if key not in cache:
            kept,mask = subset(short,marks,members)
            cache[key] = at_cut(kept,mask,cutoff,k,s,land)["closed"]
        return cache[key]

    choices = []
    panels = list(range(len(rows)))
    for path in (panels,reversed(panels)):
        remaining = panels.copy()
        for p in path:
            without = [q for q in remaining if q != p]
            if without and excludes(without):
                remaining = without
        choices.append(remaining)
    few = min(choices,key=lambda p:(len(p),p))
    assert excludes(few)
    times = [[t for t,m in marks if m>>p&1] for p in few]
    return dict(index=index,k=k,s=s,land=land,wide=wide,cut=cutoff,panels=few,flags=times,checks=len(cache))


def main():
    corpus = json.loads(CORPUS.read_bytes())
    rows = [corpus["full"][p] for p in corpus["names"]]
    assert sum(map(len,rows))==1036
    before = TRANSPORT/"result.json"
    cuts = TRANSPORT/"boundary.json"
    recorded = json.loads(before.read_bytes())["results"]
    limits = json.loads(cuts.read_bytes())["cases"]
    jobs = [head for head,_ in recorded if head[0]=="eyes"]
    with ProcessPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(learn,rows,head,limits[str(head[1])]) for head in jobs]
        rules = [f.result() for f in futures]
    print("cores",len(rules),"wide",sum(r["wide"] for r in rules),"sizes",
          {i:sum(len(r["panels"])==i for r in rules) for i in range(1,10)},flush=True)
    paths = (CORPUS,before,cuts,Path(__file__),HERE/"PLAN.md",TRANSPORT/"main.py",TRANSPORT/"boundary.py")
    out = dict(rules=rules,hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"learned.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
