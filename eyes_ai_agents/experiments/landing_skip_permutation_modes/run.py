import hashlib
import itertools
import json
import threading
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
SOURCES = HERE.parent / "suffix_ring_landing_skip/sources.json"
POLICY = HERE.parent / "suffix_ring_all_inside/result.json"
SIZE = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def takes(perm, a, b):
    first = perm[a]
    return perm[b] if first == b else first


def different(left, right):
    for a in left.keys() & right.keys():
        b, d = left[a], right[a]
        if b == d or (a != b and left.get(b) == d) or (a != d and right.get(d) == b):
            return False
    return True


def merge(left, right):
    for a in left.keys() & right.keys():
        if left[a] != right[a]:
            return None
    combined = left | right
    return combined if len(set(combined.values())) == len(combined) else None


def modes(triples):
    partial = [{}]
    for a, b, c in triples:
        candidates = []
        for known in partial:
            for option in ({a: c}, {a: b, b: c}):
                extended = merge(known, option)
                if extended is not None:
                    candidates.append(tuple(sorted(extended.items())))
        partial = [dict(x) for x in sorted(set(candidates))]
    return partial


def groups(triples, ties):
    parent = {triple: triple for triple in triples.values()}

    def root(triple):
        while parent[triple] != triple:
            triple = parent[triple]
        return triple

    for tie in ties:
        left, right = (root(triples[tuple(cell)]) for cell in tie["cells"])
        parent[right] = left
    buckets = defaultdict(list)
    for triple in sorted(parent):
        buckets[root(triple)].append(triple)
    return sorted(buckets.values())


@lru_cache(maxsize=8192)
def cover(edges):
    if not edges:
        return ()
    degree = defaultdict(int)
    for a, b in edges:
        degree[a] += 1
        degree[b] += 1
    a = max(degree, key=degree.get)
    neighbors = frozenset(y if x == a else x for x, y in edges if a in (x, y))
    use_a = (a,) + cover(tuple(edge for edge in edges if a not in edge))
    use_neighbors = tuple(sorted(neighbors)) + cover(
        tuple(edge for edge in edges if not neighbors.intersection(edge)))
    return min(use_a, use_neighbors, key=lambda xs: (len(xs), xs))


def local_bounds(triples):
    by_row = defaultdict(lambda: defaultdict(set))
    for a, b, c in triples:
        by_row[a][b].add(c)
    rows = []
    for a, middles in sorted(by_row.items()):
        edges = {tuple(sorted((b, c))) for b, ends in middles.items() for c in ends}
        edges.update(edge for ends in middles.values()
                     for edge in itertools.combinations(sorted(ends), 2))
        chosen = cover(tuple(sorted(edges)))
        assert all(set(chosen).intersection(edge) for edge in edges)
        rows.append(dict(older=a, cover=chosen, edges=sorted(edges)))
    return rows


def greedy_clique(neighbors):
    order = sorted(range(len(neighbors)), key=lambda n: (-len(neighbors[n]), n))
    best = []
    for first in order:
        clique = [first]
        candidates = neighbors[first].copy()
        for item in order:
            if item in candidates:
                clique.append(item)
                candidates.intersection_update(neighbors[item])
        if len(clique) > len(best):
            best = clique
    assert all(b in neighbors[a] for a, b in itertools.combinations(best, 2))
    return best


def small():
    pairs = 0
    for n in (3, 5):
        states = list(itertools.permutations(range(n), 2))
        maps = [dict(enumerate(p)) for p in itertools.permutations(range(n))]
        words = [tuple(takes(p, a, b) for a, b in states) for p in maps]
        for i, j in itertools.combinations(range(len(maps)), 2):
            assert different(maps[i], maps[j]) == all(
                a != b for a, b in zip(words[i], words[j], strict=True))
            pairs += 1
        if n == 3:
            triples = [(a, b, c) for a, b in states for c in range(n) if c != b]
            for observations in itertools.chain.from_iterable(
                    itertools.combinations(triples, k) for k in range(5)):
                expected = [p for p in maps if all(takes(p, a, b) == c
                                                  for a, b, c in observations)]
                partial = modes(observations)
                actual = [p for p in maps if any(p | q == p for q in partial)]
                assert actual == expected
    edges = tuple(itertools.combinations(range(5), 2))
    subsets = [frozenset(xs) for n in range(6) for xs in itertools.combinations(range(5), n)]
    for bits in range(1 << len(edges)):
        graph = tuple(e for i, e in enumerate(edges) if bits & (1 << i))
        assert len(cover(graph)) == next(len(xs) for xs in subsets
                                        if all(xs.intersection(e) for e in graph))
    return dict(collision_pairs=pairs, cover_graphs=1 << len(edges))


def known_map(source, triples, ties):
    ring, codes = source["ring"], source["codes"]
    maps = {code: {a: ring[(i + code) % SIZE] for i, a in enumerate(ring)} for code in codes}
    assert all(different(p, q) for p, q in itertools.combinations(maps.values(), 2))
    inputs = {}
    for cell, (a, b, c) in triples.items():
        code, = (k for k, p in maps.items() if takes(p, a, b) == c)
        inputs[cell] = code
    assert all(inputs[tuple(l)] == inputs[tuple(r)] for l, r in (t["cells"] for t in ties))
    assert sha(bytes(inputs.values())) == source["inputs_sha256"]
    return dict(input_sha256=source["inputs_sha256"], ring_sha256=sha(bytes(ring)),
                codes_sha256=sha(bytes(codes)))


def solve(classes):
    options = [modes(xs) for xs in classes]
    empty = [i for i, item in enumerate(options) if not item]
    if empty:
        return dict(status="EMPTY_CLASS", empty=empty)

    clauses = []
    numbered = []
    top = 0
    for group in options:
        ids = list(range(top + 1, top + len(group) + 1))
        top += len(group)
        clauses.append(ids)
        clauses.extend([-a, -b] for a, b in itertools.combinations(ids, 2))
        numbered.append(list(zip(ids, group, strict=True)))
    neighbors = [set() for _ in options]
    forced_same = []
    for i, j in itertools.combinations(range(len(options)), 2):
        can_merge = can_differ = False
        for (left_id, left), (right_id, right) in itertools.product(numbered[i], numbered[j]):
            same, distinct = merge(left, right) is not None, different(left, right)
            can_merge |= same
            can_differ |= distinct
            if not (same or distinct):
                clauses.append([-left_id, -right_id])
        if not can_merge:
            neighbors[i].add(j)
            neighbors[j].add(i)
        if not can_differ:
            forced_same.append([i, j])
    clique = greedy_clique(neighbors)
    with Solver(name="cadical195", bootstrap_with=clauses, with_proof=True) as solver:
        timer = threading.Timer(30, solver.interrupt)
        timer.start()
        try:
            sat = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
            timer.join()
        if sat is False:
            proof = solver.get_proof()
            assert proof
            return dict(status="UNSAT_UNVERIFIED", top=top, cnf=clauses, proof=proof)
        if sat is None:
            return dict(status="UNKNOWN", top=top, clause_count=len(clauses))
        model = set(solver.get_model())
    assert all(model.intersection(clause) for clause in clauses)
    chosen = [next(p for n, p in group if n in model) for group in numbered]
    assert all(merge(p, q) is not None or different(p, q)
               for p, q in itertools.combinations(chosen, 2))
    return dict(status="PAIR_COMPATIBLE", top=top, clause_count=len(clauses),
                counts=list(map(len, options)), chosen=chosen, forced_same=forced_same,
                clique=clique)


def main():
    check = small()
    names = read(CORPUS)["names"]
    ties = read(POLICY)["retained"]
    assert len(ties) == 93
    sources = read(SOURCES)
    cases = []
    for index, source in enumerate([*sources, None]):
        rows = source["rows"] if source else read(CORPUS)["full"]
        assert sum(map(len, rows.values())) == 1036
        triples = {(panel, i): tuple(rows[panel][i-2:i+1])
                   for panel in names for i in range(3, len(rows[panel]))}
        assert len(triples) == 1009
        assert all(a != b and b != c for a, b, c in triples.values())
        key = known_map(source, triples, ties) if source else None
        bounds = local_bounds(set(triples.values()))
        outcomes = []
        for policy in ([], ties):
            classes = groups(triples, policy)
            answer = solve(classes)
            if source:
                assert answer["status"] == "PAIR_COMPATIBLE"
            print(index, len(policy), len(classes), answer["status"],
                  max(len(x["cover"]) for x in bounds), len(answer.get("clique", [])), flush=True)
            outcomes.append(dict(ties=len(policy), classes=classes, **answer))
        cases.append(dict(key=key, cases=outcomes, local=bounds))
    paths = (CORPUS, SOURCES, POLICY, HERE / "PLAN.md", Path(__file__))
    with (HERE / "result.json").open("x", encoding="utf-8") as handle:
        json.dump(dict(preflight=check, cases=cases,
                       hashes={p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in paths}),
                  handle, separators=(",", ":"))


if __name__ == "__main__":
    main()
