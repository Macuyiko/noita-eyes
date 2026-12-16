from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.common_deck_reset.run import build
from experiments.switched_symbol_classes.run import close, observations
from experiments.switch_decoder.run import roots_from


def setup(rows, groups, case, reverse):
    merged, anchors = build(rows, groups, case)
    group_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    selected = {group_of["E4", t - 1]: bit for t, bit in zip(case["cover"], case["partition"])}
    slot_a = 83 * sum(len(row) + 1 for row in rows.values())
    observed, _ = observations(rows, 83, [], {})

    def gate(cell):
        n, t = cell
        return case["mask"] >> (rows[n][t - 1] // case["place"] % 5) & 1

    offset = gate(("E4", case["cover"][0] - 1))
    hidden = defaultdict(list)
    for i, bit in selected.items():
        for cell in map(tuple, groups[i]):
            read = bit ^ gate(cell) ^ offset
            hidden[read ^ (bit & reverse)].append(observed(cell) + 83)
    assert set(hidden) == {0, 1}
    anchors.extend((nodes[0], node) for nodes in hidden.values() for node in nodes[1:])
    if not reverse and len(set(selected.values())) == 2:
        merged = merged[:-2] + [merged[-2] + merged[-1]]
    fixed = [observed(tuple(group[0])) for i, group in enumerate(groups) if i not in selected]
    return merged, anchors, [hidden[k][0] for k in (0, 1)], fixed + [slot_a, slot_a + 1]


def classify(result, hidden, reads, size):
    if result["status"] != "NO_COLLISION":
        return result["status"]
    root = roots_from(result["trace"], size)
    hidden_slots = {root(node) for node in hidden}
    if len(hidden_slots) != 2 or hidden_slots.intersection(map(root, reads)):
        return "HIDDEN_COLLISION"
    return "OPEN"


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json"]
    corpus, policies, candidates = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = next(p["groups"] for p in policies["policies"] if p["name"] == "full139")
    for reverse in (0, 1):
        deck = list(range(4))
        for read in range(2):
            partner = 2 + (read ^ reverse)
            deck[read], deck[partner] = deck[partner], deck[read]
        assert all(deck[2 + (read ^ reverse)] == read for read in range(2))
    size = 83 * 1036 + 2
    outcomes = []
    for index, case in enumerate(candidates["cases"]):
        for reverse in range(1 + max(case["partition"])):
            merged, anchors, hidden, reads = setup(rows, groups, case, reverse)
            result = close(rows, merged, 83, anchors, [])
            status = classify(result, hidden, reads, size)
            outcomes.append(dict(index=index, reverse=reverse, status=status, closure=result))
            print(index, reverse, status, flush=True)
    print(Counter(case["status"] for case in outcomes))
    files += ["experiments/double_swap_switch/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("common_deck_reset/run.py", "switched_symbol_classes/run.py",
                                          "switch_decoder/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=outcomes),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
