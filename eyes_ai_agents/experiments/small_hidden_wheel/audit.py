import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def constraints(copies, assignment):
    dual = []
    for i, j in itertools.combinations(range(5), 2):
        for t in range(1, min(len(copies[i]), len(copies[j]))):
            same = assignment[i] == assignment[j]
            merged = (4 <= t <= 15 and
                      {assignment[i], assignment[j]} == {assignment[0], assignment[4]})
            if not same and not merged:
                continue
            row = [0] * Q
            row[copies[i][t]] += 1
            row[copies[j][t]] -= 1
            row[copies[i][t - 1]] -= 1
            row[copies[j][t - 1]] += 1
            dual.append(row)
    return dual


def rank(rows):
    work = [[v % Q for v in row] for row in rows]
    n = 0
    for col in range(Q):
        pivot = next((i for i in range(n, len(work)) if work[i][col]), None)
        if pivot is None:
            continue
        work[pivot], work[n] = work[n], work[pivot]
        v = work[n]
        for i in range(n + 1, len(work)):
            if work[i][col]:
                scalar = work[i][col] * pow(v[col], -1, Q) % Q
                work[i][col:] = [(x - scalar * y) % Q for x, y in zip(work[i][col:], v[col:])]
        n += 1
    return n


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    original = (HERE / "result.json").read_bytes()
    case = json.loads(original)
    assert case["corpus_sha256"] == hashlib.sha256(raw).hexdigest()
    assert case["source_sha256"] == hashlib.sha256((HERE / "run.py").read_bytes()).hexdigest()
    copies = [full[panel][start:end] for panel, start, end in case["spans"]]
    # Every possible equality relation with the E1 and W1 starts in
    # distinct groups must be represented, independent of group names.
    expected = set()
    for assignment in itertools.product(range(5), repeat=5):
        if assignment[0] != assignment[4]:
            order = tuple(dict.fromkeys(assignment))
            expected.add(tuple(order.index(v) for v in assignment))
    assert expected == {tuple(v["groups"]) for v in case["outcomes"]}
    verified = 0
    for saved in case["outcomes"]:
        matrix = constraints(copies, saved["groups"])
        assert rank(matrix) == saved["rank"]
        if saved["collision"] is not None:
            x, y = saved["collision"]
            assert x != y
            forced = [0] * Q
            forced[x], forced[y] = 1, -1
            assert rank([*matrix, forced]) == saved["rank"]
            verified += 1
    # A direct two-state certificate using four of the five rows.
    a, b, c = (dict(zip(copies[0][3:16], copies[i][3:16])) for i in (1, 2, 3))
    assert a[b[19]] == 9 and b[a[19]] == 63
    assert all(v != w for v, w in zip(copies[0][2:3], copies[4][2:3]))
    assert copies[0][3:16] == copies[4][3:16]

    witness = case["key"]
    chart = {int(x): y for x, y in witness["chart"].items()}
    labels = {value: label for label, value in chart.items()}
    assert set(labels) == set(chart) == set(range(Q))
    table, width = witness["steps"], witness["width"]
    count = len(table)
    assert width == len(witness["inputs"]) == 23
    assert set(witness["inputs"]) == set(range(width))
    assert all(width <= s <= Q - width for row in table for s in row)
    taken = 0
    for ciphertext, start, group in zip(copies, witness["anchors"], witness["groups"]):
        x, h = start, group
        for input_, ciph in zip(witness["inputs"], ciphertext):
            assert (chart[ciph] - x) % Q == input_
            assert labels[(x + input_) % Q] == ciph
            next_x = (x + table[h][input_]) % Q
            shift = input_ == witness["trigger"]
            next_h = (h + shift) % count
            recovered_h = (next_h - shift) % count
            assert recovered_h == h and (next_x - table[recovered_h][input_]) % Q == x
            x, h = next_x, next_h
            taken += 1
    assert taken == 108
    for input_ in range(width):
        permuted = {((h + (input_ == witness["trigger"])) % count,
                     (x + table[h][input_]) % Q)
                    for h, x in itertools.product(range(count), range(Q))}
        assert len(permuted) == Q * count
    plant_base = [t * 28 % Q for t in range(23)]
    plant_other = [(v + (1 if i < 3 else 0)) % Q for i, v in enumerate(plant_base)]
    plant_copies = [plant_base, [(v + 20) % Q for v in plant_base],
                    [(v + 7) % Q for v in plant_other], [(v + 41) % Q for v in plant_other], plant_other[:16]]
    assert all(sum(v * i for i, v in enumerate(row)) % Q == 0
               for row in constraints(plant_copies, (0, 0, 1, 1, 1)))
    receipt = {"corpus_sha256": case["corpus_sha256"],
               "result_sha256": hashlib.sha256(original).hexdigest(),
               "audit_code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "witness_key_sha256": hashlib.sha256(json.dumps(witness, sort_keys=True).encode()).hexdigest(),
               "partitions": len(expected), "verified_chart_collisions": verified,
               "verified_replay_cells": taken, "observed_local_minimum_states": count,
               "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("PASS.", len(expected), "partitions,", verified, "collisions and", taken, "local cells.")


if __name__ == "__main__":
    main()
