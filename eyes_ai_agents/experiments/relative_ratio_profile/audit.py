"""Replay recorded charts and independently certify the failed local endpoints."""

import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
INVERSE = [0] + [next(b for b in range(1, P) if a * b % P == 1) for a in range(1, P)]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def cells(rows, text):
    return [
        (*row[i-2:i+1], letter)
        for row, source in zip(rows, text, strict=True)
        for i, letter in enumerate(source, 4)
    ]


def ratio(chart, a, b, c):
    return (chart[c] - chart[b]) * INVERSE[(chart[b] - chart[a]) % P] % P


def fit(chart, train):
    buckets = defaultdict(Counter)
    for a, b, c, letter in train:
        buckets[ratio(chart, a, b, c)][letter] += 1
    table = {r: max(sorted(counts), key=counts.get) for r, counts in buckets.items()}
    return sum(buckets[r][letter] for r, letter in table.items()), table


@njit
def best_neighbor(chart, tuples, num_letters, inverse):
    best = 0
    for a in range(2, 83):
        for b in range(a+1, 83):
            chart[a], chart[b] = chart[b], chart[a]
            counts = np.zeros((83, num_letters), dtype=np.int32)
            for x, y, z, j in tuples:
                code = (chart[z] - chart[y]) * inverse[(chart[y] - chart[x]) % 83] % 83
                counts[code, j] += 1
            score = 0
            for row in counts:
                score += row.max()
            best = max(best, score)
            chart[a], chart[b] = chart[b], chart[a]
    return best


def check_endpoint(record, truth, train, reserve):
    chart = record["chart"]
    assert sorted(chart) == list(range(P)) and chart[:2] == [0, 1]
    score, table = fit(chart, train)
    assert score == record["score"]
    assert sum(table.get(ratio(chart, a, b, c)) == x for a, b, c, x in reserve) == record["reserve"]
    assert sum(a == b for a, b in zip(chart, truth, strict=True)) == record["equal_ranks"]
    assert digest(bytes(chart)) == record["chart_sha256"]
    assert digest(json.dumps(sorted(table.items())).encode()) == record["table_sha256"]


def check_trace(record, initial, train):
    assert initial == record["initial"]
    assert len(record["steps"]) < 64
    score, _ = fit(initial, train)
    assert score == record["initial_score"]
    for a, b, gain in record["steps"]:
        assert 2 <= a < b < P and gain > 0
        initial[a], initial[b] = initial[b], initial[a]
        new, _ = fit(initial, train)
        assert new - score == gain
        score = new
    assert initial == record["chart"]


def main():
    result_bytes = (HERE/"result.json").read_bytes()
    cycles_bytes = (HERE/"cycles.json").read_bytes()
    result, cycles = json.loads(result_bytes), json.loads(cycles_bytes)
    for path, sha in result["hashes"].items():
        assert digest((ROOT/path).read_bytes()) == sha
    assert cycles["original_sha256"] == digest(result_bytes)
    assert cycles["code_sha256"] == digest((HERE/"cycles.py").read_bytes())
    assert result["seeds"] == 16 and result["proposals"] == 250_000
    assert list(result["results"]) == list(result["fixtures"]) == ["plant-first", "plant-second"]

    target = json.loads((ROOT/"data/corpus.json").read_bytes())
    lengths = [len(target["full"][name]) for name in target["names"]]
    assert len(lengths) == 9 and sum(lengths) == 1036
    original = json.loads((ROOT/"experiments/chart_free_relative_source/result.json").read_bytes())["plants"]["ratio"]
    assert result["fixtures"]["plant-first"] == dict(
        chart=original["chart"], rows=original["rows"], text=original["truth"]["plaintext"]
    )
    assert result["fixtures"]["plant-second"]["chart"] == random.Random(114551).sample(range(P), P)
    checked_charts = steps = neighborhoods = 0
    summary = {}
    gates = []
    for j, (name, fixture) in enumerate(result["fixtures"].items()):
        rows, source, chart = fixture["rows"], fixture["text"], fixture["chart"]
        assert list(map(len, rows)) == lengths
        assert list(map(len, source)) == [n-4 for n in lengths]
        assert all(a != b for row in rows for a, b in zip(row, row[1:]))
        truth = [(x-chart[0]) * INVERSE[(chart[1]-chart[0]) % P] % P for x in chart]
        assert {x for row in rows for x in row} == set(range(P))
        report = result["results"][name]
        assert truth == report["truth"]
        train = sorted(set(cells(rows[:7], source[:7])))
        reserve = cells(rows[7:], source[7:])
        assert len(train) == report["train"] and len(reserve) == report["reserve"] == 226
        score, full_table = fit(truth, set(train + reserve))
        assert score == len(set(train + reserve))
        _, train_table = fit(truth, train)
        check_endpoint(report["planted"], truth, train, reserve)
        checked_charts += 1
        assert len(report["blind"]) == 16 and len(report["near"]) == 20
        for i, record in enumerate(report["blind"]):
            seed = 114570 + 1000*j + i
            initial = [0, 1, *random.Random(seed).sample(range(2, P), 81)]
            assert seed == record["seed"] and initial == record["initial"]
            start, best, accepted = record["metrics"]
            assert start == fit(initial, train)[0] and start <= best == record["score"]
            assert 0 <= accepted <= result["proposals"]
            check_endpoint(record, truth, train, reserve)
            checked_charts += 1
        gates.append(any(r["equal_ranks"] == P and r["reserve"] == len(reserve) for r in report["blind"]))
        for i, record in enumerate(report["near"]):
            radius = (1, 2, 4, 8, 16)[i//4]
            moved = random.Random(114570 + 1000*j + radius*101 + i%4).sample(range(2, P), 2*radius)
            assert moved == record["swaps"] and radius == record["radius"]
            initial = truth.copy()
            for a, b in zip(moved[::2], moved[1::2], strict=True):
                initial[a], initial[b] = initial[b], initial[a]
            check_trace(record, initial, train)
            check_endpoint(record, truth, train, reserve)
            assert record["score"] == len(train) and record["equal_ranks"] == P
            checked_charts += 1
            steps += len(record["steps"])
        alphabet = sorted({x for _, _, _, x in train})
        numeric = np.array([(*t, alphabet.index(x)) for *t, x in train], dtype=np.int64)
        group = cycles["cases"][name]
        assert len(group) == 8
        for i, record in enumerate(group):
            size = (32, 48)[i//4]
            seed = 114590 + 1000*j + size*10 + i%4
            moved = random.Random(seed).sample(range(2, P), size)
            assert moved == record["order"] and seed == record["seed"]
            initial = truth.copy()
            for a, b in zip(moved, moved[1:]+moved[:1], strict=True):
                initial[a] = truth[b]
            check_trace(record, initial, train)
            check_endpoint(record, truth, train, reserve)
            if record["score"] != len(train):
                neighbors = best_neighbor(np.array(record["chart"]), numeric, len(alphabet), np.array(INVERSE))
                assert neighbors <= record["score"]
                neighborhoods += 1
            checked_charts += 1
            steps += len(record["steps"])
        best = max(report["blind"], key=lambda r: r["score"])
        summary[name] = dict(
            blind=[best[k] for k in ("score", "equal_ranks", "reserve")],
            planted_reserve=report["planted"]["reserve"],
            codes_absent_in_training=sorted(full_table.keys()-train_table.keys()),
            cycles=[[r["equal_ranks"], r["reserve"]] for r in group],
        )
    assert result["gate"] == all(gates) is False
    payload = dict(
        status="PASS", result_sha256=digest(result_bytes), cycles_sha256=digest(cycles_bytes),
        audit_sha256=digest(Path(__file__).read_bytes()), endpoints=checked_charts,
        accepted_transpositions=steps, terminal_neighborhoods=neighborhoods,
        independently_scored_terminal_neighbors=neighborhoods*len(list(combinations(range(2, P), 2))),
        summary=summary,
    )
    (HERE/"audit.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload))


if __name__ == "__main__":
    main()
