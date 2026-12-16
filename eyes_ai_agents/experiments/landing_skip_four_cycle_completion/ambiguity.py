import json
import time
from collections import Counter

from color import reserve_fixed
from fill import certify,try_fill
from run import HERE,POLICY,inputs,literal_data,read,sha


def first_difference(a,b):
    representatives = {},{}
    for i,(u,v) in enumerate(zip(a,b,strict=True)):
        for seen,color,other in ((representatives[0],u,b),(representatives[1],v,a)):
            former = seen.setdefault(color,i)
            if other[i]!=other[former]:
                return former,i
    return None


def alternative(colored,previous,rows,skips,ties):
    base = [{int(a):b for a,b in p.items()} for p in colored["maps"]]
    groups = [{int(a):b for a,b in p.items()} for p in colored["groups"]]
    choices = colored["assignment"]
    counts = Counter(choices)
    budget = time.monotonic()+20
    tested = 0
    for i,(source,group) in enumerate(zip(choices,groups,strict=True)):
        if counts[source]==1:
            continue
        for dest,p in enumerate(base):
            if dest==source or not p.keys().isdisjoint(group):
                continue
            if tested>=64 or time.monotonic()>=budget:
                return dict(status="LIMIT",tested=tested)
            tested += 1
            updated = [p.copy() for p in base]
            for a in group:
                del updated[source][a]
            updated[dest].update(group)
            fixed = reserve_fixed(updated)
            if fixed["status"]!="SAT":
                continue
            for code,a in fixed["assignments"]:
                updated[code][a] = a
            answer = try_fill(updated,970100,budget)
            if answer["status"]!="FULL":
                continue
            decoded = certify(answer["maps"],rows,ties,skips)["inputs"]
            earlier = previous["replay"]["inputs"]
            pair = first_difference(decoded,earlier)
            if pair is None:
                continue
            named = list(literal_data(rows))
            witness = [dict(cell=named[i],old=earlier[i],new=decoded[i]) for i in pair]
            return dict(status="DIFFERENT",tested=tested,move=[i,source,dest],
                        maps=answer["maps"],fixed=fixed,decoded=decoded,witness=witness)
    return dict(status="EXHAUSTED",tested=tested)


def main():
    color_file,fill_file = HERE/"color.json",HERE/"fill.json"
    colored,full = [read(p)["cases"] for p in (color_file,fill_file)]
    ties = read(POLICY)["retained"]
    evidence = []
    for spec,c,filled in zip(inputs(),colored,full,strict=True):
        name,_,rows,skips,plant = spec
        if not plant and not any(item["status"]=="DIFFERENT" for item in evidence[:2]):
            break
        outcome = alternative(c,filled["cases"][-1],rows,skips,ties)
        evidence.append(dict(name=name,**outcome))
        print(name,outcome["status"],outcome["tested"],outcome.get("witness"),flush=True)
    files = (color_file,fill_file,HERE/"ambiguity.py",HERE/"AMBIGUITY_PLAN.md")
    (HERE/"ambiguity.json").write_text(json.dumps(dict(cases=evidence,
        hashes={p.name:sha(p) for p in files}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
