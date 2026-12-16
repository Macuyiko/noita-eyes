from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
source = ROOT/"data/corpus.json"
prior = HERE/"copy_repair_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = (tuple(raw["W1"][25:98]),tuple(raw["E2"][25:106]))


@lru_cache(maxsize=None)
def build(row,start,bits,cap):
    results = []
    for n in range(cap+1):
        for positions in combinations(range(start),n):
            word = (bits<<start)|sum(1<<p for p in positions)
            deck = list(range(83))
            domains = {}
            live = []
            for t,eye in enumerate(row):
                slots = deck[:39]
                available = sum(1<<slot for slot in slots)
                domains[eye] = domains.get(eye,available)&available
                if not domains[eye]:
                    break
                live.append(slots)
                deck = deck[-39:]+deck[:-39]
                if word>>t&1:
                    deck[39:] = deck[39:][::-1]
            else:
                results.append((word,domains,live))
    return results


def certificates(seed,gap,offset,keep,cap,limit=24):
    panels = [build(row,b,word,cap) for row,b,word in zip(rows,(15,20),seed)]
    groups = []
    for i in range(limit):
        j = i+2*(i>=gap)
        group = ((0,15+j),(0,45+j),(1,20+i),(1,55+i))
        groups.append(tuple(group[k] for k in (keep if i==offset else range(4))))
    found = 0
    eliminated = Counter()
    survivors = []
    for (a,da,la),(b,db,lb) in product(*panels):
        if any(not (da[eye]&db[eye]) for eye in da.keys()&db.keys()):
            continue
        found += 1
        shared = da|db
        for eye in da.keys()&db.keys():
            shared[eye] = da[eye]&db[eye]
        live = (la,lb)
        for i,group in enumerate(groups):
            heads = (1<<39)-1
            for p,t in group:
                slots = shared[rows[p][t]]
                heads &= sum(1<<h for h,s in enumerate(live[p][t]) if slots>>s&1)
                if not heads:
                    break
            if not heads:
                eliminated[i] += 1
                break
        else:
            survivors.append((a,b))
    assert found==sum(eliminated.values())+len(survivors)
    return dict(local=list(map(len,panels)),shared=found,eliminated=eliminated,survivors=survivors)


results = {}
for name,policies in json.loads(prior.read_bytes())["results"].items():
    gap = int(name)
    for p in policies:
        if p["status"]!="SAT" or len(p["blocks"])!=1:
            continue
        seed = p["tried"][-1]["seed"]
        result = {cap:certificates(seed,gap,p["offset"],p["blocks"][0],cap) for cap in (2,3)}
        assert result[2]["shared"]==11 and not result[2]["survivors"]
        label = f"{gap},{p['offset']},{p['blocks'][0]}"
        results[label] = result
        print(label,[(n,c["shared"],len(c["survivors"]),dict(c["eliminated"]))
                     for n,c in result.items()],flush=True)
paths = (source,prior,HERE/"FORK_DOMAIN_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"fork_domain_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                        indent=2)+"\n")
