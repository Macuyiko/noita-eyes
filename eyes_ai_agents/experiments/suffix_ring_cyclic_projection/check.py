import functools
import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@functools.lru_cache(None)
def enumerate_slack(size, left, right):
    # Test representatives concentrating the slack on at most two gaps.
    # Any feasible total from coefficients -1/0/+1 has such a
    # representative, using adjacent coefficient values if available.
    slack = 83 - size
    for i, j in itertools.combinations_with_replacement(range(size), 2):
        for u in range(slack + 1) if i != j else (0,):
            def jump(triple):
                a, b, c = triple
                delta = c - a - int(c > b) + int(a > b)
                return (delta + u * (int(i < c) - int(i < a))
                        + (slack-u) * (int(j < c) - int(j < a))) % 82
            if jump(left) == jump(right):
                return True
    return False


def main():
    path = HERE / "result.json"
    res = read(path)
    assert res["preflight"] == 2624
    for rel, digest in res["hashes"].items():
        assert sha(ROOT / rel) == digest
    loc = read(ROOT / "experiments/suffix_ring_all_inside/result.json")["retained"]
    sources = read(ROOT / "experiments/suffix_ring_jump/sources.json")
    datasets = [p["rows"] for p in sources] + [read(ROOT / "data/corpus.json")["full"]]
    totals = []
    for i, (case, rows) in enumerate(zip(res["cases"], datasets, strict=True)):
        assert case["status"] == "SAT"
        cnf = HERE / f"case{i}.cnf"
        assert sha(cnf) == case["cnf_sha256"]
        ring = case["ring"]
        assert sorted(ring) == list(range(83))
        assert hashlib.sha256(bytes(ring)).hexdigest() == case["ring_sha256"]
        ranks = {c: j for j, c in enumerate(ring)}
        ids = {j: ranks[a] < ranks[b] for j, (a,b) in enumerate(itertools.combinations(case["active"], 2), 1)}
        with cnf.open(encoding="ascii") as handle:
            assert next(handle).split() == ["p", "cnf", str(len(ids)), str(case["clauses"])]
            for line_count, line in enumerate(handle, 1):
                *lits, end = map(int, line.split())
                assert end == 0 and any(ids[abs(lit)] == (lit > 0) for lit in lits)
            assert line_count == case["clauses"]
        offsets = {}
        for panel, row in rows.items():
            for j in range(3, len(row)):
                a,b,c = (ranks[x] for x in row[j-2:j+1])
                offsets[panel,j] = (c-a-int(c>b)+int(a>b)) % 82
        assert len(offsets) == 1009
        exact = [0,0,0]
        local_count = []
        for e, previous in zip(loc, case["local"], strict=True):
            cells = [tuple(cell) for cell in e["cells"]]
            left, right = [tuple(rows[p][t-2:t+1]) for p, t in cells]
            labels = sorted(set(left + right))
            matches = 0
            for tail in itertools.permutations(labels[1:]):
                order = [labels[0], *tail]
                matches += enumerate_slack(len(order), tuple(order.index(x) for x in left),
                                            tuple(order.index(x) for x in right))
            assert matches == previous["allowed"]
            assert matches + previous["forbidden"] == len(list(itertools.permutations(labels[1:])))
            ordered = sorted(labels, key=ranks.__getitem__)
            assert enumerate_slack(len(ordered), tuple(ordered.index(x) for x in left),
                                   tuple(ordered.index(x) for x in right))
            local_count.append(previous["forbidden"])
            exact[e["policy"]] += offsets[cells[0]] == offsets[cells[1]]
        assert exact == case["exact_ties"]
        totals.append(dict(constrained=sum(n > 0 for n in local_count), forbidden=sum(local_count), exact=exact))
    audit = dict(status="PASS", cases=totals, result_sha256=sha(path),
                 checker_sha256=sha(Path(__file__).resolve()))
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="ascii")
    print(json.dumps(audit))


if __name__ == "__main__":
    main()
