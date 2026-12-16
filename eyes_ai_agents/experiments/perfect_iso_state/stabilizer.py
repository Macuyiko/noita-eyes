import itertools
import json
from pathlib import Path

import hashlib

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "data/corpus.json"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def order_three_fixed_counts():
    identity = (1, 0, 0, 1)
    vectors = list(itertools.product(range(5), repeat=2))

    def apply(m, v):
        a, b, c, d = m
        x, y = v
        return (a*x+b*y) % 5, (c*x+d*y) % 5

    result = set()
    for m in itertools.product(range(5), repeat=4):
        if all(apply(m, apply(m, apply(m, v))) == v for v in vectors):
            result.add(sum(apply(m, v) == v for v in vectors))
            assert (m == identity) == (sum(apply(m, v) == v for v in vectors) == 25)
    assert result == {1, 25}
    # C25 has 20 automorphisms; none can have order three.
    assert sum(x % 5 != 0 for x in range(25)) == 20
    return sorted(result)


def refine(record):
    component = set(record["component"])
    fixed = sorted(set(record["fixed"]) & component)
    assert record["minimum"] == 3 and record["eye"] in fixed
    assert set(record["chain"]) <= component and len(record["chain"]) >= 3
    start = len(component)
    examined = []
    for n in range(start, (4*start+2)//3):
        counts = [f for f in range(len(fixed), n) if n % f == 0 and (n-f) % 3 == 0]
        status = bool(counts)
        if n == 75:
            status = any(f in (3, 75) for f in counts)
        examined.append(dict(orbit=n, count_candidates=counts, survives=status))
        if status:
            return dict(policy=record["policy"], bound=3*n, known_fixed=fixed, cases=examined)
    return dict(policy=record["policy"], bound=4*start, known_fixed=fixed, cases=examined)


def main():
    source = HERE / "result.json"
    raw = json.loads(source.read_bytes())
    assert raw["hashes"]["corpus.json"] == digest(SOURCE)
    result = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, Path(__file__), HERE / "STABILIZER_PLAN.md")},
                  order_three_fixed_vectors=order_three_fixed_counts(),
                  results=[refine(r) for r in raw["results"]])
    (HERE / "stabilizer.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print([(x["policy"], x["bound"]) for x in result["results"]])


if __name__ == "__main__":
    main()

