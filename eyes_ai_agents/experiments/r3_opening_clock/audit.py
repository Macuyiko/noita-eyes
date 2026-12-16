"""Independently check match tallies and verify every clock horizon certificate."""

import hashlib
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GROUPS = (("E1","W1","E2"),("W2","E3","W3"),("E4","W4","E5"))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check_matches(rows,report):
    begin,stop = report["interval"]
    items = []
    expectation = 0
    for ci,cj in combinations(range(3),2):
        for a,b in product(GROUPS[ci],GROUPS[cj]):
            fork = 1
            while rows[a][fork] == rows[b][fork]:
                fork += 1
            start = max(fork,begin)
            x,y = rows[a][start:stop],rows[b][start:stop]
            overlaps = Counter(x)
            expectation += sum(overlaps[c] for c in y)/len(y)
            items.append(((ci,cj),[a,b],x,y,start,fork))
    phases = []
    for i,j in product(range(stop-begin),repeat=2):
        state = [0,i,j]
        total = 0
        for (a,b),_,left,right,_,_ in items:
            k = (state[b]-state[a])%len(right)
            shifted = right[k:]+right[:k]
            total += sum(x == y for x,y in zip(left,shifted,strict=True))
        phases.append(total)
    assert phases == report["phases"]
    assert abs(expectation-report["uniform_pair_expectation"]) < 1e-10
    for (_,names,x,y,start,fork),item in zip(items,report["pairs"],strict=True):
        assert names == item["panels"] and fork == item["fork"] and start == item["start"]
        assert [start+i for i,(a,b) in enumerate(zip(x,y)) if a == b] == item["matched"]
        expected = [sum(a == b for a,b in zip(x,y[i:]+y[:i])) for i in range(len(y))]
        assert expected == item["circular_counts"]
    assert report["opportunities"] == sum(len(x) for _,_,x,*_ in items)
    return len(phases),len(items)


def check_boundary(rows,k,stride,result):
    stop = result["stop"]
    deck = result["previous"]
    assert 1 < stop <= min(map(len,rows))
    assigned = [x for x in deck if x >= 0]
    assert len(assigned) == len(set(assigned))
    start = {c:i for i,c in enumerate(deck) if c >= 0}
    order = list(range(83))
    domains = {c:set(order) for c in range(83)}
    for i in range(1,stop+1 if result["hall"] else stop):
        allowed = set(order[1:k])
        for row in rows:
            c = row[i]
            domains[c] &= allowed
            if i < stop:
                assert start[c] in allowed
        order = order[stride:]+order[:stride]
    if result["hall"]:
        cards,slots = result["hall"]
        assert set(slots) == set.union(*(domains[c] for c in cards))
        assert len(set(cards)) > len(set(slots))
    else:
        assert stop == min(map(len,rows))


def main():
    raw = (HERE/"result.json").read_bytes()
    result = json.loads(raw)
    for name,h in result["hashes"].items():
        assert digest((ROOT/name).read_bytes()) == h
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = corpus["full"]
    assert sum(len(row) for row in rows.values()) == 1036
    checked = [check_matches(rows,r) for r in result["comparisons"]]
    scope = {"joint":corpus["names"]} | {f"group-{j}":g for j,g in enumerate(GROUPS,1)}
    boundaries = 0
    for size,families in result["clock"].items():
        k = int(size)
        expected = [s for s in range(1,83) if not (set(range(1,k)) & {(h+s)%83 for h in range(k)})]
        for name,grid in families.items():
            assert list(map(int,grid)) == expected
            for stride,value in grid.items():
                check_boundary([rows[name] for name in scope[name]],k,int(stride),value)
                boundaries += 1
    for control in result["controls"]:
        root = control["chart"]
        s,k = control["stride"],control["width"]
        for row in control["rows"]:
            d = root.copy()
            for c in row[1:]:
                assert c in d[1:k]
                d = d[s:]+d[:s]
        check_boundary(control["rows"],k,s,control["positive"])
        check_boundary(control["altered"],k,s,control["negative"])
        boundaries += 2
    receipt = dict(status="PASS",result_sha256=digest(raw),code_sha256=digest(Path(__file__).read_bytes()),
                   phase_assignments=sum(a for a,b in checked),cross_pair_slices=sum(b for a,b in checked),
                   verified_clock_boundaries=boundaries)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt)


if __name__ == "__main__":
    main()
