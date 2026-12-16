from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest


def normal(active):
    return min(tuple(sorted((x-p)%83 for x in active)) for p in active)


def forward(state,chosen,slot):
    right = [i in state for i in range(83)]
    right = right[chosen+1:]+right[:chosen+1]
    right.insert(slot,right.pop(2))
    return normal(tuple(i for i,x in enumerate(right) if x))


states = {normal((0,*p)) for p in combinations(range(1,83),3)}
assert len(states)==22140
for name,item in saved["results"].items():
    slot = int(name)
    reverse = defaultdict(set)
    for state in states:
        for r in state:
            reverse[forward(state,r,slot)].add(state)
    bad = {a for a in states if any((r+1)%83 in a for r in a)}
    queue = list(bad)
    for state in queue:
        extra = reverse[state]-bad
        queue.extend(extra)
        bad.update(extra)
    safe = states-bad
    expected = {tuple(c["right"]) for c in item["cases"] if len(c["right"])==4}
    assert safe==expected
    for state in safe:
        for r in set(range(83))-set(state):
            expanded = (*state,r)
            assert any(normal(q) not in safe for q in combinations(expanded,4))
    print(slot,len(safe),"safe quadruples, no five-subset candidates",flush=True)
