from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations


def roots_from(trace, size):
    parent = list(range(size))

    def root(node):
        while node != parent[node]:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for a, b, _ in trace:
        parent[root(a)] = root(b)
    return root


def repeat_at(deck, previous, active, root):
    return next((slot for slot in active if root(deck + previous) == root(slot)), None)


def solve(rows, groups, case, initial):
    cells = [(n, t) for n, row in rows.items() for t in range(len(row))]
    state_base = {(n, t): 83 * i for i, (n, t) in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    slot_a = 83 * len(state_base)
    observed, _ = observations(rows, 83, [], {})
    group_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    selected = {group_of["E4", t - 1]: bit for t, bit in zip(case["cover"], case["partition"])}
    symbol = {tuple(cell): ("switch", selected[i]) if i in selected else ("fixed", i)
              for i, group in enumerate(groups) for cell in group}
    switch_bits = sorted(set(selected.values()))

    def flip(cell):
        n, t = cell
        return case["mask"] >> (rows[n][t - 1] // case["place"] % 5) & 1

    offset = flip(("E4", case["cover"][0] - 1))
    # The gate at the first body cell is irrelevant to this inference.
    # Neither switch symbol can be inferred there without its preceding header.
    assert all(t > 0 for (n, t), (kind, _) in symbol.items() if kind == "switch")
    assert {flip(cell) for cell in cells if cell[1] > 0} == {0, 1}
    result = initial
    history = []
    for step in range(16):
        if result["status"] != "NO_COLLISION":
            return dict(status=result["status"], history=history, result=result)
        root = roots_from(result["trace"], slot_a + 2)
        switch_roots = {root(slot_a), root(slot_a + 1)}
        fixed_heads = {}
        heads = {}
        for cell, label in symbol.items():
            if label[0] == "fixed":
                node = observed(cell)
                head = root(node)
                if head in switch_roots:
                    return dict(status="AMBIGUOUS_HEAD", cell=cell, history=history)
                fixed_heads.setdefault(label, head)
                assert fixed_heads[label] == head
                heads.setdefault(head, label)
        changed = False
        for cell in symbol:
            label = symbol[cell]
            if label[0] == "fixed" and label != heads[fixed_heads[label]]:
                symbol[cell] = heads[fixed_heads[label]]
                changed = True
        added = []
        for cell in cells:
            n, t = cell
            if t:
                active = {**heads, **{root(slot_a + (bit ^ flip(cell) ^ offset)): ("switch", bit)
                                      for bit in switch_bits}}
                repeat = repeat_at(state_base[cell], rows[n][t - 1], active, root)
                if repeat is not None:
                    return dict(status="FORCED_DOUBLE", cell=[n, t + 1],
                                card=rows[n][t - 1], next_symbol=active[repeat], history=history)
            else:
                active = heads
            if cell not in symbol and root(observed(cell)) in active:
                label = active[root(observed(cell))]
                symbol[cell] = label
                added.append([n, t + 1, label])
        history.append(dict(assigned=len(symbol), fixed_heads=len(heads), added=added,
                            merged=changed))
        if not added and not changed:
            return dict(status="OPEN", history=history)
        by_label = {}
        for cell, label in symbol.items():
            by_label.setdefault(label, []).append(cell)
        anchors = []
        for (kind, bit), group in by_label.items():
            if kind == "fixed":
                anchors.extend((observed(group[0]), observed(cell)) for cell in group[1:])
            else:
                anchors.extend((observed(cell), slot_a + (bit ^ flip(cell) ^ offset)) for cell in group)
        result = close(rows, list(by_label.values()), 83, anchors, [])
    return dict(status="UNKNOWN_CAP", history=history)


def main():
    paths = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/previous_eye_global/result.json"]
    corpus, policy, candidates, prior = [json.loads((ROOT / p).read_bytes()) for p in paths]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    # Next deck has card 0 in slot 2. Slots 0 and 1 are the reversible read heads.
    toy = {0: 2, 1: 3, 2: 0, 3: 1, 4: 0, 5: 1, 6: 2}
    assert len({toy[c] for c in (2, 3)}) == 2
    assert repeat_at(0, 0, [4, 5], toy.__getitem__) is None
    assert repeat_at(0, 0, [4, 6], toy.__getitem__) == 6
    cases = []
    for candidate, initial in zip(candidates["cases"], prior["cases"], strict=True):
        result = solve(rows, groups, candidate, initial)
        cases.append(result)
        print(len(cases) - 1, result["status"], result.get("cell"), flush=True)
    paths += ["experiments/switch_decoder/" + name for name in ("PLAN.md", "run.py")]
    paths += ["experiments/switched_symbol_classes/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=cases)) + "\n")
    print(Counter(case["status"] for case in cases))


if __name__ == "__main__":
    main()
