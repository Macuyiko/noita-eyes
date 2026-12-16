import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/exception_bridge/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest


def replay(rows, begin, end, result, width):
    layouts = {}
    keys = {}
    read = {}
    hids = set(result["hidden"])
    assert len(hids) == 2
    for n, start in begin.items():
        initial = result["starts"][n]
        assert sorted(initial) == list(range(width))
        deck = sorted(range(width), key=initial.__getitem__)
        layouts[n, start] = deck[:]
        assert len(result["operations"][n]) == end[n] - start
        for raw, (h, dest, p, q) in enumerate(result["operations"][n], start):
            assert deck[h] == rows[n][raw] and h not in hids and dest in hids
            assert 0 <= p <= q < width and not {p, q} & {h, dest}
            assert keys.setdefault(h, (dest, p, q)) == (dest, p, q)
            read[n, raw] = h
            deck[h], deck[dest] = deck[dest], deck[h]
            deck[p], deck[q] = deck[q], deck[p]
            layouts[n, raw + 1] = deck[:]
    if result.get("exceptional") is not None:
        rare = result["exceptional"]
        assert all(dst == result["hidden"][0 if head == rare else 1]
                   for head, (dst, _, _) in keys.items())
    return layouts, keys, read


toy = {n: [0, 1, 4] for n in ("a", "b", "c")}
replay(toy, {n: 0 for n in toy}, {n: 3 for n in toy}, report["fixture"], 6)
replay({"a": [0, 1, 4]}, {"a": 0}, {"a": 3}, report["special"], 6)
rows = load("data/corpus.json")["full"]
policies = load("experiments/xgak_policy_closure/result.json")["policies"]
groups = next(p["groups"] for p in policies if p["name"] == "full139")
repair, = [a for a in load("experiments/single_group_repairs/result.json")["answers"]
           if a["common"]["status"] == "NO_COLLISION"]
groups = [g for i, g in enumerate(groups) if i != repair["group"]] + repair["parts"]
label = {(n, t + 1): i for i, group in enumerate(groups) for n, t in group}
for side, boundary in (("left", report["begin"]), ("right", report["end"])):
    for a, b, lo, hi, d in report[side]:
        assert boundary[a] + d == boundary[b]
        assert (boundary[a] == hi if side == "left" else boundary[a] >= lo)
        assert all(label[a, t] == label[b, t + d] for t in range(lo, hi))
result = report["result"]
if result["status"] == "sat":
    layouts, keys, read = replay(rows, report["begin"], report["end"], result, 83)
    for side, boundary in (("left", report["begin"]), ("right", report["end"])):
        for a, b, lo, hi, d in report[side]:
            relation = dict(zip(layouts[a, boundary[a]], layouts[b, boundary[b]]))
            assert all(relation[rows[a][t]] == rows[b][t + d] for t in range(lo, hi))
    by_label = {}
    for cell, head in read.items():
        if cell in label:
            assert by_label.setdefault(label[cell], head) == head
    assert result["exceptional"] == read["E4", 67]
    h0, h1 = result["hidden"]
    a, b = read["E4", 68], read["E5", 69]
    assert keys[read["E4", 67]][0] == h0
    assert layouts["E4", 68][h1] == 38 and layouts["E4", 68][b] == 62
    assert keys[a][0] == keys[b][0] == h1 and a != b
    assert all(keys[h][1] != keys[h][2] for h in (a, b))
    assert (h0 in keys[a][1:]) != (h0 in keys[b][1:])
print("PASS: physical fixture, raw alignments and any saved bridge witness")
print(result["status"], result.get("reason"))

baseline = load("experiments/three_panel_seam/result.json")
for key in ("begin", "end", "left", "right"):
    assert report[key] == baseline[key]
adj = {}
for a, b, lo, hi, d in report["left"]:
    for t in range(lo, hi):
        x, y = (a, rows[a][t]), (b, rows[b][t + d])
        adj.setdefault(x, set()).add(y)
        adj.setdefault(y, set()).add(x)
for a, b, lo, hi, d in report["right"]:
    for t in range(lo, hi):
        adj.setdefault((a, rows[a][t]), set())
        adj.setdefault((b, rows[b][t + d]), set())
for n in report["begin"]:
    for c in rows[n][report["begin"][n]:report["end"][n]]:
        adj.setdefault((n, c), set())
for card in (38, 62):
    adj.setdefault(("E4", card), set())
assert result["represented"] == {n: sum(panel == n for panel, _ in adj) for n in report["begin"]}
unknown = 0
while adj:
    todo = [next(iter(adj))]
    component = set()
    while todo:
        node = todo.pop()
        if node in adj:
            component.add(node)
            todo.extend(adj.pop(node))
    assert len({n for n, _ in component}) == len(component)
    unknown += all(n != "E4" for n, _ in component)
assert result["initial_variables"] == unknown
print("PASS: independent starting-slot contraction and identical bridge scope")
