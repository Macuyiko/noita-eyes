"""Audit every candidate using numeric traversal and literal translated sets."""
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np
from numba import njit


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data/corpus.json"
Q = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


@njit
def geometry(graph, labels, key):
    position = np.full(Q, -1, dtype=np.int64)
    components = np.full(Q, -1, dtype=np.int64)
    queue = np.zeros(Q, dtype=np.int64)
    for initial in labels:
        if position[initial] >= 0:
            continue
        position[initial] = 0
        components[initial] = initial
        queue[0] = initial
        total = 1
        occupied = np.zeros(Q, dtype=np.bool_)
        occupied[0] = True
        seen = 0
        while seen < total:
            x = queue[seen]
            seen += 1
            for y in labels:
                for role in range(3):
                    for direction in range(2):
                        if direction == 0:
                            match = graph[x, y, role]
                            step = key[role]
                        else:
                            match = graph[y, x, role]
                            step = -key[role]
                        if not match:
                            continue
                        wanted = (position[x] + step) % Q
                        if position[y] >= 0:
                            if position[y] != wanted:
                                return False, position, components
                        else:
                            if occupied[wanted]:
                                return False, position, components
                            occupied[wanted] = True
                            position[y] = wanted
                            components[y] = initial
                            queue[total] = y
                            total += 1
    return True, position, components


@njit
def eligible_offsets(graph, labels):
    candidates = []
    for b in range(2, Q):
        for c in range(2, Q):
            if b != c:
                ok, _, _ = geometry(graph, labels, (1, b, c))
                if ok:
                    candidates.append((1, b, c))
    return candidates


def check_positions(points, members, labels):
    groups = defaultdict(set)
    for x in labels:
        groups[members[x]].add(points[x])
    sorted_groups = sorted(groups.values(), key=len, reverse=True)

    def fit(remaining, used):
        if not remaining:
            return True
        for shift in range(Q):
            moved = {(int(x) + shift) % Q for x in remaining[0]}
            if not (moved & used) and fit(remaining[1:], moved | used):
                return True
        return False

    return fit(sorted_groups[1:], sorted_groups[0])


def verify_case(case):
    columns, folds = case["columns"], case["folds"]
    assert sorted({tuple(p) for p in columns}) and len(columns) == 9
    bases = dict.fromkeys(row[0] for row in columns)
    assert len(bases) == 6 and len(folds) == 18
    checked = set()
    evaluated = 0
    for fold in folds:
        index, role = fold["column"], fold["role"]
        base = columns[index][0]
        assert (base, role) not in checked
        checked.add((base, role))
        mask = np.zeros((Q, Q, 3), dtype=np.bool_)
        known = set()
        for row in columns:
            for k in range(1, 4):
                if (row[0], k) != (base, role):
                    mask[row[0], row[k], k-1] = True
                    known.update((row[0], row[k]))
        unused = set(range(Q)) - known
        assert {r[0] for r in fold["tested"]} == known | {min(unused)}
        found = set()
        for candidate, admitted, _, key in fold["tested"]:
            test = mask.copy()
            test[base, candidate, role-1] = True
            labels = np.array(sorted(known | {candidate}), dtype=np.int64)
            if admitted:
                assert len(set(key)) == 3 and key[0] == 1 and all(1 <= x < Q for x in key)
                ok, points, group = geometry(test, labels, tuple(key))
                assert ok and check_positions(points, group, labels)
                found.update({candidate} if candidate in known else unused)
            else:
                assert admitted is False and key is None
                for offsets in eligible_offsets(test, labels):
                    ok, points, group = geometry(test, labels, offsets)
                    assert ok and not check_positions(points, group, labels)
            evaluated += 1
        assert fold["candidates"] == sorted(found) and not fold["unknown"]
        assert columns[index][role] == fold["observed"] and fold["observed"] in found
    return evaluated


def main():
    source = (HERE / "result.json").read_bytes()
    result = json.loads(source)
    assert result["corpus_sha256"] == sha(CORPUS.read_bytes())
    assert result["code_sha256"] == sha((HERE / "run.py").read_bytes())
    corpus = json.loads(CORPUS.read_bytes())
    data = corpus["full"]
    assert sum(map(len, data.values())) == 1036
    band = [[data["W1"][t], data["W1"][t+30], data["E2"][t+5], data["E2"][t+40]]
            for t in range(40, 49)]
    cases = result["cases"]
    assert band == cases["eyes"]["columns"]
    relabel = cases["relabel"]["key"]
    assert sorted(relabel) == list(range(Q))
    build = list(range(Q))
    random.Random(113001).shuffle(build)
    assert relabel == build
    assert [[relabel[x] for x in row] for row in band] == cases["relabel"]["columns"]
    for source_fold, renamed in zip(cases["eyes"]["folds"], cases["relabel"]["folds"], strict=True):
        assert sorted(relabel[x] for x in source_fold["candidates"]) == renamed["candidates"]
    for name in ("dense", "dispersed"):
        case = cases[name]
        key = case["key"]
        label_at = list(range(Q))
        random.Random(key["seed"]).shuffle(label_at)
        assert sha(bytes(label_at)) == key["chart_sha256"]
        chart = {label: i for i, label in enumerate(label_at)}
        for row, slot in zip(case["columns"], (0, 1, 2, 3, 4, 2, 5, 0, 4), strict=True):
            assert chart[row[0]] == key["base"][slot]
            assert [(chart[x] - chart[row[0]]) % Q for x in row[1:]] == key["offsets"]

    checks = {name: verify_case(case) for name, case in cases.items()}
    receipt = dict(status="PASS", tested_candidates=checks,
                   result_sha256=sha(source), audit_sha256=sha(Path(__file__).read_bytes()),
                   plan_sha256=sha((HERE / "PLAN.md").read_bytes()))
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
