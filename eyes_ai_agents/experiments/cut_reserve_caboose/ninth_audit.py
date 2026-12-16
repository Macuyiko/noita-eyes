from hashlib import sha256
import ast
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
first,repair = [json.loads((here/file).read_bytes())
                for file in ("ninth_result.json","ninth_repair_result.json")]
for record in (first,repair):
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
rows = [raw["W1"][25:98],raw["E2"][25:106]]
prior = json.loads((here/"dense_propagated_result.json").read_bytes())["results"]


for gap,case in first["results"].items():
    old = {tuple(x&((1<<n)-1) for x,n in zip(w["bits"],(57,60)))
           for w in prior[gap]["case"]["wins"]}
    fixed = []
    feasible_matching = 0
    for seed,state in case["cases"].items():
        if "bridge" not in state:
            continue
        seed = ast.literal_eval(seed)
        assert any(seed[0]==a|(1<<12) and seed[1]==b and not a>>12&1 for a,b in old)
        initial = {int(k):v for k,v in state["initial"].items()}
        observed = []
        domains = {}
        for p,(row,word,bridge,start) in enumerate(zip(rows,seed,state["bridge"],(15,20))):
            positions = initial.copy()
            deck = list(range(83))
            heads = []
            for t,eye in enumerate(row):
                h = positions[eye]
                assert h<39
                heads.append(h)
                live = set(deck[:39])
                if t>=start:
                    for d in (t-start,t-start-(30 if p==0 else 35)):
                        if 0<=d<7:
                            live.intersection_update((deck[state["heads"][str(d)]],))
                domains[eye] = domains.get(eye,live)&live
                flip = ((bridge>>t)&1) if t<start else ((word>>(t-start))&1)
                deck = deck[-39:]+deck[:-39]
                if flip:
                    deck[39:] = deck[39:][::-1]
                for card,pos in positions.items():
                    cut = (pos+39)%83
                    positions[card] = 121-cut if flip and cut>=39 else cut
            observed.append(heads)
        w,e = observed
        assert all(w[15+d]==w[45+d]==e[20+d]==e[55+d]==state["heads"][str(d)] for d in range(7))
        fixed.append(len(initial)-len(set(initial.values())))
        matched = {}

        def assign(eye,seen):
            for slot in domains[eye]-seen:
                seen.add(slot)
                if slot not in matched or assign(matched[slot],seen):
                    matched[slot] = eye
                    return True
            return False

        feasible_matching += all(assign(eye,set()) for eye in sorted(domains,key=lambda e:len(domains[e])))
    assert len(fixed)==4
    exact = {tuple(x["seed"]) for x in case["exact"]}
    assert all(x["case"]["status"]=="INFEASIBLE" for x in case["exact"])
    for trials in repair["results"][gap].values():
        assert {tuple(x["seed"]) for x in trials}==exact
        assert all(x["case"]["status"]=="INFEASIBLE" for x in trials)
    print(gap,"verified relaxed slot collisions",fixed,"injective completion",feasible_matching,
          "exact variants",len(exact),"repair trials",sum(map(len,repair["results"][gap].values())))
