import json
from collections import Counter
from pathlib import Path

from decoder import inputs
from run import HERE, SOURCE, digest


def verify(rows, ties, r, phases):
    flip = r["flip"]

    def delta(pos):
        p, i = pos
        b, c = phases[p, flip][i-1:i+1]
        before, after = rows[p][i-1:i+1]
        f = Counter()
        f[before + 83*b] -= r["slopes"][b]
        f[after + 83*c] += 1
        return f

    def add(a, b, k):
        return {i: x for i in a.keys() | b.keys() if (x := (a.get(i, 0)+k*b.get(i, 0)) % 83)}

    initial, mixed = [], []
    for group in ties:
        halves = [[pos for pos in group if phases[pos[0], flip][pos[1]-1] == b] for b in range(2)]
        for half in halves:
            initial.extend(add(delta(pos), delta(half[0]), -1) for pos in half[1:])
        if all(halves):
            mixed.append([delta(half[0]) for half in halves])
    initial.extend(({flip: 1}, {flip+83: 1}))
    pivots = {}

    def reduce(v):
        for i in sorted(pivots):
            if i in v:
                v = add(v, pivots[i], -v[i])
        return v

    def insert(v):
        v = reduce(v)
        if v:
            i = min(v)
            k = pow(v[i], -1, 83)
            pivots[i] = {j: x*k % 83 for j, x in v.items()}

    for row in initial:
        insert(row)
    for a, b, phase in r["derived"]:
        assert not reduce(add(mixed[a][1-phase], mixed[b][1-phase], -1))
        row = add(mixed[a][phase], mixed[b][phase], -1)
        insert(row)
        initial.append(row)
    assert len(pivots) == r["rank"]
    if "collision" in r:
        a, b = r["collision"]
        assert a != b and a // 83 == b // 83
        proof = {}
        for i, c in r["combination"]:
            proof = add(proof, initial[i], c)
        assert proof == {a: 1, b: 82}


def main():
    source = HERE / "drift_scalar.json"
    data = json.loads(source.read_bytes())
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert data["hashes"]["corpus.json"] == digest(SOURCE)
    assert sum(map(len, rows.values())) == 1036
    cases = inputs()
    phases = {(p, flip): [int(row[1] == flip), 0] + [
        row[2:i+1].count(flip) % 2 for i in range(2, len(row))]
              for p, row in rows.items() for flip in (11, 30, 63, 82)}
    for r in data["results"]:
        verify(rows, cases[r["policy"]], r, phases)
    result = dict(receipt_sha256=digest(source), code_sha256=digest(Path(__file__)),
                  checked=len(data["results"]), exclusions=sum("collision" in r for r in data["results"]))
    (HERE / "drift_scalar_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
