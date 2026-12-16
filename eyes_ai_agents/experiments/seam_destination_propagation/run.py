from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from
from experiments.switched_symbol_classes.run import close
from experiments.involution_shuffle.run import close_inverse


def colors(nodes, edges):
    graph = defaultdict(set)
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    used = {}
    bins = []
    for start in sorted(nodes):
        if start in used:
            continue
        used[start] = 0
        todo = [start]
        sides = [[], []]
        while todo:
            a = todo.pop()
            sides[used[a]].append(a)
            for b in sorted(graph[a]):
                if b not in used:
                    used[b] = 1 - used[a]
                    todo.append(b)
                elif used[b] == used[a]:
                    return None
        bins.extend(side for side in sides if side)
    return bins


def analyze(rows, groups, base, seam, pattern):
    state = {(n, t): i for i, (n, t) in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    size = len(state) * 83

    def emitted(n, t):
        return 83 * state[n, t] + rows[n][t]

    def post(n, t):
        return emitted(n, t) + 83

    read = [emitted(n, t) for n, row in rows.items() for t in range(len(row))]
    dest = [r + 83 for r in read]
    first, left, right = seam
    groups = [list(map(tuple, g)) for g in groups]
    anchors = [(x, y) for x, y, _ in base]
    anchors.extend((emitted(*g[0]), emitted(*c)) for g in groups for c in g[1:])
    same = (left, right) if pattern == "both_other" else (first, left)
    anchors.append(same)
    different = (first, right)
    history = []
    for _ in range(8):
        result = close(rows, groups, 83, anchors, [])
        if result["status"] != "NO_COLLISION":
            return dict(status=result["status"], history=history, closure=result)
        steps = [[(state[c], state[c] + 1) for c in g] for g in groups]
        inv = close_inverse(83, len(state), steps, result["trace"])
        if inv["status"] != "OPEN":
            return dict(status=inv["status"], history=history, closure=result, inverse=inv)
        root = roots_from(result["trace"] + inv["trace"], size + 2)
        occupied = {root(c) for c in dest}
        if occupied.intersection(map(root, read)):
            return dict(status="HIDDEN_IS_READ", history=history, closure=result, inverse=inv)
        edges = {tuple(sorted(map(root, different)))}
        for i in range(len(state)):
            local = occupied.intersection(root(83 * i + c) for c in range(83))
            edges.update(combinations(sorted(local), 2))
        partition = colors(occupied, edges)
        if partition is None:
            return dict(status="ODD_CYCLE", history=history, closure=result, inverse=inv)
        extra = [(side[0], x) for side in partition for x in side[1:]]
        history.append(dict(vertices=len(occupied), edges=len(edges), forced=extra))
        if not extra:
            return dict(status="OPEN", history=history, closure=result, inverse=inv)
        anchors.extend(extra)
    return dict(status="UNKNOWN_CAP", history=history)


def main():
    assert colors({1, 2, 3}, {(1, 2), (2, 3)}) == [[1, 3], [2]]
    assert colors({1, 2, 3}, {(1, 2), (2, 3), (1, 3)}) is None
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/common_deck_reset/prefix_result.json",
             "experiments/single_group_repairs/result.json",
             "experiments/seam_two_hidden/result.json",
             "experiments/relative_support_gap/result.json"]
    corpus, policies, prefix, splits, local, gaps = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = {p["name"]: p["groups"] for p in policies["policies"]}
    split, = [x for x in splits["answers"] if x["common"]["status"] == "NO_COLLISION"]
    groups["retained"] = [g for i, g in enumerate(groups["full139"]) if i != split["group"]] + split["parts"]
    # The deterministic prefix anchors are independent of the equality repair.
    # Only the base trace for the corresponding weaker equality policy is reused.
    out = {}
    for name in ("P4", "P4_data", "retained"):
        witness, = [x for x in local["results"][name] if x["status"] == "sat"]
        gap, = gaps["answers"][name][0]["gaps"]
        cases = gaps["answers"][name][0]["windows"]
        n, m, delta = cases[:3]
        base_name = "P4" if name == "retained" else name
        base = prefix["outcomes"][f"{base_name}/None"]["trace"]
        states = {(n, t): i for i, (n, t) in enumerate(
            (n, t) for n, row in rows.items() for t in range(len(row) + 1))}

        def destination(n, raw):
            return 83 * (states[n, raw - 1] + 1) + rows[n][raw - 1]

        seam = destination(n, gap - 1), destination(n, gap), destination(m, gap + delta)
        out[name] = analyze(rows, groups[name], base, seam, witness["pattern"])
        print(name, out[name]["status"], [(r["vertices"], r["edges"], len(r["forced"]))
                                        for r in out[name]["history"]], flush=True)
    files += ["experiments/seam_destination_propagation/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("switch_decoder/run.py", "switched_symbol_classes/run.py",
                                          "involution_shuffle/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=out),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
