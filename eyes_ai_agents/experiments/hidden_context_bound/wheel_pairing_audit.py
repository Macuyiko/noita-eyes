import json
from collections import Counter

from decoder import inputs
from run import HERE, SOURCE, digest


def check(rows, ties, r):
    flip = r["flip"]
    parity = {(p, i): row[2:i+1].count(flip) % 2 if i >= 1 else int(row[1] == flip)
              for p, row in rows.items() for i in range(len(row))}

    def form(p, i):
        result = Counter()
        result[rows[p][i-1] + 83*parity[p, i-1]] -= 1
        result[rows[p][i] + 83*parity[p, i]] += 1
        return result

    def add(a, b, factor):
        return {x: v for x in a.keys() | b.keys()
                if (v := (a.get(x, 0) + factor*b.get(x, 0)) % 83)}

    start = []
    mixed = []
    for group in ties:
        halves = [[pos for pos in group if parity[pos[0], pos[1]-1] == bit] for bit in (0, 1)]
        for half in halves:
            start.extend(add(form(*a), form(*b), -1) for a, b in zip(half, half[1:]))
        if all(halves):
            mixed.append(halves)
    start.extend([{flip: 1}, {83 + flip: 1}])
    assert len(start) == r["initial_rows"] and len(mixed) == r["mixed_classes"]
    pivots = {}

    def reduce(v):
        for p in sorted(pivots):
            v = add(v, pivots[p], -v.get(p, 0))
        return v

    def insert(v):
        v = reduce(v)
        if v:
            p = min(v)
            k = pow(v[p], -1, 83)
            pivots[p] = {x: a*k % 83 for x, a in v.items()}

    for row in start:
        insert(row)
    audited = []
    for a, b, phase in r["derived"]:
        x, y = mixed[a], mixed[b]
        premise = add(form(*x[1-phase][0]), form(*y[1-phase][0]), -1)
        assert not reduce(premise)
        new = add(form(*x[phase][0]), form(*y[phase][0]), -1)
        insert(new)
        start.append(new)
        audited.append(dict(first=x, second=y, equal_phase=1-phase))
    assert len(pivots) == r["rank"]
    if "collision" in r:
        x, y = r["collision"]
        assert x // 83 == y // 83 and x != y
        proof = {}
        for i, k in r["combination"]:
            proof = add(proof, start[i], k)
        assert proof == {x: 1, y: 82}
    return audited


def main():
    source = HERE / "wheel_pairing.json"
    r = json.loads(source.read_bytes())
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert r["hashes"]["corpus.json"] == digest(SOURCE)
    assert sum(map(len, rows.values())) == 1036
    cases = inputs()
    verified = [dict(cases=x["cases"], flip=x["flip"],
                     audited=check(rows, cases[x["cases"][0]], x),
                     collision=x.get("collision")) for x in r["policies"]]
    output = dict(receipt_sha256=digest(source), code_sha256=digest(HERE / "wheel_pairing_audit.py"),
                  coordinates="zero-based header-inclusive destination",
                  verified=verified)
    (HERE / "wheel_pairing_audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print([(x["cases"][0], x["flip"], x["collision"]) for x in verified])


if __name__ == "__main__":
    main()
