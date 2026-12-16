import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())


def replay(rows, begin, end, answer, width):
    snapshots = {}
    key = {}
    footprint = set(answer["hidden"])
    swaps = 0
    for n, lo in begin.items():
        positions = answer["starts"][n]
        assert sorted(positions) == list(range(width))
        deck = sorted(range(width), key=positions.__getitem__)
        snapshots[n, lo] = deck[:]
        assert len(answer["operations"][n]) == end[n] - lo
        for i, (h, d, p, q) in enumerate(answer["operations"][n], lo):
            assert deck[h] == rows[n][i] and h not in answer["hidden"]
            assert d in answer["hidden"] and not {h, d} & {p, q}
            assert key.setdefault(h, (d, p, q)) == (d, p, q)
            footprint.add(h)
            if p != q:
                swaps += 1
                footprint.update((p, q))
            deck[h], deck[d] = deck[d], deck[h]
            deck[p], deck[q] = deck[q], deck[p]
        snapshots[n, end[n]] = deck
    return snapshots, footprint, swaps


report = load("experiments/w4_quotient_bridge/result.json")
for p, digest in report["hashes"].items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == digest
toy = {"a": [0, 1, 4], "b": [0, 1, 4]}
replay(toy, {n: 0 for n in toy}, {n: 3 for n in toy}, report["fixture"], 6)
rows = load("data/corpus.json")["full"]
bridge = load("experiments/w4_bridge_support/result.json")
begin, end = report["begin"], report["end"]
assert list(begin.values()) == bridge["left"] and list(end.values()) == bridge["right"]
groups = load("experiments/seam_retained/result.json")["outcomes"]["retained"]["groups"]
scope = {(n, t) for n, start in begin.items() for t in range(start, end[n])}
assert all(len({(n, t + 1) for n, t in g} & scope) <= 1 for g in groups)
assert set(report["results"]) == {"7"}
named = {14, *rows["W4"][67:71]}
for window in (bridge["before"], bridge["after"]):
    a, b, lo, hi, d = window
    assert a == "W4"
    named.update(rows[a][lo:hi])
assert report["physical"][:report["named_count"]] == sorted(named)
assert len(named) == 44 and len(report["physical"]) == 49
required = {14, 21, 57} | set(map(int, bridge["moved"]))
assert len(required) == 18 and required <= named
assert set(report["physical"][44:]).isdisjoint(named)
for count, result in report["results"].items():
    print(count, result["status"], result.get("reason"))
    if result["status"] != "sat":
        continue
    decks, slots, swaps = replay(rows, begin, end, result, 83)
    assert swaps == int(count) and len(slots) >= 20
    assert slots <= set(report["physical"])
    assert set(map(int, bridge["moved"])) <= slots and 14 in result["hidden"]
    for key, boundary in (("before", begin), ("after", end)):
        a, b, lo, hi, d = bridge[key]
        relative = dict(zip(decks[a, boundary[a]], decks[b, boundary[b]]))
        assert all(relative[rows[a][t]] == rows[b][t + d] for t in range(lo, hi))
print("PASS: raw scope, absence of internal group ties and physical replay")
