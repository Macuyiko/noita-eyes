import json
import random
from pool import actualize,build
from run import CORPUS,HERE,deck_word,digest,read,sha,solver


def test(name,body,capacities,known=None):
    model,types,arcs = build(body,known=known)
    n = len(body)
    for slot,cap in enumerate(capacities):
        model.add(sum(row[n,slot+1] for row in arcs if (n,slot+1) in row)<=cap)
    verdict,sat = solver(model,name,10 if known else 20,1 if known else 16)
    if verdict["status"] in ("OPTIMAL","FEASIBLE"):
        recovered = actualize(body,types,arcs,sat,None)
        word = recovered["word"]
        first = recovered["third"]
        used = sorted(set(word)-{0})
        unused = []
        for slot,cap in enumerate(capacities):
            needed = sum(first[u]==slot for u in used)
            assert needed<=cap
            unused.extend([slot]*(cap-needed))
        chart = [0]+[first[u] for u in used]+unused
        assert [chart[1:].count(i) for i in range(3)]==capacities
        recovered["third"] = chart
        recovered["key_sha256"] = digest(recovered["deck"]+chart)
        assert deck_word(recovered["deck"],word,chart)==body
        verdict.update(recovered)
    print(name,verdict["status"],round(verdict["seconds"],2),flush=True)
    return verdict


def main():
    ref = HERE/"pool.json"
    template = read(ref)["unrestricted"]
    assert "word" in template
    shape = template["third"]
    capacities = [shape[1:].count(i) for i in range(3)]
    deck = template["deck"]
    rows = read(CORPUS)["full"]
    rng = random.Random(977550)
    word = rng.choices(range(41),k=max(map(len,rows.values()))-3)
    body = deck_word(deck,word,shape)
    source = dict(word=word,body=body,deck=deck,third=shape)
    pin = test("pool_cross_pin",body,capacities,(word,shape,0))
    assert "word" in pin
    blind = test("pool_cross_blind",body,capacities)
    cases = {}
    if "word" in blind:
        for name,row in rows.items():
            if name=="W3":
                assert deck_word(deck,template["word"],shape)==row[3:]
                cases[name] = template
                continue
            cases[name] = test("pool_cross_"+name,row[3:],capacities)
    refs = (ref,CORPUS,HERE/"POOL_CROSS_PLAN.md",HERE/"pool_cross.py")
    (HERE/"pool_cross.json").write_text(json.dumps(dict(capacities=capacities,source=source,
        pin=pin,blind=blind,cases=cases,hashes={p.name:sha(p) for p in refs}),separators=(",",":")),
        encoding="utf-8")


if __name__=="__main__":
    main()
