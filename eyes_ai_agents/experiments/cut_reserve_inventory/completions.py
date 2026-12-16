from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
source = ROOT/"data/corpus.json"
fitted = HERE/"result.json"
rows = [r[1:] for r in json.loads(source.read_bytes())["full"].values()]
seen = {x for row in rows for x in row[:14]}
unseen = sorted(set(range(83))-seen)
results = json.loads(fitted.read_bytes())["results"]


def precompute(k,shift,key):
    reset,classes = key
    states = []
    for row in rows:
        deck = reset.copy()
        for eye in row[:14]:
            head = deck.index(eye)
            assert head<k and eye in seen
            deck = deck[-shift:]+deck[:-shift]
            if classes[head]:
                deck[k:] = reversed(deck[k:])
        states.append(deck)
    return states


def score(states,k,shift,classes,inverse):
    total = 0
    for row,deck in zip(rows,states):
        for eye in row[14:]:
            head = deck.index(inverse[eye])
            if head>=k:
                break
            total += 1
            deck = deck[-shift:]+deck[:-shift]
            if classes[head]:
                deck[k:] = reversed(deck[k:])
    return total


keys = []
identity = list(range(83))
for params,case in results.items():
    if "key" in case:
        k,s = map(int,params.split(","))
        classes = case["key"][1]
        states = precompute(k,s,case["key"])
        assert score(states,k,s,classes,identity)==sum(case["frozen_lengths"].values())-126
        keys.append((states,k,s,classes))
assert len(keys)==260
observed = max(score(*key,identity) for key in keys)
rng = Random(557128)
maxima = []
for _ in range(128):
    permuted = rng.sample(unseen,len(unseen))
    inverse = identity.copy()
    for x,y in zip(unseen,permuted):
        inverse[x] = y
    maxima.append(max(score(*key,inverse) for key in keys))
counts = Counter(maxima)
print("Observed",observed,"unused labels",len(unseen),"maxima",dict(sorted(counts.items())))
print("Random maxima >= observed:",sum(n>=observed for n in maxima))
paths = (source,fitted,HERE/"COMPLETION_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"completion_result.json").write_text(json.dumps(dict(observed=observed,
    maxima=maxima,counts=counts,unseen=unseen,hashes=hashes),indent=2)+"\n")
