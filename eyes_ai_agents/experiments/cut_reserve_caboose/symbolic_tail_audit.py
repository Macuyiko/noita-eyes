from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
names = ("symbolic_tail_result","tail_boundary_result","tail_core_result")
complete,boundary,cores = records = [json.loads((here/(name+".json")).read_bytes()) for name in names]
for record in records:
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
tails = [raw["W1"][40:],raw["E2"][45:]]
prior = json.loads((here/"dense_propagated_result.json").read_bytes())["results"]


def replay(row,deck,classes):
    deck = deck.copy()
    heads,bits = [],0
    for t,eye in enumerate(row):
        head = deck.index(eye)
        if head>=39:
            break
        heads.append(head)
        for _ in range(39):
            deck.insert(0,deck.pop())
        if classes[head]:
            bits |= 1<<t
            deck[39:] = deck[39:][::-1]
    return heads,bits


verified = 0
for gap,record in boundary["results"].items():
    inventory = {tuple(w["bits"]) for w in prior[gap]["case"]["wins"]}
    entire = complete["results"][gap]["tried"]
    assert inventory=={tuple(item["seed"]) for item in entire}
    assert all(item["case"]["status"]=="INFEASIBLE" for item in entire)
    assert record["bounds"]["full_W1"]=={"last":[63,65],"next":[63,66]}
    core = cores["results"][gap]
    assert core["checks"][",".join(map(str,core["core"]))]["status"]=="UNSAT"
    for case in record["cases"]:
        if case["status"]=="UNSAT":
            assert inventory=={tuple(item["seed"]) for item in case["tried"]}
            assert all(item["status"]=="INFEASIBLE" for item in case["tried"])
        for item in case["tried"]:
            if "witness" not in item:
                continue
            witness = item["witness"]
            decks,classes = witness["key"]
            assert sha256(bytes(sum(decks,[])+classes)).hexdigest()==witness["key_hash"]
            assert all(sorted(deck)==list(range(83)) for deck in decks)
            decoded = [replay(row,deck,classes) for row,deck in zip(tails,decks)]
            for (heads,bits),n,expected,seed,m in zip(decoded,case["lengths"],witness["bits"],
                                                      item["seed"],(58,61)):
                assert len(heads)>=n
                assert bits&((1<<n)-1)==expected
                assert bits&((1<<m)-1)==seed
            assert [h[:n] for (h,_),n in zip(decoded,case["lengths"])]==witness["heads"]
            assert [len(h) for h,_ in decoded]==witness["frozen_lengths"]
            if case["aligned"]:
                w,e = [h for h,_ in decoded]
                for d in range(24):
                    j = d+2*(d>=int(gap))
                    assert w[j]==w[30+j]==e[d]==e[35+d]
            verified += 1
print("PASS:",verified,"literal physical keys and complete seed inventories")
