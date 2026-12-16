import json
from collections import defaultdict

from run import CORPUS, HERE, POLICY, TOTAL, base, inspect, literal_data, map_bits, q, read, selector, sha


def test(groups,bits):
    numbered = [([i],ts) for i,ts in enumerate(groups)]
    bad,active = inspect(numbered,bits)
    if bad:
        return dict(valid=False,reason="component",certificate=bad[0])
    resolved = bits.copy()
    for ids,edges in active:
        for var,bit in map_bits(dict(edges)):
            if resolved.setdefault(var,bit)!=bit:
                return dict(valid=False,reason="shared_bit",groups=ids,var=var)
    for rule in base({tuple(triple) for group in groups for triple in group},None):
        assert any(resolved[abs(lit)]==(lit>0) for lit in rule)
    return dict(valid=True,resolved=sorted(k for k,v in resolved.items() if v))


def assignments(cells,pin):
    by_flag = defaultdict(list)
    bits = {}
    for cell,(a,b,c) in cells.items():
        k = selector(a,b,c)
        by_flag[k].append(cell)
        bits[k] = a==c
    bits[q(25,45)] = pin
    start = [cell for cell,t in cells.items() if bits[selector(*t)]!=(t[0]==t[2])]
    assert len(start)==2*pin
    yield start,bits
    for flag,positions in sorted(by_flag.items()):
        if flag!=q(25,45) and len(positions)==1:
            extra = bits.copy()
            extra[flag] = not extra[flag]
            yield [*start,*positions],extra


def main():
    prior = HERE/"result.json"
    earlier = read(prior)
    for trial,planted in zip(earlier["cases"][:2],earlier["controls"],strict=True):
        true = set(planted["mode"])
        bits = {i:i in true for i in range(1,TOTAL+1)}
        assert test(trial["groups"],bits)["valid"]
    cells = literal_data(read(CORPUS)["full"])
    results = []
    for case in earlier["cases"][-2:]:
        pin = case["pin"]
        assert pin is not None
        gs = case["groups"]
        survivors = []
        empty = None
        count = 0
        for skips,bits in assignments(cells,pin):
            checked = test(gs,bits)
            if count==0:
                empty = dict(skips=skips,**checked)
            if checked["valid"]:
                survivors.append(dict(skips=skips,**checked))
            count += 1
        assert survivors
        archived = set(case["model"])
        saved = [p for p,t in cells.items() if ((selector(*t) in archived)!=(t[0]==t[2]))]
        assert any(set(saved)==set(x["skips"]) for x in survivors)
        minimum = min(len(x["skips"]) for x in survivors)
        print(case["tag"],count,minimum,len(survivors),[row["skips"] for row in survivors[:5]],flush=True)
        results.append(dict(name=case["tag"],pin=pin,checked=count,minimum=minimum,
                            baseline=empty,survivors=survivors))
    paths = (prior,CORPUS,POLICY,HERE/"minima.py",HERE/"MINIMA_PLAN.md")
    (HERE/"minima.json").write_text(json.dumps(dict(cases=results,hashes={p.name:sha(p) for p in paths}),
                                                  separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
