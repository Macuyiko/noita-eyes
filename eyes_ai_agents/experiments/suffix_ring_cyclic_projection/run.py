import hashlib
import itertools
import json
import math
import subprocess
import threading
import time
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
SOURCES = HERE.parent / "suffix_ring_jump/sources.json"
TIES = HERE.parent / "suffix_ring_all_inside/result.json"
TRIM = HERE.parent / "ordered_unsat_proof/drat-trim.exe"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_orders(labels):
    first, *tail = sorted(labels)
    for suffix in itertools.permutations(tail):
        yield (first, *suffix)


def gap_support(order, left, right, size):
    where = {label: i for i, label in enumerate(order)}
    count = len(order)

    def arc(triple):
        a, b, c = map(where.__getitem__, triple)
        stop = (c - a) % count
        gaps = {(a + k) % count for k in range(stop)}
        return gaps, int(0 < (b - a) % count < stop)

    l_gaps, l_bit = arc(left)
    r_gaps, r_bit = arc(right)
    coeffs = [int(i in l_gaps) - int(i in r_gaps) for i in range(count)]
    remaining = size - count
    assert remaining >= 0
    rhs = l_bit - r_bit - sum(coeffs)
    low, high = min(coeffs), max(coeffs)
    if not remaining * low <= rhs <= remaining * high:
        return False
    # Coefficients come from {-1, 0, 1}. The only holes in the interval
    # arise when both extremes occur and zero is unavailable.
    period = math.gcd(*(c - low for c in coeffs))
    return period == 0 or (rhs - remaining * low) % period == 0


def physical_jump(order, triple):
    a, b, c = triple
    short = [x for x in order if x != b]
    return (short.index(c) - short.index(a)) % len(short)


def patterns(prefix=()):
    if len(prefix) == 6:
        if all(prefix[a] != prefix[b] for a, b in [(0,1), (1,2), (3,4), (4,5)]):
            yield prefix
        return
    for i in range(max(prefix, default=-1) + 2):
        yield from patterns((*prefix, i))


def preflight():
    checks = 0
    for pattern in patterns():
        labels = set(pattern)
        for order in local_orders(labels):
            for size in range(len(labels), 9):
                actual = False
                for starts in itertools.combinations(range(1, size), len(labels) - 1):
                    ring = [None] * size
                    for i, label in zip((0, *starts), order, strict=True):
                        ring[i] = label
                    actual |= physical_jump(ring, pattern[:3]) == physical_jump(ring, pattern[3:])
                assert actual == gap_support(order, pattern[:3], pattern[3:], size)
                checks += 1
    return checks


def generate(ties):
    active = sorted({x for pair in ties for tri in pair for x in tri})
    ids = {pair: i for i, pair in enumerate(itertools.combinations(active, 2), 1)}

    def before(a, b):
        return ids[a, b] if a < b else -ids[b, a]

    # A tournament is a total order precisely when no three labels form a cycle.
    clauses = [[before(active[0], b)] for b in active[1:]]
    for a, b, c in itertools.combinations(active, 3):
        cycle = [before(a,b), before(b,c), before(c,a)]
        clauses.extend([cycle, [-lit for lit in cycle]])
    base_count = len(clauses)
    details = []
    for left, right in ties:
        allowed = 0
        forbidden = 0
        for circle in local_orders(set(left + right)):
            if gap_support(circle, left, right, 83):
                allowed += 1
                continue
            forbidden += 1
            for k in range(len(circle)):
                path = circle[k:] + circle[:k]
                if active[0] in path and path[0] != active[0]:
                    continue
                clauses.append([-before(a,b) for a,b in itertools.pairwise(path)])
        details.append(dict(labels=len(set(left + right)), allowed=allowed, forbidden=forbidden))
    return active, ids, clauses, base_count, details


def attempt(path, clauses):
    with Solver(name="g4", bootstrap_with=clauses, with_proof=True) as solver:
        timer = threading.Timer(20, solver.interrupt)
        start = time.monotonic()
        timer.start()
        try:
            status = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
            timer.join()
        elapsed = time.monotonic() - start
        record = dict(status={None:"UNKNOWN", True:"SAT", False:"UNSAT"}[status],
                      seconds=elapsed, stats=solver.accum_stats())
        if status is True:
            values = set(solver.get_model())
            assert all(any(lit in values for lit in clause) for clause in clauses)
            return record, values
        if status is False:
            proof = solver.get_proof()
            if not proof or proof[-1].strip() != "0":
                proof.append("0")
            proof_path = path.with_suffix(".drat")
            proof_path.write_text("\n".join(proof) + "\n", encoding="ascii")
            log = path.with_suffix(".verify.log")
            with log.open("wb") as out:
                try:
                    subprocess.run([str(TRIM), str(path), str(proof_path)], stdout=out,
                                   stderr=subprocess.STDOUT, timeout=30)
                except subprocess.TimeoutExpired:
                    pass
            record.update(proof_sha256=sha(proof_path), verify_sha256=sha(log),
                          verified=b"s VERIFIED" in log.read_bytes())
        return record, None


def full_replay(rows, ring, locations):
    inputs = {(panel, i):physical_jump(ring, row[i-2:i+1])
              for panel, row in rows.items() for i in range(3, len(row))}
    return [sum(inputs[tuple(e["cells"][0])] == inputs[tuple(e["cells"][1])]
                for e in locations if e["policy"] == k) for k in range(3)]


def main():
    out = HERE / "result.json"
    assert not out.exists()
    checks = preflight()
    locations = read(TIES)["retained"]
    assert [sum(t["policy"] == p for t in locations) for p in range(3)] == [30,31,32]
    plants = read(SOURCES)
    datasets = [s["rows"] for s in plants] + [read(CORPUS)["full"]]
    results = []
    for i, rows in enumerate(datasets):
        assert sum(map(len, rows.values())) == 1036
        ties = [tuple(tuple(rows[p][t-2:t+1]) for p,t in e["cells"]) for e in locations]
        active, ids, clauses, base_count, local = generate(ties)
        metadata = {}
        if i < 2:
            key = plants[i]["ring"]
            start = key.index(active[0])
            ranks = {c:j for j,c in enumerate(key[start:]+key[:start])}
            known = {v if ranks[a] < ranks[b] else -v for (a,b),v in ids.items()}
            assert all(any(lit in known for lit in clause) for clause in clauses)
            assert full_replay(rows, key, locations) == [30,31,32]
            metadata["known_key_sha256"] = hashlib.sha256(bytes(key)).hexdigest()
        path = HERE / f"case{i}.cnf"
        with path.open("w", encoding="ascii") as handle:
            handle.write(f"p cnf {len(ids)} {len(clauses)}\n")
            for clause in clauses:
                handle.write(" ".join(map(str, clause)) + " 0\n")
        record, model = attempt(path, clauses)
        record.update(metadata, active=active, local=local, clauses=len(clauses),
                      order_clauses=base_count, cnf_sha256=sha(path))
        if model is not None:
            incoming = dict.fromkeys(active, 0)
            for (a,b), v in ids.items():
                incoming[b if v in model else a] += 1
            assert sorted(incoming.values()) == list(range(len(active)))
            order = sorted(active, key=incoming.__getitem__)
            assert all(gap_support(tuple(c for c in order if c in left + right), left, right, 83)
                       for left, right in ties)
            ring = order + sorted(set(range(83)) - set(active))
            record.update(ring=ring, ring_sha256=hashlib.sha256(bytes(ring)).hexdigest(),
                          exact_ties=full_replay(rows, ring, locations))
        results.append(record)
        print(i, record["status"], record["seconds"], len(clauses), record.get("exact_ties"), flush=True)
    deps = [CORPUS, SOURCES, TIES, TRIM, Path(__file__).resolve(), HERE / "PLAN.md"]
    out.write_text(json.dumps(dict(preflight=checks, cases=results,
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps}), indent=2))


if __name__ == "__main__":
    main()
