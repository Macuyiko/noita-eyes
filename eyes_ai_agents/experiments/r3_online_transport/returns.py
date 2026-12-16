"""Compile head-offset contradictions forced by two observed card returns."""

import json
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from learn import CORPUS, HERE, ROOT, TRANSPORT, digest
from orbit import add_orbits, rules_for
from search import SETTINGS, attempt, bit_flags, get_rules


def witnesses(rows):
    for p,row in enumerate(rows):
        locations = defaultdict(list)
        for t,c in enumerate(row[1:],1):
            locations[c].append(t)
        for gap in range(2,(len(row)-3)//2+1):
            for a in range(1,len(row)-2*gap-1):
                b,c = a+gap,a+2*gap
                for x in locations[row[a]]:
                    if not b<x<c:
                        continue
                    for y in locations[row[b]]:
                        if y>c:
                            yield p,a,b,c,x,y


def unlikely(n,k,s,rows):
    legal = {(a-b)%n for a in range(1,k) for b in range(1,k)}
    result = {}
    for p,a,b,c,x,y in witnesses(rows):
        shift = (y-c-(x-b))*s % n
        if shift in legal:
            continue
        result.setdefault((p,a,b,c,y),(p,a,b,c,x,y))
    return list(result.values())


def join(rules,clauses,k):
    result = defaultdict(list,{cut:entries.copy() for cut,entries in rules.items()})
    extent = (1<<83)-(1<<k)
    for p,a,b,c,x,y in clauses:
        deadline = ((1<<(y-a+1))-1)<<a
        result[y].append((extent,[(p,deadline,bit_flags((a,b,c)))]))
    return result


def main():
    data = json.loads(CORPUS.read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    assert sum(map(len,rows)) == 1036
    e3 = data["names"].index("E3")
    special = (e3,7,11,15,12,20)
    assert special in witnesses(rows)
    all_settings = [(k,s) for k in (27,37) for s in range(k,85-k)]
    report = {}
    for k,s in all_settings:
        cases = unlikely(83,k,s,rows)
        report[f"{k}_{s}"] = dict(total=len(cases),e3=any(v[:4]==special[:4] and v[-1]==20 for v in cases))
    for k in (27,37):
        group = {s:report[f"{k}_{s}"] for a,s in all_settings if a==k}
        print("width",k,"rules",sum(r["total"] for r in group.values()),"E3",
              [s for s,r in group.items() if r["e3"]],flush=True)
    source = TRANSPORT/"result.json"
    plants = json.loads(source.read_bytes())["controls"]
    old,local = (json.loads((HERE/n).read_bytes()) for n in ("learned.json","local.json"))
    fixtures = [(f"width{k}_stride{s}",rows,k,s,(1<<83)-(1<<k),True) for k,s in SETTINGS]
    fixtures += [(f"plant{i}",f["rows"],f["k"],f["s"],1<<f["g"].index(0),False) for i,f in enumerate(plants)]
    results = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        pending = {}
        for tag,r,k,s,d,target in fixtures:
            constraints = unlikely(83,k,s,r)
            if not target:
                f = plants[int(tag[-1])]
                for p,a,b,c,x,y in constraints:
                    assert [i for i in range(a,y+1) if f["tapes"][p][i-1]==0] != [a,b,c]
            before = get_rules(r,k,s,target,old["rules"],local["local"])
            combined = join(add_orbits(before,rules_for(r),k),constraints,k)
            pending[pool.submit(attempt,r,k,s,d,"learned",combined)] = tag,constraints
        for job in as_completed(pending):
            tag,cases = pending[job]
            out = job.result()
            results[tag] = dict(search=out,clauses=cases)
            print(tag,len(cases),out["stop"],out["nodes"],out["counters"]["peak"],
                  out["counters"]["learned_rejections"],flush=True)
    deps = (CORPUS,source,Path(__file__),HERE/"RETURN_PLAN.md",HERE/"search.py",HERE/"orbit.py",HERE/"learned.json",HERE/"local.json")
    out = dict(settings=report,checks=results,special=special,
               hashes={str(p.relative_to(ROOT)):digest(p) for p in deps})
    (HERE/"returns.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
