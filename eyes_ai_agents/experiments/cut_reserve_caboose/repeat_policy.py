from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import common_reset as engine
import unrestricted_bridge as plant
from fork_index import HERE,ROOT,N,K,build,bits,rows

EARLY = (0,1,2,4,5)
RETAINED = (0,1,2,4,5,7,8,10,12,17)
GAPS = list(product((11,12),repeat=2))
START = (15,20)
WIDTHS = (73,81)
engine.TIME = 4


def groups(gaps,offsets=RETAINED):
    a,b = gaps
    return [(d,((0,15+d+2*(d>=a)),(0,45+d+2*(d>=b)),(1,20+d),(1,55+d)))
            for d in offsets]


def compatible(ad,bd,ah,bh,group):
    full = (1<<N)-1
    heads = (1<<K)-1
    for p,t in group:
        eye = rows[p][t]
        common = ad.get(eye,full)&bd.get(eye,full)
        heads &= sum(1<<h for h,slot in enumerate((ah,bh)[p][t]) if common>>slot&1)
        if not heads:
            break
    return heads


def indexed(seed):
    left,right = [build(p,s) for p,s in enumerate(seed)]
    labels = sorted(set(rows[0])&set(rows[1]))
    index = {eye:[0]*N for eye in labels}
    for j,(_,_,dom,_) in enumerate(right):
        for eye in labels:
            for pos in bits(dom[eye]):
                index[eye][pos] |= 1<<j
    labels.sort(key=lambda eye:sum(v.bit_count() for v in index[eye]))

    @lru_cache(maxsize=100_000)
    def lookup(eye,mask):
        allowed = 0
        for slot in bits(mask):
            allowed |= index[eye][slot]
        return allowed

    early = groups((11,11),EARLY)
    for a,_,ad,ah in left:
        allowed = (1<<len(right))-1
        for eye in labels:
            allowed &= lookup(eye,ad[eye])
            if not allowed:
                break
        for j in bits(allowed):
            b,_,bd,bh = right[j]
            if all(compatible(ad,bd,ah,bh,g) for _,g in early):
                yield a,b


@lru_cache(maxsize=2048)
def frames(panel,word):
    deck = list(range(N))
    positions,masks = [],{}
    for t,eye in enumerate(rows[panel]):
        view = tuple(1<<s for s in deck[:K])
        positions.append(view)
        live = sum(view)
        masks[eye] = masks.get(eye,live)&live
        deck = deck[-K:]+deck[:-K]
        if word>>t&1:
            deck[K:] = deck[K:][::-1]
    return positions,masks


def tied_domains(words,gaps):
    l,r = [frames(p,w) for p,w in enumerate(words)]
    full = (1<<N)-1
    domains = {e:l[1].get(e,full)&r[1].get(e,full) for e in l[1].keys()|r[1].keys()}
    assert all(domains.values())
    relations = [(d,[(rows[p][t],(l,r)[p][0][t]) for p,t in group])
                 for d,group in groups(gaps)]
    while True:
        changed = False
        for d,cells in relations:
            heads = [h for h in range(K) if all(domains[eye]&view[h] for eye,view in cells)]
            if not heads:
                return d
            for eye,view in cells:
                allowed = domains[eye]&sum(view[h] for h in heads)
                if not allowed:
                    return d
                if allowed!=domains[eye]:
                    domains[eye] = allowed
                    changed = True
        if not changed:
            return None


def backwards(prefix,deck,classes):
    active = {tuple(deck)}
    for n,eye in enumerate(reversed(prefix)):
        next_decks = set()
        for layout in active:
            for bit in (0,1):
                cut = layout[:K]+layout[K:][::-1] if bit else layout
                before = cut[K:]+cut[:K]
                h = before.index(eye)
                if h<K and classes[h]==bit:
                    next_decks.add(before)
        if not next_decks:
            return n
        active = next_decks
    return len(prefix)


source = ROOT/"data/corpus.json"
prior = HERE/"dense_propagated_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
tails = [raw["W1"][25:],raw["E2"][25:]]
fixture,seed,bridge,digest = plant.fixture()
known = [(w<<n)|b for w,b,n in zip(seed,bridge,START)]
engine.ties = lambda gap:[g for _,g in groups((11,11))]
control = engine.solve(fixture,known,11,-1,(),(0,0),tuple(map(len,fixture)))
assert "key" in control
print("Control passed",flush=True)
seeds = {}
for record in json.loads(prior.read_bytes())["results"].values():
    for win in record["case"]["wins"]:
        variant = tuple(win["bits"])
        seed = tuple(b&((1<<n)-1) for b,n in zip(variant,(57,60)))
        seeds.setdefault(seed,set()).add(variant)
assert len(seeds)==12
screen = {}
candidates = {g:set() for g in GAPS}
for seed,variants in sorted(seeds.items()):
    summaries = {g:Counter() for g in GAPS}
    for a,b in indexed(seed):
        words = ((seed[0]<<15)|a,(seed[1]<<20)|b)
        for g in GAPS:
            failed = tied_domains(words,g)
            summaries[g]["pass" if failed is None else str(failed)] += 1
            if failed is None:
                candidates[g].update(((w<<15)|a,(e<<20)|b) for w,e in variants)
    screen[str(seed)] = {str(g):r for g,r in summaries.items()}
    print(seed,[(g,sum(c.values()),c["pass"]) for g,c in summaries.items()],flush=True)
exact = {}
assert all(groups(g)==groups(GAPS[0]) and words==candidates[GAPS[0]]
           for g,words in candidates.items())
for g in GAPS[:1]:
    words = candidates[g]
    engine.ties = lambda _: [group for _,group in groups(g)]
    tested = []
    for word in sorted(words):
        case = engine.solve(tails,word,11,-1,(),(0,0),WIDTHS)
        if "key" in case:
            deck,classes = case["key"]
            case["frozen_backward"] = backwards(raw["W1"][1:25],deck,classes)
        tested.append(dict(words=word,case=case))
        if "key" in case:
            break
    exact[str(g)] = dict(candidates=len(words),trials=tested)
    print(g,len(words),dict(Counter(t["case"]["status"] for t in tested)),flush=True)
paths = (source,prior,HERE/"REPEAT_POLICY_PLAN.md",HERE/"REPEAT_EXHAUST_PLAN.md",HERE/"fork_index.py",
         HERE/"common_reset.py",HERE/"unrestricted_bridge.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"repeat_policy_result.json").write_text(json.dumps(dict(screen=screen,exact=exact,
    control=control,plant_hash=digest,hashes=hashes),indent=2)+"\n")
