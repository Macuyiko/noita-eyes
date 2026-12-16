from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here / "result.json").read_bytes())
for name, digest in saved["hashes"].items():
    assert sha256((root / name).read_bytes()).hexdigest() == digest
rows = json.loads((root / "data/corpus.json").read_bytes())["full"]
windows = json.loads((root / "experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
allowed = set(saved["shifts"])
assert len(allowed) == 37


def score(key, panels, gap, trim):
    slots = [{x: i for i, x in enumerate(block)} for block in key]
    assert len(slots) == 83
    for b, block in enumerate(slots):
        assert set(block) == set(range(83)) - {b}
    codes = {}
    for name, row in panels.items():
        assert row[1:3] == [66, 5]
        state = (66, 5)
        for t in range(3, len(row)):
            a, b = state
            c = row[t]
            older = [x for x in range(83) if x != b].index(a)
            shift = (slots[b][c] - older) % 82
            assert shift in allowed
            emitted = key[b][(older + shift) % 82]
            assert emitted == c
            state = b, emitted
            codes[name, t] = shift
    assert len(codes) == 1009
    groups = [(((a, p+d), (b, q+d)), trim and (i in (1, 2) or d == 0))
              for i, (a, p, b, q, n) in enumerate(windows) for d in range(n)]
    for d in range(24):
        w = d + 2 * (d >= gap)
        groups.append(((("E2", 45+d), ("E2", 80+d), ("W1", 40+w), ("W1", 70+w)),
                       trim and d == 0))
    outcomes = [(reserve, len({codes[cell] for cell in cells}) == 1)
                for cells, reserve in groups]
    assert all(passed for reserve, passed in outcomes if not reserve)
    assert sum(reserve for reserve, _ in outcomes) == (66 if trim else 0)
    return sum(reserve and passed for reserve, passed in outcomes)


for key in (saved["plant"]["key"], saved["generator"]):
    score(key, saved["plant_rows"], 11, False)
scores = []
assert len({tuple(r["mapping"]) for r in saved["results"]}) == 13
for i, result in enumerate(saved["results"]):
    mapping = result["mapping"]
    assert sorted(mapping) == list(range(83)) and mapping[5] == 5 and mapping[66] == 66
    assert i or mapping == list(range(83))
    panels = {name: [mapping[x] for x in row] for name, row in rows.items()}
    pair = []
    for gap in (11, 12):
        case = result["cases"][str(gap)]
        if "key" not in case:
            pair.append(None)
            continue
        key = case["key"]
        assert sha256(json.dumps(key, separators=(",", ":")).encode()).hexdigest() == case["key_sha256"]
        pair.append(score(key, panels, gap, True))
    scores.append(pair)
    print(i, pair)
(here / "audit.json").write_text(json.dumps(scores) + "\n")
