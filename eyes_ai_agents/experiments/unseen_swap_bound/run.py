import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/phase_rule_compare/result.json","experiments/unseen_swap_bound/PLAN.md",
         "experiments/unseen_swap_bound/run.py"]


def fixture():
    origins = set()
    for message in ("H","HH","SH","XSH"):
        deck = list(range(6))
        phase = 0
        seen = set()
        for i,symbol in enumerate(message):
            head,move = {"H":(0,(0,2)),"X":(1,(1,3)),"S":(4+phase,(0,1))}[symbol]
            card = deck[head]
            if i==len(message)-1:
                assert symbol=="H" and card not in seen
                origins.add(card)
            seen.add(card)
            a,b = move
            deck[a],deck[b] = deck[b],deck[a]
            phase ^= 1
            assert card not in [deck[0],deck[1],deck[4+phase]]
    assert origins=={0,1,2,3}


def main():
    fixture()
    corpus,policy,branches = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    covers = {tuple(c["cover"]) for c in branches["cases"]}
    assert len(covers)==4
    results = {}
    for p in policy["policies"]:
        if p["name"] not in ("full139","P4","P4_data"):
            continue
        witnesses = []
        for i,g in enumerate(p["groups"]):
            raw = [(n,t+1) for n,t in g]
            first = [(n,t,rows[n][t]) for n,t in raw if rows[n][t] not in rows[n][1:t]]
            if len({v for _,_,v in first})>=5:
                witnesses.append(dict(group=i,raw=raw,first=first,
                                      fixed_covers=[c for c in sorted(covers)
                                                    if all(("E4",t) not in raw for t in c)]))
        results[p["name"]] = witnesses
        print(p["name"],witnesses)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")


if __name__=="__main__":
    main()
