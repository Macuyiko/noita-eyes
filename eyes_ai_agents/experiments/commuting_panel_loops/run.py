from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_reads.run import runs


def compose(left, right):
    return {a: right[b] for a, b in left.items() if b in right}


def search(edges, names, cap=200000):
    walks = 0
    outgoing = defaultdict(list)
    for i, edge in enumerate(edges):
        outgoing[edge["from"]].append(i)
    for start in names:
        paths = [(start, (), {x: x for x in range(83)})]
        loops = []
        seen = set()
        for depth in range(1, 4):
            next_paths = []
            for panel, path, mapping in paths:
                for i in outgoing[panel]:
                    walks += 1
                    if walks > cap:
                        return dict(status="UNKNOWN_CAP", walks=walks)
                    edge = edges[i]
                    hit = compose(mapping, edge["map"])
                    if len(hit) < 2 or all(a == b for a, b in hit.items()) and edge["to"] == start:
                        continue
                    route = path + (i,)
                    if edge["to"] == start:
                        identity = tuple(sorted(hit.items()))
                        if identity not in seen:
                            for earlier, other in loops:
                                for c in sorted(hit.keys() & other.keys()):
                                    a, b = hit[c], other[c]
                                    if a in other and b in hit and other[a] != hit[b]:
                                        return dict(status="COLLISION", panel=start, left=route,
                                                    right=earlier, seed=c, ends=[other[a], hit[b]],
                                                    walks=walks)
                            seen.add(identity)
                            loops.append((route, hit))
                    if depth < 3:
                        next_paths.append((edge["to"], route, hit))
            paths = next_paths
    return dict(status="NO_SQUARE", walks=walks)


def collect(rows, groups, omitted):
    label = {(n, t + 1): i for i, group in enumerate(groups) for n, t in group}
    edges = []
    for a, b, lo, hi, delta in runs(rows, groups):
        pairs = [(t, t + delta) for t in range(lo, hi) if label[a, t] not in omitted]
        mapping = {rows[a][t]: rows[b][u] for t, u in pairs}
        inverse = {rows[b][u]: rows[a][t] for t, u in pairs}
        assert all(inverse[y] == x for x, y in mapping.items())
        if len(mapping) >= 2:
            edges.append(dict(window=[a, b, lo, hi, delta], reverse=False,
                              **{"from": a, "to": b, "map": mapping}))
            edges.append(dict(window=[a, b, lo, hi, delta], reverse=True,
                              **{"from": b, "to": a, "map": inverse}))
    return edges


def main():
    shifts = [1, 2, 3]
    orders = {"a": [0, 3, 2, 4, 1], "b": [2, 3, 4, 0, 1]}
    planted = [{"from": a, "to": b, "map": {orders[a][j]: orders[b][(j + s) % 5]
                for j in range(5)}} for a in orders for b in orders for s in shifts]
    assert search(planted, orders)["status"] == "NO_SQUARE"
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json"]
    corpus, policy, gates = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len, rows.values())) == 1036
    results = {}
    for item in policy["policies"]:
        name, groups = item["name"], item["groups"]
        label = {(n, t + 1): i for i, g in enumerate(groups) for n, t in g}
        omitted = {label["E4", t] for c in gates["cases"] for t in c["cover"]} if name == "full139" else set()
        edges = collect(rows, groups, omitted)
        answer = search(edges, rows)
        results[name] = dict(answer=answer, edges=edges, omitted=sorted(omitted))
        print(name, answer)
    files += ["experiments/commuting_panel_loops/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switched_reads/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=results)) + "\n")


if __name__ == "__main__":
    main()
