import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
from alias import SOURCE, digest, policies, verify

MOD = 83


def matrix(rows, ties, key, classes, arrival):
    equations = []
    for group in ties:
        (p, i), *rest = group
        first, origin = rows[p][i], classes[key[p][i if arrival else i-1]]
        for q, j in rest:
            second, end = rows[q][j], classes[key[q][j if arrival else j-1]]
            v = Counter()
            v[second] += 1
            v[first] -= 1
            v[83 + end] -= 1
            v[83 + origin] += 1
            equations.append(dict(v))
    return equations


def eliminate(equations):
    def add(a, b, factor):
        return {i: v for i in a.keys() | b.keys()
                if (v := (a.get(i, 0)+factor*b.get(i, 0)) % MOD)}

    basis = {}
    for i, row in enumerate(equations):
        row = {j: v % MOD for j, v in row.items() if v % MOD}
        track = {i: 1}
        while row:
            lead = min(row)
            if lead not in basis:
                scale = pow(row[lead], -1, MOD)
                basis[lead] = add({}, row, scale), add({}, track, scale)
                break
            pivot, combination = basis[lead]
            scale = -row[lead]
            row = add(row, pivot, scale)
            track = add(track, combination, scale)
    free = set(range(166)) - basis.keys()
    vectors = {j: {j: 1} for j in free}
    for j in sorted(basis, reverse=True):
        values = {}
        for k, coeff in basis[j][0].items():
            if k != j:
                values = add(values, vectors[k], -coeff)
        vectors[j] = values
    for start in (0, 83):
        seen = {}
        for j in range(start, start+83):
            signature = tuple(sorted(vectors[j].items()))
            if signature in seen:
                a, b = seen[signature], j
                remaining, certificate = {a: 1, b: 82}, {}
                while remaining:
                    lead = min(remaining)
                    row, source = basis[lead]
                    scale = remaining[lead]
                    remaining = add(remaining, row, -scale)
                    certificate = add(certificate, source, scale)
                return dict(rank=len(basis), collision=(a, b), combination=sorted(certificate.items()))
            seen[signature] = j
    return dict(rank=len(basis))

def inspect(equations):
    result = eliminate(equations)
    if "collision" in result:
        a, b = result["collision"]
        witness = Counter()
        for i, c in result["combination"]:
            for j, v in equations[i].items():
                witness[j] += c*v
        assert {j: v % MOD for j, v in witness.items() if v % MOD} == {a: 1, b: 82}
    return result


def control(known, arrival):
    rng = random.Random(60300 + arrival)
    offset = [0, 3, 0, 11, 20, 31]
    shared = [(rng.randrange(6), rng.randrange(83)) for _ in range(30)]
    rows = {}
    for p in ("A", "B", "C", "D"):
        rows[p] = [66, 66]
        local = [(rng.randrange(6), rng.randrange(83)) for _ in range(4)]
        for i, (_, center) in enumerate(local + shared, 2):
            rows[p].append((center + offset[known["key"][p][i if arrival else i-1]]) % 83)
    ties = tuple(tuple((p, i) for p in rows) for i in range(6, 36))
    verify(rows, ties, 6, arrival, known["key"], known["offset_classes"])
    equations = matrix(rows, ties, known["key"], known["offset_classes"], arrival)
    values = list(range(83)) + offset + [0]*77
    assert all(sum(values[k]*v for k, v in row.items()) % MOD == 0 for row in equations)
    result = inspect(equations)
    assert "collision" not in result
    return result


def main():
    source = HERE / "alias.json"
    previous = json.loads(source.read_bytes())
    assert previous["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = policies()
    controls = {label: control(v["known"], label == "True") for label, v in previous["controls"].items()}
    results = []
    for item in previous["results"]:
        if "key" not in item:
            continue
        ties = cases[item["policy"]]
        equations = matrix(rows, ties, item["key"], item["offset_classes"], item["arrival"])
        result = inspect(equations)
        results.append(dict(policy=item["policy"], alias_gap=item["alias_gap"],
                            arrival=item["arrival"], **result))
    print(len(results), sum("collision" in x for x in results),
          [(r["policy"], r["alias_gap"], r["arrival"]) for r in results if "collision" not in r])
    output = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, Path(__file__), HERE / "ALIAS_WHEEL_PLAN.md")},
                  coordinates="zero-based header-inclusive body destination",
                  controls=controls, results=results)
    (HERE / "alias_wheel.json").write_text(json.dumps(output, separators=(",", ":"))+"\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    main()

