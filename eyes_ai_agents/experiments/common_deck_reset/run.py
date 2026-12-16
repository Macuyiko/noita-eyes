from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close


def build(rows, groups, switch=None, destination=None):
    states = {(n, t): 83 * i for i, (n, t) in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    slot_a = len(states) * 83

    def observed(cell):
        n, t = cell
        return states[n, t] + rows[n][t]

    group_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    selected = {} if switch is None else {
        group_of["E4", t - 1]: bit for t, bit in zip(switch["cover"], switch["partition"])
    }
    fixed = [group for i, group in enumerate(groups) if i not in selected]
    anchors = [(observed(g[0]), observed(c)) for g in fixed for c in g[1:]]
    merged = fixed[:]
    if selected:
        def gate(cell):
            n, t = cell
            return (switch["mask"] >> (rows[n][t - 1] // switch["place"] % 5)) & 1

        offset = gate(("E4", switch["cover"][0] - 1))
        anchors.extend((observed(c), slot_a + (bit ^ gate(c) ^ offset))
                       for i, bit in selected.items() for c in groups[i])
        merged.extend([cell for i, bit in selected.items() if bit == value for cell in groups[i]]
                      for value in sorted(set(selected.values())))
    if destination is not None:
        bins = defaultdict(list)
        for n, row in rows.items():
            for t, card in enumerate(row):
                label = (destination >> (card // 25)) & 1
                bins[label].append(observed((n, t)) + 83)
        anchors.extend((nodes[0], node) for nodes in bins.values() for node in nodes[1:])
    first = next(iter(rows))
    anchors.extend((states[first, 0] + card, states[n, 0] + card)
                   for n in rows if n != first for card in range(83))
    return merged, anchors


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json"]
    corpus, policies, candidates = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = {p["name"]: p["groups"] for p in policies["policies"]}
    # Four cards, same starts, two distinct valid reads and swaps.
    assert close({"a": [0, 1], "b": [0, 1]}, [[["a", 0], ["b", 0]]], 4,
                 [(0, 12), (1, 13), (2, 14), (3, 15)], [])["status"] == "NO_COLLISION"
    assert close({"a": [0], "b": [1]}, [[["a", 0], ["b", 0]]], 4,
                 [(0, 8), (1, 9), (2, 10), (3, 11), (0, 9)], [])["status"] == "COLLISION"

    def test(policy, switch=None, destination=None):
        merged, anchors = build(rows, groups[policy], switch, destination)
        return close(rows, merged, 83, anchors, [])

    switched = [test("full139", switch=case) for case in candidates["cases"]]
    repairs = {n: test(n) for n in ("P4", "P4_data")}
    destinations = {mask: test("P4", destination=mask) for mask in (0, 16)}
    print(Counter(c["status"] for c in switched))
    print({n: c["status"] for n, c in repairs.items()})
    print({n: c["status"] for n, c in destinations.items()})
    files += ["experiments/common_deck_reset/" + p for p in ["PLAN.md", "run.py"]]
    files += ["experiments/switched_symbol_classes/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, switched=switched,
        repairs=repairs, destinations=destinations), separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
