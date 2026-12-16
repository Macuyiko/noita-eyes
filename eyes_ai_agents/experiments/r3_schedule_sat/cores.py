"""Generalize learned SAT counterexamples to shared-state windows."""

import importlib.util
import json
from collections import Counter,defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC = importlib.util.spec_from_file_location("schedule_core_audit",HERE/"audit.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)
engine = audit.engine


def window(rows,panels,flags,start,cut):
    text = [[0,*rows[p][start:cut+1]] for p in panels]
    route = defaultdict(int)
    for index,marks in enumerate(flags):
        for t in engine.bits(marks):
            if start<=t<=cut:
                route[t-start+1] |= 1<<index
    return text,sorted(route.items())


def compress(rows,k,s,rule):
    cut,panels,flags,one = (rule[x] for x in ("cut","panels","flags","landing"))
    outside = ((1<<83)-1)^((1<<k)-1)
    through = next((t for t in range(1,cut+1) if len({m>>t&1 for m in flags})!=1),cut)
    full_rows,full_route = window(rows,panels,flags,1,cut)
    widened = audit.checker.closed(full_rows,full_route,83,k,s,outside)[0]
    land = outside if widened else 1<<one
    for start in range(through,0,-1):
        text,route = window(rows,panels,flags,start,cut)
        excluded,_ = audit.checker.closed(text,route,83,k,s,land)
        if excluded:
            return dict(panels=panels,start=start,cut=cut,flags=[m & ((1<<(cut+1))-(1<<start)) for m in flags],
                        landing=land,widened=widened)
    raise AssertionError("independent source clause failed")


def main():
    path = HERE/"result.json"
    doc = json.loads(path.read_bytes())
    original = engine.TRANSPORT/"result.json"
    controls = json.loads(original.read_bytes())["controls"][:2]
    source = json.loads(engine.CORPUS.read_bytes())
    full = [source["full"][p] for p in source["names"]]
    assert sum(map(len,full))==1036
    total = {}
    for tag,case in doc["cases"].items():
        if tag.startswith("plant"):
            f = controls[int(tag[-1])]
            rows,k,s = (f[v] for v in ("rows","k","s"))
        else:
            k,s = int(tag[4:]),29 if tag=="eyes27" else 37
            rows = full
        cores = [compress(rows,k,s,r["rule"]) for r in case["iterations"] if "rule" in r]
        signatures = {json.dumps(row,sort_keys=True) for row in cores}
        lengths = Counter(r["cut"]-r["start"]+1 for r in cores)
        result = dict(cores=cores,unique=len(signatures),widened=sum(r["widened"] for r in cores),lengths=lengths)
        total[tag] = result
        print(tag,len(cores),len(signatures),result["widened"],lengths,flush=True)
    paths = (path,original,engine.CORPUS,Path(__file__),HERE/"audit.py",HERE/"CORE_PLAN.md",engine.TRANSPORT/"audit.py")
    receipt = dict(cases=total,hashes={str(p.relative_to(ROOT)):engine.digest(p) for p in paths})
    (HERE/"cores.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
