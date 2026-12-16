import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
LIMIT = (1 << Q) - 1


def sha(data):
    return hashlib.sha256(data).hexdigest()


def audit_pair_census(full, census):
    for frame, skip in (("ordinary", 0), ("external", 1)):
        reference = census["frames"][frame]
        lags = {j - i for row in full.values() for i, j in itertools.combinations(range(skip, len(row)), 2)
                if row[i] == row[j]}
        assert lags == set(map(int, reference["lags"]))
        for key, (panel, i, j, c) in reference["lags"].items():
            assert i >= skip and j - i == int(key) and full[panel][i] == full[panel][j] == c
        found = {}
        for a, b in itertools.combinations(range(1, Q), 2):
            best, states = 1, 1
            for depth in range(1, max(lags) + 1):
                states = ((states << a) | (states >> (Q - a)) |
                          (states << b) | (states >> (Q - b))) & LIMIT
                if depth in lags:
                    minimum = (states & -states).bit_length() - 1
                    maximum = states.bit_length() - 1
                    best = max(best, 1 + min(minimum, Q - maximum))
            cap = min(a, Q - b)
            if best <= cap:
                found[a, b] = [best, cap]
        assert found == {(a, b): [low, high] for a, b, low, high, *_ in reference["candidates"]}


def check_witness(copies, groups, key, pair=None):
    chart = {int(c): rank for c, rank in key["chart"].items()}
    assert set(chart) == set(chart.values()) == set(range(Q))
    bits = {int(g): row for g, row in key["bits"].items()}
    assert all(bit in (0, 1) for row in bits.values() for bit in row)
    assert all(bits[groups[0]][t] == bits[groups[4]][t] for t in range(3, 15))
    checked = 0
    if pair:
        p = key["inputs"]
        assert set(p) == set(range(23))
        assert len(p) == 23
        assert 23 <= pair[0] < pair[1] <= Q - 23
        step_table = {}
        for row, group in zip(copies, groups):
            x = (chart[row[0]] - p[0]) % Q
            for tick, symbol in enumerate(row):
                assert (chart[symbol] - x) % Q == p[tick]
                if tick < len(row) - 1:
                    step = pair[bits[group][tick]]
                    assert step_table.setdefault((group, p[tick]), step) == step
                    x = (x + step) % Q
                    assert (x - step) % Q == (chart[symbol] - p[tick]) % Q
                checked += 1
    else:
        for row, group in zip(copies, groups):
            for t in range(len(row) - 1):
                jump = chart[row[t + 1]] - chart[row[t]]
                baseline = chart[copies[0][t + 1]] - chart[copies[0][t]]
                assert (jump - baseline - bits[group][t] + bits[0][t]) % Q == 0
                checked += 1
    return checked


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    files = {name: (HERE / name).read_bytes() for name in ("result.json", "lag.json", "physical.json")}
    initial, lag, physical = (json.loads(payload) for payload in files.values())
    assert initial["corpus_sha256"] == lag["corpus_sha256"] == physical["corpus_sha256"] == sha(data)
    assert initial["source_sha256"] == sha((HERE / "run.py").read_bytes())
    assert lag["code_sha256"] == sha((HERE / "lag.py").read_bytes())
    assert physical["source_sha256"] == sha((HERE / "physical.py").read_bytes())
    assert physical["lag_sha256"] == sha(files["lag.json"])
    assert physical["precursor_sha256"] == sha(files["result.json"])
    audit_pair_census(full, lag)
    copies = [full[panel][i:j] for panel, i, j in initial["spans"]]
    positive = initial["control"]
    plant = check_witness(positive["copies"], positive["groups"], positive["fit"]["witness"],
                          initial["physical_pair"])
    witnesses = [check_witness(copies, groups, test["witness"])
                 for groups, test in initial["normalized"] if test["witness"]]
    final = physical["key"]
    physical_cells = check_witness(copies, final["groups"], final, final["pair"]) if final else 0
    record = {"corpus_sha256": sha(data), "audit_code_sha256": sha(Path(__file__).read_bytes()),
              "inputs_sha256": {name: sha(payload) for name, payload in files.items()},
              "all_pair_censuses_rechecked": True, "verified_normalized_witnesses": witnesses,
              "plant_replay_cells": plant, "target_physical_replay_cells": physical_cells,
              "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("PASS.", len(witnesses), "normalized witnesses,", plant, "plant cells and", physical_cells, "target cells.")


if __name__ == "__main__":
    main()
