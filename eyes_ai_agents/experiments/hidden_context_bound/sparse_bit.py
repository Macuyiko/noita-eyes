import itertools
import json
from pathlib import Path

from decoder import inputs, previous, table
from run import HERE, SOURCE, WINDOWS, digest, partition


def equations(rows, ties):
    paths = {}
    for p, row in rows.items():
        paths[p, 0] = 1 << row[1]
        paths[p, 1] = 0
        for i, eye in enumerate(row[2:], 2):
            paths[p, i] = paths[p, i - 1] ^ (1 << eye)

    def compare(a, b):
        return paths[a] ^ paths[b] if rows[a[0]][a[1]] == rows[b[0]][b[1]] else None

    rules = set()
    for group in ties:
        for a, b in itertools.combinations(group, 2):
            left = compare(previous(a), previous(b))
            right = compare(a, b)
            if left is None and right is None:
                continue
            if left is None or right is None:
                rules.add((left if right is None else right, 1))
            else:
                rules.add((left ^ right, 0))
    return rules


def reduced(rules):
    pivots = {}
    for mask, bit in rules:
        while mask:
            lead = mask.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = (mask, bit)
                break
            a, b = pivots[lead]
            mask, bit = mask ^ a, bit ^ b
        assert mask or not bit
    for lead, (mask, bit) in sorted(pivots.items()):
        for higher in sorted(i for i in pivots if i > lead):
            a, b = pivots[higher]
            if a >> lead & 1:
                pivots[higher] = a ^ mask, b ^ bit
    return sorted(pivots.values())

def replay(rows, ties, toggle):
    second = set()
    for p, row in rows.items():
        bit = int(row[1] in toggle)
        if bit:
            second.add((p, 0))
        for i, eye in enumerate(row[1:], 1):
            bit ^= int(eye in toggle)
            if bit:
                second.add((p, i))
    result = table(rows, ties, second)
    assert "codes" in result
    result["observed_states"] = len({(eye, (p, i) in second)
                                     for p, row in rows.items() for i, eye in enumerate(row)})
    return result


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = inputs()
    for trim in (0, 1):
        cases[f"long_{trim}"] = partition([[(a, i + k), (b, j + k)]
                        for a, i, b, j, n in WINDOWS[:3] for k in range(trim, n)])
    unique = {}
    for name, ties in cases.items():
        unique.setdefault(ties, []).append(name)
    all_eyes = (1 << 83) - 1
    keysets = [(list(itertools.combinations(range(83), k)), complement)
               for complement in (False, True) for k in range(3)]
    assert sum(len(x) for x, _ in keysets) == 6974
    results = []
    for ties, names in unique.items():
        rules = sorted(equations(rows, ties))
        results_by_size = {}
        decoders = []
        for subsets, complement in keysets:
            passing = []
            for subset in subsets:
                key = sum(1 << x for x in subset)
                if complement:
                    key ^= all_eyes
                if all(((key & mask).bit_count() & 1) == bit for mask, bit in rules):
                    passing.append(subset)
            size = (83 if complement else 0) + (-1 if complement else 1) * len(subsets[0])
            results_by_size[size] = passing
            if passing:
                toggle = set(passing[0])
                if complement:
                    toggle = set(range(83)) - toggle
                decoders.append(dict(toggles=sorted(toggle), **replay(rows, ties, toggle)))
        best = min(decoders, key=lambda d: len(d["toggles"])) if decoders else None
        basis = reduced(rules)
        singles = {x: replay(rows, ties, {x}) for x, in results_by_size[1]}
        results.append(dict(cases=names, keysets=results_by_size, best=best,
                            equation_basis=basis, single_eye_decoders={x: {k: v for k, v in r.items() if k != "text"}
                                                 for x, r in singles.items()}))
        print(names, {n: len(keys) for n, keys in results_by_size.items()},
              len(basis), {x: (r["codes"], r["observed_states"]) for x, r in singles.items()} if len(singles) <= 12 else None)
    record = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, Path(__file__), HERE / "bit.py", HERE / "decoder.py",
                   HERE / "BIT_PLAN.md")},
                  coordinates="zero-based header-inclusive, shared bit at raw 1",
                  results=results)
    (HERE / "sparse_bit.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()


