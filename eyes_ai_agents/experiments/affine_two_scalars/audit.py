import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def read(name):
    return (HERE / name).read_bytes()


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    raw_tail = read("result.json")
    tail = json.loads(raw_tail)
    local = json.loads(read("extension.json"))
    assert tail["corpus_sha256"] == local["corpus_sha256"] == hashlib.sha256(data).hexdigest()
    assert tail["code_sha256"] == hashlib.sha256(read("run.py")).hexdigest()
    assert local["source_sha256"] == hashlib.sha256(read("extend.py")).hexdigest()
    assert local["tail_sha256"] == hashlib.sha256(raw_tail).hexdigest()
    rows = list(zip(*(full[panel][start:end] for panel, start, end in tail["spans"])))
    reproduced = set()
    pair_counts = {}
    # Independently build return-compatible schedules by multiplying
    # residuals, without primitive roots or count buckets.
    for a, b in itertools.combinations(range(1, Q), 2):
        powers_a = [pow(a, i, Q) for i in range(8)]
        powers_b = [pow(b, i, Q) for i in range(8)]
        if not any(powers_a[3 - n] * powers_b[n] % Q == 1 for n in range(4)):
            continue
        count = 0
        for bits in itertools.product((0, 1), repeat=12):
            if any(powers_a[j - i - sum(bits[i:j])] * powers_b[sum(bits[i:j])] % Q != 1
                   for i, j in tail["repeats"]):
                continue
            reproduced.add(tuple(b if bit else a for bit in bits))
            count += 1
        if count:
            pair_counts[(a, b)] = count
    assert pair_counts == {tuple(sorted(pair)): count for pair, count in tail["pairs"]}
    assert reproduced == {tuple(schedule) for schedule, *_ in tail["schedules"]}
    for schedule, status, result in tail["schedules"]:
        values = [1]
        for scale in schedule:
            values.append(values[-1] * scale % Q)
        if status == "fit":
            a, b, raw_chart = result
            chart = {int(k): v for k, v in raw_chart.items()}
            assert len(set(chart.values())) == len(chart)
            for mult, (ref, *others) in zip(values, rows):
                for label, factor in zip(others, (1, a, b, 0)):
                    assert chart[label] == (chart[ref] + mult * factor) % Q
            continue
        assert status == "formal collision"
        # Grow sets of symbolic offsets by repeated sweeps over all edges.
        # A duplicate offset at different labels implies a chart collision.
        edges = [(row[0], row[j + 1], tuple(v if i == j else 0 for i in range(3)))
                 for row, v in zip(rows, values) for j in range(3)]
        remaining = {label for row in rows for label in row}
        collision = False
        while remaining and not collision:
            positions = {min(remaining): (0, 0, 0)}
            before = 0
            while before != len(positions):
                before = len(positions)
                for x, y, vector in edges:
                    if x in positions and y not in positions:
                        positions[y] = tuple((c + d) % Q for c, d in zip(positions[x], vector))
                    if y in positions and x not in positions:
                        positions[x] = tuple((c - d) % Q for c, d in zip(positions[y], vector))
                if len(set(positions.values())) < len(positions):
                    collision = True
                    break
            remaining -= positions.keys()
        assert collision

    # Reuse the independent physical replay on the newly extended key.
    witness = local["witness"]
    assert witness["scales"] == [1, 1, 2, *(1 for _ in range(8)), 2]
    chart = {int(k): v for k, v in witness["chart"].items()}
    assert set(chart) == set(chart.values()) == set(range(Q))
    key = witness["replay_key"]
    for (A, _), scale in zip(key["updates"][3:15], witness["scales"]):
        assert A == [[scale, 0], [0, 1]]
    count = 0
    for (panel, start, end), state in zip(local["windows"], key["initial_states"]):
        for tick, expected in enumerate(full[panel][start:end]):
            x, y = state
            assert (chart[expected] - x) % Q == key["input_word"][tick]
            if tick < 22:
                ((a, b), (c, d)), (e, f) = key["updates"][tick]
                assert (a * d - b * c) % Q
                state = ((a * x + b * y - e) % Q, (c * x + d * y - f) % Q)
            count += 1
    assert count == 108
    print("PASS, all 1712 profiles resolved and 108 full-block ciphertext cells replayed")


if __name__ == "__main__":
    main()
