from collections import Counter, defaultdict
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from
from experiments.switched_symbol_classes.run import close
from experiments.two_destinations.run import color


def quotient(equal, unequal):
    trace = [(a, b, None) for a, b in equal]
    root = roots_from(trace, 83)
    graph = defaultdict(set)
    for a, b in unequal:
        a, b = root(a), root(b)
        graph[a].add(b)
        graph[b].add(a)
    return color(graph) is not None


def analyze(rows, states, groups, trace, case):
    slot_a = 83 * len(states)
    root = roots_from(trace, slot_a + 2)
    state_id = {cell: i for i, cell in enumerate(states)}
    emitted = [(83 * i + rows[n][t], rows[n][t])
               for i, (n, t) in enumerate(states) if t < len(rows[n])]
    labels = defaultdict(set)
    for node, card in emitted:
        labels[root(node + 83)].add(card)
    equal = sorted({pair for cards in labels.values() for pair in combinations(sorted(cards), 2)})
    unequal = set()
    for i in range(len(states)):
        present = [min(labels[r]) for c in range(83)
                   if (r := root(83 * i + c)) in labels]
        unequal.update(tuple(sorted(pair)) for pair in combinations(present, 2))
    unequal = sorted(unequal)
    arbitrary = quotient(equal, unequal)
    candidates = []
    for place, mask in product((25, 5, 1), range(0, 32, 2)):
        def gate(card):
            return (mask >> (card // place % 5)) & 1

        if any(gate(a) != gate(b) for a, b in equal) or any(gate(a) == gate(b) for a, b in unequal):
            continue
        candidates.append([place, mask])

    # Closure is needed only when an actual one-digit rule survives.
    results = []
    if candidates:
        group_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
        selected = {} if case is None else {
            group_of["E4", t - 1]: bit for t, bit in zip(case["cover"], case["partition"])
        }

        def node(cell):
            n, t = cell
            return 83 * state_id[cell] + rows[n][t]

        fixed = [group for i, group in enumerate(groups) if i not in selected]
        anchors = [(node(group[0]), node(cell)) for group in fixed for cell in group[1:]]
        merged = fixed[:]
        if selected:
            def read_gate(cell):
                n, t = cell
                return case["mask"] >> (rows[n][t - 1] // case["place"] % 5) & 1

            offset = read_gate(("E4", case["cover"][0] - 1))
            anchors.extend((node(cell), slot_a + (bit ^ read_gate(cell) ^ offset))
                           for i, bit in selected.items() for cell in groups[i])
            merged.extend([cell for i, bit in selected.items() if bit == value for cell in groups[i]]
                          for value in sorted(set(selected.values())))
        for place, mask in candidates:
            bins = defaultdict(list)
            for pre, card in emitted:
                bins[(mask >> (card // place % 5)) & 1].append(pre + 83)
            added = [(nodes[0], nxt) for nodes in bins.values() for nxt in nodes[1:]]
            closure = close(rows, merged, 83, anchors + added, [])
            status = closure["status"]
            if status == "NO_COLLISION":
                new_root = roots_from(closure["trace"], slot_a + 2)
                destinations = {new_root(nodes[0]) for nodes in bins.values()}
                read_heads = {new_root(node(group[0])) for group in fixed}
                if selected:
                    read_heads.update([new_root(slot_a), new_root(slot_a + 1)])
                if len(destinations) != len(bins) or destinations & read_heads:
                    status = "DESTINATION_COLLISION"
            results.append([place, mask, status])
    return dict(arbitrary=arbitrary, equal=equal, unequal=unequal, digit_closures=results)


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/previous_eye_global/result.json",
             "experiments/common_destination/result.json"]
    corpus, policies, gates, switched, common = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    states = [(n, t) for n, row in rows.items() for t in range(len(row) + 1)]
    groups = {p["name"]: p["groups"] for p in policies["policies"]}
    assert quotient([(0, 1)], [(1, 2)])
    assert not quotient([(0, 1), (1, 2)], [(0, 2)])
    assert not quotient([], [(0, 1), (1, 2), (2, 0)])
    cases = [analyze(rows, states, groups["full139"], result["trace"], case)
             for case, result in zip(gates["cases"], switched["cases"], strict=True)]
    repairs = {name: analyze(rows, states, groups[name],
                             common["policies"][name]["control"]["trace"], None)
               for name in ("P4", "P4_data")}
    print(Counter((c["arbitrary"], len(c["digit_closures"])) for c in cases))
    print({n: (c["arbitrary"], c["digit_closures"]) for n, c in repairs.items()})
    files += ["experiments/ciphertext_destination/" + p for p in ["PLAN.md", "run.py"]]
    files += ["experiments/switch_decoder/run.py", "experiments/switched_symbol_classes/run.py",
              "experiments/two_destinations/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=cases, repairs=repairs)) + "\n")


if __name__ == "__main__":
    main()
