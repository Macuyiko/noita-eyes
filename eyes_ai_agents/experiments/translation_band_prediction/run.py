"""Enumerate exact missing-eye predictions under constant relative translations."""
import hashlib
import json
import random
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from pathlib import Path


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data/corpus.json"
Q = 83
BUDGET = 25_000
ZERO = (0, 0, 0)
SPANS = (("W1", 40), ("W1", 70), ("E2", 45), ("E2", 80))
POSSIBILITIES = tuple((1, b, c) for b, c in permutations(range(2, Q), 2))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def linear(a, b, sign=1):
    return tuple(x + sign*y for x, y in zip(a, b, strict=True))


def product(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True)) % Q


def model(edges):
    graph = defaultdict(list)
    for a, b, role in edges:
        step = tuple(int(i == role-1) for i in range(3))
        graph[a].append((b, step))
        graph[b].append((a, tuple(-x for x in step)))
    assigned = {}
    components = []
    equal = set()
    for x in sorted(graph):
        if x in assigned:
            continue
        assigned[x] = ZERO
        group = [x]
        for a in group:
            for b, step in graph[a]:
                v = linear(assigned[a], step)
                if b in assigned:
                    residual = tuple(d % Q for d in linear(v, assigned[b], -1))
                    if residual != ZERO:
                        equal.add(residual)
                else:
                    assigned[b] = v
                    group.append(b)
        components.append(tuple(assigned[x] for x in group))
    different = {tuple(d % Q for d in linear(a, b, -1))
                 for comp in components for a, b in combinations(comp, 2)}
    return components, equal, different


def place(points, budget):
    groups = sorted(points, key=len, reverse=True)
    shifts = [sorted({sum(1 << ((x+t) % Q) for x in group) for t in range(Q)})
              for group in groups]

    def visit(remaining, used):
        if not remaining:
            return True
        for mask in remaining[0]:
            budget[0] -= 1
            if budget[0] < 0:
                raise TimeoutError
            if not (mask & used) and visit(remaining[1:], used | mask):
                return True
        return False

    return visit(shifts[1:], sum(1 << x for x in groups[0]))


@lru_cache(maxsize=4096)
def solve(edges):
    components, equal, different = model(edges)
    if ZERO in different:
        return False, 0, None
    budget = [BUDGET]
    inspected = 0
    try:
        for key in POSSIBILITIES:
            inspected += 1
            if any(product(row, key) for row in equal):
                continue
            if any(not product(row, key) for row in different):
                continue
            points = [tuple(product(p, key) for p in comp) for comp in components]
            if place(points, budget):
                return True, inspected, key
    except TimeoutError:
        return None, inspected, None
    return False, inspected, None


def predict(columns):
    folds = []
    for withheld, column in enumerate(columns):
        if any(previous[0] == column[0] for previous in columns[:withheld]):
            continue
        for role in (1, 2, 3):
            training = {(row[0], value, r) for row in columns for r, value in enumerate(row[1:], 1)
                        if (row[0], r) != (column[0], role)}
            possible = set()
            unknown = set()
            fitted = {x for a, b, _ in training for x in (a, b)}
            unseen = set(range(Q)) - fitted
            details = []
            for group in [[x] for x in sorted(fitted)] + [sorted(unseen)]:
                if not group:
                    continue
                candidate = group[0]
                test = tuple(sorted(training | {(column[0], candidate, role)}))
                status, inspected, key = solve(test)
                if status is True:
                    possible.update(group)
                elif status is None:
                    unknown.update(group)
                details.append([candidate, status, inspected, key])
            folds.append(dict(column=withheld, role=role, observed=column[role], candidates=sorted(possible),
                              unknown=sorted(unknown), tested=details))
    return folds


def control(seed, base, delta):
    rng = random.Random(seed)
    chart = list(range(Q))
    rng.shuffle(chart)
    columns = [tuple(chart[(base[i]+d)%Q] for d in (0, *delta))
               for i in (0, 1, 2, 3, 4, 2, 5, 0, 4)]
    return columns, dict(seed=seed, base=base, offsets=delta, chart_sha256=sha(bytes(chart)))


def main():
    data = json.loads(CORPUS.read_bytes())
    assert sum(len(data["full"][n]) for n in data["names"]) == 1036
    target = list(zip(*(data["full"][name][start:start+9] for name, start in SPANS), strict=True))
    label_key = list(range(Q))
    random.Random(113001).shuffle(label_key)
    match = [tuple(label_key[x] for x in row) for row in target]
    dense, dense_key = control(113002, [0, 1, 2, 3, 4, 5], [1, 2, 3])
    dispersed, dispersed_key = control(113003, [0, 4, 8, 12, 16, 20], [1, 2, 3])
    cases = {}
    for name, columns, key in (("eyes", target, None), ("relabel", match, label_key),
                               ("dense", dense, dense_key), ("dispersed", dispersed, dispersed_key)):
        folds = predict(columns)
        cases[name] = dict(columns=columns, key=key, folds=folds)
        print(name, [len(row["candidates"]) for row in folds], flush=True)
    out = dict(corpus_sha256=sha(CORPUS.read_bytes()), code_sha256=sha(Path(__file__).read_bytes()),
               budget=BUDGET, cases=cases)
    (HERE / "result.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
