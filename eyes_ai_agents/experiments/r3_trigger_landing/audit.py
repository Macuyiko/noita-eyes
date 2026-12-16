"""Independently verify graph reachability and fixed landing-slot support."""

import hashlib
import json
import random
import sys
from collections import deque
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
sys.path.insert(0,str(HERE.parent/"r3_reset_segments"))
from audit import inject


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bipartite(choices):
    occupied,match = {},{}
    for c in choices:
        path = {}
        queue = deque([c])
        seen = {c}
        endpoint = None
        while queue and endpoint is None:
            label = queue.popleft()
            for r in choices[label]:
                if r in path:
                    continue
                path[r] = label
                if r not in occupied:
                    endpoint = r
                    break
                k = occupied[r]
                if k not in seen:
                    seen.add(k)
                    queue.append(k)
        if endpoint is None:
            return None
        while endpoint is not None:
            q = path[endpoint]
            occupied[endpoint] = q
            endpoint,match[q] = match.get(q),endpoint
    return occupied


def alternatives(choices,mark,n):
    roots = bipartite(choices)
    if roots is None:
        return set()
    if mark is None:
        return set(range(n))
    # Follow the alternating path forward from every possible forced slot.
    # Cache the destinations of already reached vacated/free positions.
    target = {r for r in range(n) if roots.get(r,mark) == mark}
    inverse = {r:[] for r in range(n)}
    for root,c in roots.items():
        if c != mark:
            for v in choices[c]:
                inverse[v].append(root)
    fresh = list(target)
    while fresh:
        for r in inverse[fresh.pop()]:
            if r not in target:
                target.add(r)
                fresh.append(r)
    return choices[mark]&target


def build(cols,n,k,s,only=None,forced=False,check_frequency=1501):
    initial = set(range(k,n)) if only is None else {only}
    starts = [initial]+[set() for _ in cols]
    stop = set()
    visits = checks = 0
    examined = [0,0,0]

    def viable(choices,mark):
        nonlocal visits,checks
        visits += 1
        if forced and mark is not None:
            return {r for r in choices[mark] if inject(choices | {mark:{r}})}
        accepted = alternatives(choices,mark,n)
        if visits%check_frequency == 0 and mark is not None:
            brute = {r for r in choices[mark] if inject(choices | {mark:{r}})}
            assert accepted == brute
            checks += len(choices[mark])
        return accepted

    length = len(cols)
    for first,places in enumerate(starts):
        if not places:
            continue
        examined[0] += 1
        if first == length:
            stop.update(places)
            break
        old = cols[first-1][0] if first else None
        restrictions = {old:places.copy()} if first else {}
        deck = list(range(n))
        for second in range(first,length):
            col = cols[second]
            if len(col) == 1:
                c = col[0]
                matches = restrictions.get(c,{deck[0]}) & {deck[0]}
                valid = viable(restrictions | {c:matches},old)&places
                if valid:
                    starts[second+1].update(valid)
                    examined[1] += 1
            read = set(deck[1:k])
            for c in col:
                restrictions[c] = restrictions.get(c,read) & read
            if second+1 == length:
                stop.update(viable(restrictions,old)&places)
            elif not inject(restrictions):
                break
            deck = deck[s:]+deck[:s]
            examined[2] += 1
    return dict(slots=sorted(stop),frontier=[sum(1<<r for r in p) for p in starts],
                counts=examined),visits,checks


def panels(rows):
    views = {p:[[c] for c in row] for p,row in rows.items()}
    views["E1-W1"] = [sorted(set(p)) for p in zip(rows["E1"][:49],rows["W1"][:49],strict=True)]
    views["E4-E5"] = [sorted(set(p)) for p in zip(rows["E4"][:43],rows["E5"][:43],strict=True)]
    return views


def tiny():
    own_module = sys.path.pop(0)
    try:
        from run import census,support
    finally:
        sys.path.insert(0,own_module)
    rng = random.Random(116120)
    count = 0
    for _ in range(96):
        n = rng.choice((4,5,6))
        choices = {c:set(rng.sample(range(n),rng.randrange(n+1))) for c in range(rng.randrange(1,n+1))}
        mark = rng.choice(list(choices))
        feasible = {deck.index(mark) for deck in permutations(range(n))
                    if all(deck.index(c) in opts for c,opts in choices.items())}
        assert feasible == alternatives(choices,mark,n)
        got = support({c:sum(1<<r for r in opts) for c,opts in choices.items()},n,mark)
        assert got == sum(1<<r for r in feasible)
        cols = [sorted(rng.sample(range(n),rng.randrange(1,3))) for _ in range(7)]
        small = census(cols,2,2,n)
        expected = [d for d in range(2,n) if build(cols,n,2,2,d,True)[0]["slots"]]
        assert small["slots"] == expected
        count += 1
    return count


def main():
    data = (HERE/"result.json").read_bytes()
    result = json.loads(data)
    for p,h in result["hashes"].items():
        assert sha((ROOT/p).read_bytes()) == h
    text = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = {p:text["full"][p][1:] for p in text["names"]}
    assert sum(map(len,rows.values())) == 1027
    cases = panels(rows)
    examined = 0
    force_checks = 0
    exhaustive = 0
    extra = []
    for k,case in result["target"].items():
        width = int(k)
        assert [int(s) for s in case] == [s for s in range(1,P) if all((h-s)%P >= width for h in range(1,width))]
        for s,family in case.items():
            stride = int(s)
            slots = set(range(width,P))
            for p,r in family["panels"].items():
                replay,a,b = build(cases[p],P,width,stride)
                assert r | {"segments":[]} == replay | {"segments":[]}
                slots &= set(replay["slots"])
                examined += a
                force_checks += b
                exhaustive += 1
            assert sorted(slots) == family["landings"]
            if width == 27 and 29 <= stride <= 35:
                assert sorted(set(range(27,P))-slots) == [2*stride]
                rejected,_,_ = build(cases["E4-E5"],P,27,stride,2*stride,True)
                assert rejected["slots"] == []
                extra.append([stride,2*stride])
        print(k,exhaustive,examined,force_checks,flush=True)
    for i,control in enumerate(result["controls"]):
        prior = json.loads((HERE.parent/f"r3_shape_recovery/{i}.json").read_bytes())
        assert prior["updates"][1][control["landing"]] == 0
        for p,cols in panels(prior["ciphertext"]).items():
            expected = control["projections"][p]
            replay,_,_ = build(cols,P,37,37)
            assert replay == expected
            actual,_,_ = build(cols,P,37,37,control["landing"],True)
            assert actual["slots"] == [control["landing"]]
    small = tiny()
    receipt = dict(status="PASS",result_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                   extra=extra,main_projections=exhaustive,segment_alternatives=examined,
                   independently_forced_slots=force_checks,tiny_checks=small)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__ == "__main__":
    main()
