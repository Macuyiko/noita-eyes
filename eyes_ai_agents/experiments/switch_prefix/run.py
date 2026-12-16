from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.double_swap_support.run import deductions
from experiments.double_swap_switch.run import setup, classify
from experiments.switch_decoder.run import roots_from
from experiments.switched_symbol_classes.run import close


def prefix_links(full, states, gate):
    buckets = defaultdict(list)
    for n, row in full.items():
        initial = gate(row[0])
        for t in range(1, len(row)):
            buckets[initial, tuple(row[1:t + 1])].append(states[n, t])
    return [(members[0], member) for members in buckets.values() for member in members[1:]]


def solve(full, rows, states, groups, candidate, branch, support):
    def gate(card):
        return (candidate["mask"] >> (card // candidate["place"] % 5)) & 1

    links = prefix_links(full, states, gate)
    pairing = branch["reverse"]
    merged, anchors, hidden, reads = setup(rows, groups, candidate, pairing)
    anchors.extend((83 * a + c, 83 * b + c) for a, b in links for c in range(83))
    anchors.extend(pair for round_ in support["added"] for pair in round_)
    steps = [(states[tuple(cell)], label if pairing else 0)
             for label, group in enumerate(merged[-1 - pairing:]) for cell in group]
    size = 83 * len(states)
    offset = gate(full["E4"][candidate["cover"][0] - 1])
    history = []
    for _ in range(8):
        result = close(rows, merged, 83, anchors, [])
        status = classify(result, hidden, reads, size + 2)
        if status != "OPEN":
            break
        root = roots_from(result["trace"], size + 2)
        a, b, h, j = map(root, [size, size + 1, *hidden])
        fixed = {root(node) for node in reads[:-2]}
        if {a, b}.intersection(fixed):
            status = "AMBIGUOUS_HEAD"
            break
        witness = None
        for n, row in rows.items():
            for t, prev in enumerate(row[:-1], start=1):
                available = fixed | {(a, b)[bit ^ gate(prev) ^ offset]
                                     for bit in set(candidate["partition"])}
                if root(83 * states[n, t] + prev) in available:
                    witness = [n, t + 1, prev]
                    break
            if witness:
                break
        if witness:
            return dict(status="FORCED_DOUBLE", witness=witness, links=links, history=history,
                        closure=result)
        moves = [{a: h, h: a, b: j, j: b}, {a: j, j: a, b: h, h: b}]
        decks = [[root(i * 83 + c) for c in range(83)] for i in range(len(states))]
        extra = sorted({tuple(sorted(pair)) for pair in deductions(decks, moves, steps, 83)})
        if not extra:
            break
        history.append(extra)
        anchors.extend(extra)
    else:
        status = "UNKNOWN_CAP"
    return dict(status=status, links=links, history=history, closure=result)


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/double_swap_switch/result.json",
             "experiments/double_swap_support/result.json"]
    corpus, policy, gates, branches, supported = [json.loads((ROOT / p).read_bytes()) for p in files]
    full = {n: corpus["full"][n] for n in corpus["names"]}
    rows = {n: row[1:] for n, row in full.items()}
    assert sum(map(len, full.values())) == 1036
    states = {cell: i for i, cell in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    toy = {"a": [0, 4, 5], "b": [2, 4, 6], "c": [1, 4, 5]}
    toy_states = {(n, t): 3 * i + t for i, n in enumerate(toy) for t in range(3)}
    assert prefix_links(toy, toy_states, lambda x: x % 2) == [(1, 4)]
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    cases = []
    for branch, support in zip(branches["cases"], supported["cases"], strict=True):
        assert support["status"] == "OPEN"
        case = solve(full, rows, states, groups, gates["cases"][branch["index"]], branch, support)
        print(branch["index"], branch["reverse"], case["status"], len(case["links"]),
              [len(r) for r in case["history"]], flush=True)
        cases.append(case)
    print(Counter((c["status"], len(c["links"])) for c in cases))
    files += ["experiments/switch_prefix/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("double_swap_switch/run.py", "double_swap_support/run.py",
                                          "switch_decoder/run.py", "switched_symbol_classes/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=cases),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
