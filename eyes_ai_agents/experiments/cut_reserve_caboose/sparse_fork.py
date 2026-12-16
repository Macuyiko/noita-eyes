from collections import Counter
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path
from random import Random

import common_reset as engine
from common_reset import HERE,ROOT,N,K,SHIFT,FIT

BRIDGE = (15,20)
original = engine.ties
engine.ties = lambda gap:[tuple((p,t+BRIDGE[p]) for p,t in g) for g in original(gap)]


def options(row,word):
    layout = list(range(N))
    masks = {}
    for t,eye in enumerate(row):
        live = sum(1<<s for s in layout[:K])
        masks[eye] = masks.get(eye,live)&live
        if not masks[eye]:
            return None
        layout = layout[-SHIFT:]+layout[:-SHIFT]
        if word>>t&1:
            layout[K:] = layout[K:][::-1]
    return masks


def assigned(masks):
    owner = {}

    def place(eye,visited):
        mask = masks[eye]
        while mask:
            b = mask&-mask
            mask ^= b
            if b in visited:
                continue
            visited.add(b)
            if b not in owner or place(owner[b],visited):
                owner[b] = eye
                return True
        return False
    return all(place(eye,set()) for eye in sorted(masks,key=lambda c:masks[c].bit_count()))


def candidate_words(rows,seed):
    cases = []
    for row,b,n,w in zip(rows,BRIDGE,FIT,seed):
        remaining = []
        for count in range(3):
            for positions in combinations(range(b),count):
                word = (w<<b)|sum(1<<t for t in positions)
                masks = options(row[:b+n],word)
                if masks:
                    remaining.append((word,masks))
        cases.append(remaining)
    return cases


def fits(rows,seed,gap,offset,blocks):
    options0,options1 = candidate_words(rows,seed)
    counts = Counter(per_panel_pair=len(options0)*len(options1))
    out = dict(local=[len(options0),len(options1)],counts=counts,solves=[])
    for (word0,m0),(word1,m1) in product(options0,options1):
        shared = m0|m1
        for eye in m0.keys()&m1.keys():
            shared[eye] = m0[eye]&m1[eye]
        if not all(shared.values()):
            continue
        counts["domains"] += 1
        if not assigned(shared):
            continue
        counts["matching"] += 1
        case = engine.solve(rows,[word0,word1],gap,offset,blocks,
                            (0,0),tuple(b+n for b,n in zip(BRIDGE,FIT)))
        out["solves"].append(dict(words=[word0,word1],case=case))
        counts[case["status"]] += 1
        if "key" in case:
            break
    return out


def plant():
    rng = Random(57002)
    deck = rng.sample(range(N),N)
    flags = [0]*(K-1)+[1]
    word = rng.choices(range(K-1),k=24)
    modified = word.copy()
    modified[16] = (modified[16]+1)%(K-1)
    a,b = [s[:11]+rng.choices(range(K-1),k=2)+s[11:] for s in (modified,word)]
    w = [0,K-1]+rng.choices(range(K-1),k=13)+a+rng.choices(range(K-1),k=4)+b
    e = [1,K-1]+rng.choices(range(K-1),k=18)+word+rng.choices(range(K-1),k=11)+word
    inputs = [w+rng.choices(range(K-1),k=7),e+rng.choices(range(K-1),k=14)]
    rows,moves = [],[]
    for seq in inputs:
        layout = deck.copy()
        row = []
        bits = 0
        for t,h in enumerate(seq):
            row.append(layout[h])
            layout = layout[-SHIFT:]+layout[:-SHIFT]
            if flags[h]:
                layout[K:] = layout[K:][::-1]
                bits |= 1<<t
        rows.append(row)
        moves.append(bits)
    seed = [word>>b&((1<<n)-1) for word,b,n in zip(moves,BRIDGE,FIT)]
    for per_panel,actual,b,n in zip(candidate_words(rows,seed),moves,BRIDGE,FIT):
        assert actual&((1<<(b+n))-1) in {w for w,_ in per_panel}
    case = engine.solve(rows,moves,11,16,((1,2,3),),(0,0),
                        tuple(b+n for b,n in zip(BRIDGE,FIT)))
    assert "key" in case
    return dict(case=case,generating_hash=sha256(bytes(deck+flags)).hexdigest())


control = plant()
source = ROOT/"data/corpus.json"
prior = HERE/"copy_repair_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = [raw[n][25:] for n in ("W1","E2")]
results = {}
for gap,records in json.loads(prior.read_bytes())["results"].items():
    for record in records:
        if record["status"]!="SAT" or len(record["blocks"])!=1:
            continue
        seed = record["tried"][-1]["seed"]
        case = fits(rows,seed,int(gap),record["offset"],record["blocks"])
        name = f"{gap},{record['offset']},{record['blocks'][0]}"
        results[name] = case
        print(name,case["local"],dict(case["counts"]),flush=True)
paths = (source,prior,HERE/"common_reset.py",HERE/"symbolic_tails.py",
         HERE/"SPARSE_FORK_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"sparse_fork_result.json").write_text(json.dumps(dict(results=results,control=control,
                                                          hashes=hashes),indent=2)+"\n")
