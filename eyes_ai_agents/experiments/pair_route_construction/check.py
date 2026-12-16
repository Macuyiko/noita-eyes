from collections import Counter
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/pair_route_construction/result.json","experiments/pair_route_construction/split.json",
         "experiments/pair_route_construction/CHECK_PLAN.md","experiments/pair_route_construction/check.py"]
corpus,policy,r,s = [json.loads((root/p).read_bytes()) for p in files[:4]]
for report in (r,s):
    for p,h in report["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
old = {(a,b):v for a,b,v in r["target"]["lookup"]}
new = {(a,b):v for a,b,v in s["candidate"]["lookup"]}
assert old.keys()==new.keys()
assert {(old[k],new[k]) for k in old if old[k]!=new[k]}=={(s["candidate"]["old"],s["candidate"]["new"])}
results = {}
for tag,key,witness in (("greedy",old,r["target"]),("split",new,s["candidate"])):
    hubs = set(key.values())
    assert sorted(hubs)==witness["hidden"]
    seen = set()
    counts = Counter()
    words = {}
    for n,row in rows.items():
        deck = list(range(83))
        context = -1
        word = []
        for expected in row:
            a = deck.index(expected)
            assert a not in hubs
            b = key[context,expected]
            deck[a],deck[b] = deck[b],deck[a]
            word.append(a)
            counts[b] += 1
            context = expected
        assert word==witness["paths"][n]
        words[n] = word
        seen.update(word)
        deck = list(range(83))
        context = -1
        out = []
        for a in word:
            eye = deck[a]
            b = key[context,eye]
            deck[a],deck[b] = deck[b],deck[a]
            out.append(eye)
            context = eye
        assert out==row
    assert len(seen)==83-len(hubs)
    alignment = {}
    for p in policy["policies"]:
        if p["name"] in ("full139","P4","P4_data"):
            alignment[p["name"]] = [sum(len({words[n][t] for n,t in g})==1 for g in p["groups"]),len(p["groups"])]
    results[tag] = dict(heads=len(seen),hidden=len(hubs),alignment=alignment,
                        largest_route=max(counts.values()))
print("PASS independent encoders and decoders",results)
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"check.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
