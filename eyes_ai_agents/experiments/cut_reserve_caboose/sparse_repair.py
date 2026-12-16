from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

import common_reset as engine
from fork_index import HERE,ROOT,N,K,build,bits,rows
from symbolic_tails import ties

source = ROOT/"data/corpus.json"
parent = HERE/"dense_propagated_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
tails = [raw["W1"][25:],raw["E2"][25:]]
all_seeds = {}
for gap,case in json.loads(parent.read_bytes())["results"].items():
    for w in case["case"]["wins"]:
        variant = tuple(w["bits"])
        key = tuple(b&((1<<n)-1) for b,n in zip(variant,(57,60)))
        all_seeds.setdefault(key,set()).add((int(gap),variant))
assert len(all_seeds)==12


def match(seed):
    left,right = [build(p,s) for p,s in enumerate(seed)]
    labels = sorted(set(rows[0])&set(rows[1]))
    index = {eye:[0]*N for eye in labels}
    for j,(_,_,domain,_) in enumerate(right):
        for eye in labels:
            for slot in bits(domain[eye]):
                index[eye][slot] |= 1<<j
    labels.sort(key=lambda eye:sum(x.bit_count() for x in index[eye]))
    cache = {}
    result = {4:[],6:[]}
    checked = 0
    for a,_,ad,ah in left:
        candidates = (1<<len(right))-1
        for eye in labels:
            key = (eye,ad[eye])
            if key not in cache:
                support = 0
                for slot in bits(ad[eye]):
                    support |= index[eye][slot]
                cache[key] = support
            candidates &= cache[key]
            if not candidates:
                break
        for j in bits(candidates):
            b,_,bd,bh = right[j]
            checked += 1
            failures = []
            for d in range(7):
                h = (1<<K)-1
                for p,t in ((0,15+d),(0,45+d),(1,20+d),(1,55+d)):
                    eye = rows[p][t]
                    domain = ad.get(eye,(1<<N)-1)&bd.get(eye,(1<<N)-1)
                    layout = (ah if p==0 else bh)[t]
                    h &= sum(1<<i for i,s in enumerate(layout) if domain>>s&1)
                    if not h:
                        break
                if not h:
                    failures.append(d)
                    if len(failures)>1 or d not in (4,6):
                        break
            if len(failures)==1 and failures[0] in result:
                result[failures[0]].append((a,b))
            else:
                assert failures
    return dict(checked=checked,survivors=result)


screen = {}
for seed in sorted(all_seeds):
    found = match(seed)
    screen[str(seed)] = found
    print(seed,found["checked"],{n:len(rows) for n,rows in found["survivors"].items()},flush=True)

exact = {}
for gap in (11,12):
    for early in (4,6):
        for late in (16,21):
            engine.ties = lambda g:[tuple((p,t+(15,20)[p]) for p,t in group)
                                    for i,group in enumerate(ties(g)) if i not in (early,late)]
            schedules = sorted({((v[0]<<15)|a,(v[1]<<20)|b)
                          for seed,variants in all_seeds.items() for g,v in variants if g==gap
                          for a,b in screen[str(seed)]["survivors"][early]})
            trials = []
            for words in schedules[:20]:
                case = engine.solve(tails,words,gap,-1,(),(0,0),(73,81))
                trials.append(dict(words=words,case=case))
                if "key" in case:
                    break
            exact[f"{gap},{early},{late}"] = dict(candidates=len(schedules),trials=trials)
            print(gap,early,late,len(schedules),
                  dict(Counter(t["case"]["status"] for t in trials)),flush=True)
paths = (source,parent,HERE/"fork_index.py",HERE/"common_reset.py",HERE/"symbolic_tails.py",
         HERE/"SPARSE_REPAIR_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"sparse_repair_result.json").write_text(json.dumps(dict(screen=screen,exact=exact,
                                                              hashes=hashes),indent=2)+"\n")
