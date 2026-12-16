from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
source = ROOT/"data/corpus.json"
prior = HERE/"sparse_repair_result.json"
inventory = HERE/"dense_propagated_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = [raw["W1"][25:98],raw["E2"][25:106]]
screen = json.loads(prior.read_bytes())["screen"]
all_cards = (1<<83)-1


@lru_cache(maxsize=8192)
def layout(panel,word):
    deck = list(range(83))
    masks = {}
    frames = []
    for t,eye in enumerate(rows[panel]):
        frames.append(tuple(1<<slot for slot in deck[:39]))
        live = sum(frames[-1])
        masks[eye] = masks.get(eye,live)&live
        deck = deck[-39:]+deck[:-39]
        if word>>t&1:
            deck[39:] = deck[39:][::-1]
    return masks,frames


def contradiction(words,gap,omitted):
    left,right = [layout(p,word) for p,word in enumerate(words)]
    masks = {eye:left[0].get(eye,all_cards)&right[0].get(eye,all_cards)
             for eye in left[0].keys()|right[0].keys()}
    assert all(masks.values())
    constraints = []
    for d in range(24):
        if d in omitted:
            continue
        j = d+2*(d>=gap)
        cells = ((0,15+j),(0,45+j),(1,20+d),(1,55+d))
        constraints.append((d,[(rows[p][t],(left,right)[p][1][t]) for p,t in cells]))
    while True:
        changed = False
        for d,cells in constraints:
            possible = [h for h in range(39) if all(masks[eye]&frame[h] for eye,frame in cells)]
            if not possible:
                return d
            for eye,frame in cells:
                after = masks[eye]&sum(frame[h] for h in possible)
                if not after:
                    return d
                if after!=masks[eye]:
                    changed = True
                    masks[eye] = after
        if not changed:
            return None


results = {}
for name,record in json.loads(inventory.read_bytes())["results"].items():
    gap = int(name)
    retained = {tuple(b&((1<<n)-1) for b,n in zip(win["bits"],(57,60)))
                for win in record["case"]["wins"]}
    for early in (4,6):
        words = sorted({((w<<15)|a,(e<<20)|b) for w,e in retained
                        for a,b in screen[str((w,e))]["survivors"][str(early)]})
        for late in (16,21):
            failed = Counter()
            survivors = []
            for pair in words:
                d = contradiction(pair,gap,(early,late))
                if d is None:
                    survivors.append(pair)
                else:
                    failed[d] += 1
            result = dict(tested=len(words),failed=failed,survivors=survivors)
            results[f"{gap},{early},{late}"] = result
            print(gap,early,late,len(words),len(survivors),flush=True)
paths = (source,prior,inventory,HERE/"FULL_REPAIR_DOMAIN_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"full_repair_domain_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                               indent=2)+"\n")
