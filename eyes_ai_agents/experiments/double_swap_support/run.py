from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.double_swap_switch.run import setup, classify
from experiments.switch_decoder.run import roots_from
from experiments.switched_symbol_classes.run import close


def deductions(decks, moves, steps, width):
    support = set(moves[0])
    different = defaultdict(set)
    for deck in decks:
        local = support.intersection(deck)
        if local:
            for node in deck:
                different[node].update(local - {node})
    for state, pairing in steps:
        for before, after in [(state, state + 1), (state + 1, state)]:
            for card, old in enumerate(decks[before]):
                if old in support:
                    target = moves[pairing][old]
                elif different[old] == support:
                    target = old
                else:
                    continue
                if target != decks[after][card]:
                    yield (after * width + card, target)


def solve(rows, groups, case, branch, states):
    merged, anchors, hidden, reads = setup(rows, groups, case, branch["reverse"])
    count = len(states)
    slot_a = 83 * count
    steps = [(states[tuple(cell)], bit * branch["reverse"])
             for bit, group in enumerate(merged[-(1 + branch["reverse"]):]) for cell in group]
    named = [slot_a, slot_a + 1, *hidden]
    result = branch["closure"]
    added = []
    for _ in range(12):
        status = classify(result, hidden, reads, slot_a + 2)
        if status != "OPEN":
            return dict(status=status, added=added, closure=result)
        root = roots_from(result["trace"], slot_a + 2)
        a, b, h, j = map(root, named)
        moves = [{a: h, h: a, b: j, j: b}, {a: j, j: a, b: h, h: b}]
        decks = [[root(i * 83 + c) for c in range(83)] for i in range(count)]
        extras = sorted({tuple(sorted(pair)) for pair in deductions(decks, moves, steps, 83)})
        if not extras:
            return dict(status="OPEN", added=added, closure=result)
        added.append(extras)
        anchors.extend(extras)
        result = close(rows, merged, 83, anchors, [])
    return dict(status="UNKNOWN_CAP", added=added, closure=result)


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/double_swap_switch/result.json"]
    corpus, policies, gates, frozen = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = next(p["groups"] for p in policies["policies"] if p["name"] == "full139")
    states = {cell: i for i, cell in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    moves = [{0: 2, 2: 0, 1: 3, 3: 1}]
    assert not list(deductions([[0, 1, 2, 3, 4], [2, 3, 0, 1, 4]], moves, [(0, 0)], 5))
    assert list(deductions([[0, 1, 2, 3, 4], [2, 3, 0, 4, 1]], moves, [(0, 0)], 5))
    outcomes = []
    for branch in frozen["cases"]:
        case = gates["cases"][branch["index"]]
        outcome = solve(rows, groups, case, branch, states)
        print(branch["index"], branch["reverse"], outcome["status"],
              [len(round_) for round_ in outcome["added"]], flush=True)
        outcomes.append(outcome)
    print(Counter(case["status"] for case in outcomes))
    files += ["experiments/double_swap_support/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("double_swap_switch/run.py", "switch_decoder/run.py",
                                          "switched_symbol_classes/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=outcomes),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
