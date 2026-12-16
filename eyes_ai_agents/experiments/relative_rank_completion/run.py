"""Exact known-source step-ratio completion given some pinned ranks."""

import hashlib
import json
import random
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
FIXTURE = HERE.parent / "relative_ratio_profile/result.json"
P = 83
CAP = 20_000
INV = np.array([0] + [pow(x, -1, P) for x in range(1, P)])


@njit
def trial(chart, triples):
    table = np.full(P, -1, np.int16)
    newly_closed = np.empty((P, len(triples)), np.int16)
    count = np.zeros(P, np.int16)
    for i, (a, b, c, letter) in enumerate(triples):
        x, y, z = chart[a], chart[b], chart[c]
        if x >= 0 and y >= 0 and z >= 0:
            code = (z-y)*INV[(y-x) % P] % P
            if table[code] != -1 and table[code] != letter:
                return 1, count, np.zeros((P, P), np.bool_)
            table[code] = letter
            continue
        if x < 0 and (y >= 0 or a == b) and (z >= 0 or a == c):
            label = a
        elif y < 0 and x >= 0 and z >= 0:
            label = b
        elif z < 0 and x >= 0 and y >= 0:
            label = c
        else:
            continue
        newly_closed[label, count[label]] = i
        count[label] += 1
    free = np.ones(P, np.bool_)
    for r in chart:
        if r >= 0:
            free[r] = False
    domains = np.zeros((P, P), np.bool_)
    marks = np.zeros(P, np.int32)
    letters = np.empty(P, np.int16)
    mark = 0
    for label in range(P):
        if chart[label] >= 0:
            continue
        for r in range(P):
            if not free[r]:
                continue
            chart[label] = r
            mark += 1
            valid = True
            for i in newly_closed[label, :count[label]]:
                a, b, c, letter = triples[i]
                x, y, z = chart[a], chart[b], chart[c]
                code = (z-y)*INV[(y-x) % P] % P
                if ((table[code] >= 0 and table[code] != letter)
                        or (marks[code] == mark and letters[code] != letter)):
                    valid = False
                    break
                marks[code], letters[code] = mark, letter
            domains[label, r] = valid
        chart[label] = -1
    return 0, count, domains


@njit
def visit(chart, triples, solutions, totals, cap):
    if totals[0] >= cap or totals[1] >= 2:
        return
    totals[0] += 1
    fail, incidence, domains = trial(chart, triples)
    if fail:
        return
    selected, smallest, largest = -1, P+1, -1
    for label in range(P):
        if chart[label] >= 0:
            continue
        size = domains[label].sum()
        if size == 0:
            return
        if size < smallest or (size == smallest and incidence[label] > largest):
            selected, smallest, largest = label, size, incidence[label]
    if selected == -1:
        solutions[totals[1]] = chart
        totals[1] += 1
        return
    for r in range(P):
        if domains[selected, r]:
            chart[selected] = r
            visit(chart, triples, solutions, totals, cap)
            if totals[0] >= cap or totals[1] >= 2:
                break
    chart[selected] = -1


@njit(parallel=True)
def search(partial, triples, cap):
    solutions = np.full((len(partial), 2, P), -1, np.int16)
    totals = np.zeros((len(partial), 2), np.int32)
    for i in prange(len(partial)):
        visit(partial[i].copy(), triples, solutions[i], totals[i], cap)
    return solutions, totals


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def records(rows, source):
    return [
        (*row[t-2:t+1], letter)
        for row, text in zip(rows, source, strict=True)
        for t, letter in enumerate(text, 4)
    ]


def prepare(fixture):
    rows, source = fixture["rows"], fixture["text"]
    train = sorted(set(records(rows[:7], source[:7])))
    alphabet = sorted({x for _, _, _, x in train})
    triples = np.array([(*abc, alphabet.index(x)) for *abc, x in train], np.int16)
    return train, records(rows[7:], source[7:]), triples


def evaluate(chart, train, reserve):
    def code(a, b, c):
        return int((chart[c]-chart[b])*INV[(chart[b]-chart[a]) % P] % P)

    table = {}
    for a, b, c, char in train:
        r = code(a, b, c)
        assert table.setdefault(r, char) == char
    decoded = [table.get(code(a, b, c)) for a, b, c, _ in reserve]
    actual = [x for _, _, _, x in reserve]
    return dict(
        covered=sum(x is not None for x in decoded),
        correct=sum(x == y for x, y in zip(decoded, actual, strict=True)),
        chart_sha256=hashlib.sha256(bytes(chart)).hexdigest(),
        train_table_sha256=hashlib.sha256(json.dumps(sorted(table.items())).encode()).hexdigest(),
    )


def root(chart, triples):
    fail, _, domains = trial(np.array(chart, np.int16), triples)
    return dict(conflict=bool(fail),
                domains={i: np.flatnonzero(domains[i]).tolist()
                         for i, r in enumerate(chart) if r < 0} if not fail else {})


def main():
    set_num_threads(12)
    data = json.loads(CORPUS.read_bytes())
    source = json.loads(FIXTURE.read_bytes())
    lengths = [len(data["full"][x]) for x in data["names"]]
    assert sum(lengths) == 1036
    output = {}
    for j, (name, fixture) in enumerate(source["fixtures"].items()):
        assert list(map(len, fixture["rows"])) == lengths
        truth = source["results"][name]["truth"]
        train, reserve, triples = prepare(fixture)
        cases = []
        for count in (24, 32, 40, 48):
            for k in range(3):
                seed = 114600 + 100*j + k
                labels = [0, 1, *random.Random(seed).sample(range(2, P), count-2)]
                partial = [truth[i] if i in labels else -1 for i in range(P)]
                entry = dict(count=count, seed=seed, labels=labels, root=root(partial, triples))
                decoys = []
                for i in range(4):
                    rng = random.Random(seed*10+i+count*100)
                    ranks = [truth[x] for x in labels[2:]]
                    rng.shuffle(ranks)
                    wrong = partial.copy()
                    for x, r in zip(labels[2:], ranks, strict=True):
                        wrong[x] = r
                    decoys.append(root(wrong, triples))
                entry["decoys"] = decoys
                cases.append((partial, entry))
        solutions, totals = search(np.array([p for p, _ in cases], np.int16), triples, CAP)
        output[name] = []
        for (_, entry), pair, (nodes, found) in zip(cases, solutions, totals, strict=True):
            charts = pair[:found].tolist()
            status = "MULTIPLE" if found == 2 else "UNKNOWN" if nodes == CAP else "UNIQUE" if found else "EMPTY"
            entry.update(status=status, nodes=int(nodes), charts=charts,
                         reserve=[evaluate(q, train, reserve) for q in charts])
            if status == "UNIQUE":
                assert charts == [truth]
            assert status != "EMPTY"
            output[name].append(entry)
            print(name, entry["count"], entry["seed"], status, nodes, flush=True)
    payload = dict(cap=CAP, hashes={str(p.relative_to(ROOT)): digest(p)
                                  for p in (CORPUS, FIXTURE, Path(__file__), HERE/"PLAN.md")},
                   results=output)
    (HERE/"result.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
