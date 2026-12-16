from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def compose(a, b):
    return {x: b[y] for x, y in a.items() if y in b}


def reverse(mapping):
    return {b: a for a, b in mapping.items()}


def search(loops, cap=500000):
    checked = 0
    for (path_f, f), (path_g, g) in combinations(loops, 2):
        # Both inverse directions are included among the loop maps.
        commutator = compose(compose(compose(f, g), reverse(f)), reverse(g))
        if len(commutator) < 2 or all(x == y for x, y in commutator.items()):
            continue
        for path_h, h in loops:
            checked += 1
            if checked > cap:
                return dict(status="UNKNOWN_CAP", checked=checked)
            left, right = compose(commutator, h), compose(h, commutator)
            for x in sorted(left.keys() & right.keys()):
                if left[x] != right[x]:
                    return dict(status="COLLISION", f=path_f, g=path_g, h=path_h,
                                seed=x, ends=[left[x], right[x]], checked=checked)
    return dict(status="NO_SQUARE", checked=checked)


def collect(edges):
    outgoing = defaultdict(list)
    for i, edge in enumerate(edges):
        outgoing[edge["from"]].append((i, edge))
    result = {}
    for panel, start in outgoing.items():
        loops = {}
        for i, edge in start:
            first = {int(x): y for x, y in edge["map"].items()}
            if edge["to"] == panel:
                loops.setdefault(tuple(sorted(first.items())), (i,))
            for j, nxt in outgoing[edge["to"]]:
                if nxt["to"] == panel:
                    hit = compose(first, {int(x): y for x, y in nxt["map"].items()})
                    if len(hit) >= 2:
                        loops.setdefault(tuple(sorted(hit.items())), (i, j))
        result[panel] = [(path, dict(m)) for m, path in loops.items()]
    return result


def main():
    # Heisenberg action (a,b,c)*(x,y,z)=(a+x,b+y,c+z+a*y).
    vertices = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)]
    def move(x, y, z):
        return {i: vertices.index(((a + x) % 3, (b + y) % 3, (c + z + a * y) % 3))
                for i, (a, b, c) in enumerate(vertices)}

    a, b = move(1, 0, 0), move(0, 1, 0)
    assert compose(a, b) != compose(b, a)
    assert search([((i,), m) for i, m in enumerate((a, b, move(1, 1, 0)))])["status"] == "NO_SQUARE"
    assert search([((0,), {0: 1, 1: 0, 2: 2}), ((1,), {0: 0, 1: 2, 2: 1})])["status"] == "COLLISION"
    files = ["data/corpus.json", "experiments/commuting_panel_loops/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    assert sum(map(len, corpus["full"].values())) == 1036
    output = {}
    for name, case in prior["policies"].items():
        output[name] = {panel: dict(loops=len(loops), **search(loops))
                        for panel, loops in collect(case["edges"]).items()}
        print(name, output[name], flush=True)
    files += ["experiments/central_commutators/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=output)) + "\n")


if __name__ == "__main__":
    main()
