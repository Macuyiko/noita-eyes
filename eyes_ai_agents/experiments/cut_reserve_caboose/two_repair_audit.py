from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ("two_repair_result","two_repair_sat_result","sparse_repair_result",
         "full_repair_domain_result")
records = {}
for name in files:
    value = json.loads((here/(name+".json")).read_bytes())
    for path,digest in value["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
    records[name] = value
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
rows = [raw["W1"][25:98],raw["E2"][25:106]]
inventory = json.loads((here/"dense_propagated_result.json").read_bytes())["results"]
screen = records["sparse_repair_result"]["screen"]
verified = 0


@lru_cache(maxsize=1024)
def slots(panel,word):
    deck = list(range(83))
    readouts = []
    domains = {}
    for t,eye in enumerate(rows[panel]):
        before = deck[:39]
        readouts.append(before)
        domains[eye] = domains.get(eye,set(before))&set(before)
        for _ in range(39):
            deck.insert(0,deck.pop())
        if word>>t&1:
            deck[39:] = deck[39:][::-1]
    return domains,readouts


for policy,case in records["full_repair_domain_result"]["results"].items():
    gap,early,late = map(int,policy.split(","))
    seeds = {tuple(b&((1<<n)-1) for b,n in zip(win["bits"],(57,60)))
             for win in inventory[str(gap)]["case"]["wins"]}
    pairs = {((w<<15)|a,(e<<20)|b) for w,e in seeds
             for a,b in screen[str((w,e))]["survivors"][str(early)]}
    assert len(pairs)==case["tested"] and not case["survivors"]
    failure = Counter()
    for words in pairs:
        l,r = [slots(p,word) for p,word in enumerate(words)]
        domains = {eye:values.copy() for eye,values in (l[0]|r[0]).items()}
        for eye in l[0].keys()&r[0].keys():
            domains[eye] = l[0][eye]&r[0][eye]
        while True:
            previous = {eye:frozenset(values) for eye,values in domains.items()}
            for d in range(15):
                if d==early:
                    continue
                j = d+2*(d>=gap)
                locations = ((0,15+j),(0,45+j),(1,20+d),(1,55+d))
                views = [(rows[p][t],(l,r)[p][1][t]) for p,t in locations]
                choices = set.intersection(*[
                    {h for h,x in enumerate(layout) if x in domains[eye]} for eye,layout in views])
                if not choices:
                    break
                for eye,layout in views:
                    domains[eye].intersection_update(layout[h] for h in choices)
                if not all(domains[eye] for eye,_ in views):
                    break
            else:
                assert any(previous[eye]!=slots for eye,slots in domains.items())
                continue
            failure[d] += 1
            break
    assert failure=={int(d):v for d,v in case["failed"].items()}
    verified += len(pairs)
print("PASS:",verified,"independent sparse schedule-policy contradictions, all before offset 15")
