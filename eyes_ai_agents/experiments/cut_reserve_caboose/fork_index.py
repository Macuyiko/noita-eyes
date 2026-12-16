from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K = 83,39
CAP = 5
STARTS = (15,20)
source = ROOT/"data/corpus.json"
parent = HERE/"dense_propagated_result.json"
check = HERE/"fork_all_seed_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = (tuple(raw["W1"][25:98]),tuple(raw["E2"][25:106]))


def bits(mask):
    while mask:
        bit = mask&-mask
        mask ^= bit
        yield bit.bit_length()-1


@lru_cache(maxsize=12)
def build(panel,schedule):
    row = rows[panel]
    start = STARTS[panel]
    selected = {t for i in range(7) for t in ((15+i,45+i) if panel==0 else (20+i,55+i))}
    output = []
    for count in range(CAP+1):
        for flips in combinations(range(start),count):
            bridge = sum(1<<t for t in flips)
            word = (schedule<<start)|bridge
            deck = list(range(N))
            masks,heads = {},{}
            for t,eye in enumerate(row):
                live = deck[:K]
                mask = sum(1<<i for i in live)
                masks[eye] = masks.get(eye,mask)&mask
                if not masks[eye]:
                    break
                if t in selected:
                    heads[t] = live
                deck = deck[-K:]+deck[:-K]
                if word>>t&1:
                    deck[K:] = deck[K:][::-1]
            else:
                output.append((bridge,count,masks,heads))
    return output


def indexed(seed):
    left,right = (build(p,s) for p,s in enumerate(seed))
    eyes = sorted(set(rows[0])&set(rows[1]))
    index = {eye:[0]*N for eye in eyes}
    for j,(_,_,domains,_) in enumerate(right):
        member = 1<<j
        for eye in eyes:
            slots = index[eye]
            for slot in bits(domains[eye]):
                slots[slot] |= member
    order = sorted(eyes,key=lambda eye:sum(v.bit_count() for v in index[eye]))

    @lru_cache(maxsize=200_000)
    def supports(eye,mask):
        out = 0
        for p in bits(mask):
            out |= index[eye][p]
        return out

    common = Counter()
    rejected = {n:Counter() for n in range(CAP+1)}
    survivors = []
    all_right = (1<<len(right))-1
    for a,count_a,ad,ah in left:
        possible = all_right
        for eye in order:
            possible &= supports(eye,ad[eye])
            if not possible:
                break
        for j in bits(possible):
            b,count_b,bd,bh = right[j]
            level = max(count_a,count_b)
            common[level] += 1
            for d in range(7):
                heads = (1<<K)-1
                for p,t in ((0,15+d),(0,45+d),(1,20+d),(1,55+d)):
                    eye = rows[p][t]
                    domain = ad.get(eye,(1<<N)-1)&bd.get(eye,(1<<N)-1)
                    layout = (ah if p==0 else bh)[t]
                    heads &= sum(1<<h for h,slot in enumerate(layout) if domain>>slot&1)
                    if not heads:
                        break
                if not heads:
                    rejected[level][d] += 1
                    break
            else:
                survivors.append((a,b,count_a,count_b))
    result = {}
    for cap in (3,4,5):
        ready = [s for s in survivors if max(s[2:])<=cap]
        shared = sum(common[n] for n in range(cap+1))
        failures = sum((rejected[n] for n in range(cap+1)),Counter())
        assert shared==sum(failures.values())+len(ready)
        result[cap] = dict(shared=shared,eliminated=failures,survivors=ready,
                           local=[sum(entry[1]<=cap for entry in panel) for panel in (left,right)])
    return result


if __name__=="__main__":
    prior = json.loads(check.read_bytes())["results"]
    records = json.loads(parent.read_bytes())["results"]
    seeds = {tuple(b&((1<<n)-1) for b,n in zip(w["bits"],(57,60)))
             for case in records.values() for w in case["case"]["wins"]}
    assert len(seeds)==12
    results = {}
    paths = (source,parent,check,HERE/"FORK_INDEX_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    for seed in sorted(seeds):
        result = indexed(seed)
        old = prior[str(seed)]
        assert result[3]["shared"]==old["shared"] and result[3]["eliminated"]=={
            int(k):v for k,v in old["eliminated"].items()}
        assert not result[3]["survivors"]
        results[str(seed)] = result
        print(seed,[(n,c["shared"],len(c["survivors"])) for n,c in result.items()],flush=True)
        (HERE/"fork_index_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                              indent=2)+"\n")
