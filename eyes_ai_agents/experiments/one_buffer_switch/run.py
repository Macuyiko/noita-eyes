from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SIZE = 83


def paths(row, initial):
    previous = {initial: -1}
    result = []
    for i, card in enumerate(row):
        if card in previous:
            predecessor = previous[card] + 1
            if predecessor >= i:
                return None
            result.append(result[predecessor])
        else:
            result.append(i)
        previous[card] = i
    return result


def replay(row, initial, heads, size):
    starts = {head: row[head] for head in set(heads)}
    assert len(set(starts.values()) | {initial}) == len(starts) + 1 <= size
    buffer = initial
    for slot, card in zip(heads, row, strict=True):
        assert starts[slot] == card
        starts[slot], buffer = buffer, starts[slot]


def clash(heads, constraints):
    by_label = {}
    for t, label in constraints:
        if label in by_label and heads[t] != heads[by_label[label]]:
            return ["same", by_label[label], t]
        by_label[label] = t
    if all(label not in by_label for label in ("A", "B")):
        return None
    for (a, t), (b, u) in combinations(by_label.items(), 2):
        if (a in ("A", "B") or b in ("A", "B")) and heads[t] == heads[u]:
            return ["different", t, u]
    return None


def main():
    toy = [0, 1, 4, 0, 2, 1, 0]
    toy_heads = paths(toy, 4)
    replay(toy, 4, toy_heads, 5)
    assert toy_heads == [0, 1, 0, 1, 4, 0, 4]
    assert clash(toy_heads, [(0, "x"), (2, "x")]) is None
    assert clash(toy_heads, [(0, "x"), (1, "x")]) == ["same", 0, 1]
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json"]
    corpus, prior, gates = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    groups = next(p["groups"] for p in prior["policies"] if p["name"] == "full139")
    group_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    by_panel = {n: {} for n in rows}
    for n, row in rows.items():
        for initial in range(SIZE):
            heads = paths(row[1:], initial)
            if heads is not None and len(set(heads)) < SIZE:
                replay(row[1:], initial, heads, SIZE)
                by_panel[n][initial] = heads
    outcomes = []
    for case in gates["cases"]:
        selected = {group_of["E4", t - 1]: bit for t, bit in zip(case["cover"], case["partition"])}

        def flip(n, t):
            return case["mask"] >> (rows[n][t] // case["place"] % 5) & 1

        offset = flip("E4", case["cover"][0] - 1)
        panels = {}
        for n, options in by_panel.items():
            constraints = []
            for i, group in enumerate(groups):
                for panel, t in group:
                    if panel == n:
                        label = ("A", "B")[selected[i] ^ flip(n, t) ^ offset] if i in selected else i
                        constraints.append((t, label))
            surviving = []
            reasons = {}
            for initial, heads in options.items():
                reason = clash(heads, constraints)
                if reason is None:
                    surviving.append(initial)
                else:
                    reasons[initial] = [reason[0], reason[1] + 1, reason[2] + 1]
            panels[n] = dict(surviving=surviving, reasons=reasons)
        outcomes.append(panels)
    counts = Counter(tuple(n for n, panel in outcome.items() if not panel["surviving"])
                     for outcome in outcomes)
    assert all(counts), "cross-panel slot constraints remain to be checked"
    files += ["experiments/one_buffer_switch/" + p for p in ["PLAN.md", "run.py"]]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=outcomes,
        physical_candidates={n: sorted(options) for n, options in by_panel.items()})) + "\n")
    print(counts)


if __name__ == "__main__":
    main()
