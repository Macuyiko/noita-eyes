from collections import Counter
import hashlib
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
pure = "--pure" in sys.argv
report = json.loads((here/("pure.json" if pure else "result.json")).read_bytes())
for name,digest in report["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policies = {p["name"]: {tuple(c): i for i,g in enumerate(p["groups"]) for c in g}
            for p in json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]}


def multiplier(rule, p, v):
    if rule[0]=="constant":
        return rule[1]
    bit = p if rule[0]=="phase" else v//rule[1]%5
    return (-1 if rule[-1] & (1<<bit) else 1)


def expansion(rule, n, t):
    row = rows[n]
    v = row[t]
    if not pure:
        assert v not in row[1:t]
    phase = row[1:t].count(27)%2
    p = phase
    factor = 1
    vec = Counter()
    for previous in reversed(row[1:t]):
        p ^= previous==27
        vec["offset",p,previous] += factor
        factor = factor*multiplier(rule,p,previous)%83
    assert p==0
    vec["slot",v] = factor
    return phase,vec


total = 0
for entry in report["results"]:
    rule = entry["rule"]
    for policy,witness in entry["witnesses"].items():
        if witness is None:
            continue
        weights = Counter()
        for ((n,t),(m,u)),k in witness["proof"]:
            group = policies[policy]
            assert group[n,t-1]==group[m,u-1]
            p,a = expansion(rule,n,t)
            q,b = expansion(rule,m,u)
            assert p==q
            for v in a.keys()|b.keys():
                weights[v] += k*(a[v]-b[v])
        a,b = witness["cards"]
        assert {v:c%83 for v,c in weights.items() if c%83}=={("slot",a):1,("slot",b):82}
        total += 1
print("PASS independent backward expansion of",total,"collision proofs")
