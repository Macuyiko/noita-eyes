from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.seam_destination_propagation.run import colors
from experiments.switched_symbol_classes.run import close
from experiments.involution_shuffle.run import close_inverse
from experiments.switch_decoder.run import roots_from


def solve(rows, groups, initial, record, queries, before):
    states = {(n, raw): i for i, (n, raw) in enumerate(
        (n, raw) for n, row in rows.items() for raw in range(1, len(row) + 2))}
    cells = [(n, raw) for n, row in rows.items() for raw in range(1, len(row) + 1)]
    size = 83 * len(states)

    def node(n, raw, card):
        return 83 * states[n, raw] + card

    read = {cell: node(*cell, rows[cell[0]][cell[1] - 1]) for cell in cells}
    destinations = [v + 83 for v in read.values()]
    a, b, delta = record["windows"][:3]
    t, = record["gaps"]
    u = t + delta
    old_hidden = node(a, t, rows[a][t - 2])
    second_hidden = node(a, t, 38)
    initial_equal = [(node(a, t, 62), read[b, u])]
    moved = []
    before = {**before, 62: rows[b][u - 1]}
    for q in queries:
        kind, index, value = q["query"]
        if q["status"] != "unsat" or kind not in ("move", "support"):
            continue
        side, card = divmod(index, 83)
        if side == 1 and card not in before:
            continue
        post = node(a, t + 1, card) if side == 0 else node(b, u + 1, before[card])
        if kind == "move":
            initial_equal.append((node(a, t, value), post))
        else:
            moved.append((node(a, t, card), post))
    anchors = [(x, y) for x, y, _ in initial["closure"]["trace"] + initial["inverse"]["trace"]]
    anchors += initial_equal
    groups = [list(map(tuple, g)) for g in groups]
    history = []
    for _ in range(8):
        forward = close(rows, groups, 83, anchors, [])
        if forward["status"] != "NO_COLLISION":
            return dict(status=forward["status"], history=history)
        steps = [[(states[n, t + 1], states[n, t + 2]) for n, t in g] for g in groups]
        inverse = close_inverse(83, len(states), steps, forward["trace"])
        if inverse["status"] != "OPEN":
            return dict(status=inverse["status"], history=history)
        root = roots_from(forward["trace"] + inverse["trace"], size + 2)
        h0, h1 = root(old_hidden), root(second_hidden)
        active = {root(v) for v in read.values()}
        post = {root(v) for v in destinations}
        if h0 == h1 or active.intersection(post | {h0, h1}) or any(root(x) == root(y) for x, y in moved):
            return dict(status="SLOT_CONFLICT", history=history)
        edges = {tuple(sorted((h0, h1)))}
        for i in range(len(states)):
            layout = {root(i * 83 + c) for c in range(83)}
            edges.update(combinations(sorted(layout & (post | {h0, h1})), 2))
        palette = colors(post | {h0, h1}, edges)
        if palette is None:
            return dict(status="ODD_CYCLE", history=history)
        equal = [(side[0], x) for side in palette for x in side[1:]]
        labels = defaultdict(list)
        for (n, t), v in read.items():
            labels[root(v)].append((n, t - 1))
        next_groups = [g for g in labels.values() if len(g) > 1]
        changed = {frozenset(g) for g in groups if len(g) > 1} != {frozenset(g) for g in next_groups}
        history.append(dict(merged=changed, groups=len(next_groups), destination_links=len(equal)))
        if not equal and not changed:
            return dict(status="OPEN", history=history, forward=forward, inverse=inverse,
                        initial_equal=initial_equal, moved=moved, hidden=[old_hidden, second_hidden],
                        groups=groups)
        groups = next_groups
        anchors.extend(equal)
    return dict(status="UNKNOWN_CAP", history=history)


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/single_group_repairs/result.json",
             "experiments/relative_support_gap/result.json",
             "experiments/seam_destination_propagation/result.json",
             "experiments/seam_forced_slots/result.json"]
    corpus, policies, splits, gaps, initial, forced = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = {p["name"]: p["groups"] for p in policies["policies"]}
    retained, = [a for a in splits["answers"] if a["common"]["status"] == "NO_COLLISION"]
    groups["retained"] = [g for i, g in enumerate(groups["full139"]) if i != retained["group"]] + retained["parts"]
    results = {}
    for name, branches in forced["results"].items():
        record, = gaps["answers"][name]
        a, b, delta, lo, hi, _, _ = record["windows"]
        before = {rows[a][raw - 1]: rows[b][raw + delta - 1] for raw in range(lo, hi)}
        results[name] = [solve(rows, groups[name], initial["results"][name],
                               record, branch["queries"], before) for branch in branches]
        print(name, [(c["status"], c["history"]) for c in results[name]], flush=True)
    files += ["experiments/seam_slot_feedback/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("seam_destination_propagation/run.py", "switch_decoder/run.py",
                                          "switched_symbol_classes/run.py", "involution_shuffle/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=results),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
