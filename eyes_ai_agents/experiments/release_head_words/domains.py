from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/release_head_words/fixed.json",
         "experiments/release_head_words/DOMAIN_PLAN.md","experiments/release_head_words/domains.py"]
corpus,prior = [json.loads((root/p).read_bytes()) for p in files[:2]]
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
results = {}
for name,case in prior["results"].items():
    active = set(case["active"])
    allowed = {}
    release = {}
    prefixes = defaultdict(dict)
    equal = [[tuple(c) for c in g] for g in case["groups"]]
    for n,row in rows.items():
        last = {}
        for t,v in enumerate(row):
            c = n,t
            earlier = last.get(v)
            if earlier is None and v in active:
                allowed[c] = {v}
            else:
                allowed[c] = set(active)
                release[c] = [(n,j) for j in range(0 if earlier is None else earlier+1,t)]
            prefixes[tuple(row[:t])].setdefault(v,[]).append(c)
            last[v] = t
    distinct = []
    for children in prefixes.values():
        equal.extend(xs for xs in children.values() if len(xs)>1)
        distinct.extend(combinations((xs[0] for xs in children.values()),2))
    history = []
    while True:
        changes = 0
        def restrict(c,keep,why):
            global changes
            if not allowed[c]<=keep:
                allowed[c].intersection_update(keep)
                history.append([c,sorted(allowed[c]),why])
                changes += 1
        for c,options in release.items():
            restrict(c,set().union(*(allowed[x] for x in options)),["release",options])
        for g in equal:
            shared = set.intersection(*(allowed[c] for c in g))
            for c in g:
                restrict(c,shared,["equal",g])
        for a,b in distinct:
            if len(allowed[a])==1:
                restrict(b,active-allowed[a],["distinct",a])
            if len(allowed[b])==1:
                restrict(a,active-allowed[b],["distinct",b])
        empty = next((c for c,d in allowed.items() if not d),None)
        if empty is not None or not changes:
            break
    results[name] = dict(empty=empty,history=history)
    print(name,empty,len(history),flush=True)
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"domains.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")
