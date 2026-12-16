from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.involution_shuffle.run import close_inverse
from experiments.switch_decoder.run import roots_from


def adjacency(rows, labels):
    for n, row in rows.items():
        for t in range(1, len(row) - 1):
            same = labels[n, t] == labels[n, t + 1]
            if same and row[t - 1] != row[t + 1]:
                return n, t + 1
    return None


def main():
    files = ["data/corpus.json", "experiments/lag_two_heads/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    states = {(n, t): i for i, (n, t) in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    events = [(n, t) for n, row in rows.items() for t in range(len(row))]
    size = 83 * len(states)
    toy = {("a", 0): 0, ("a", 1): 1, ("a", 2): 1}
    assert adjacency({"a": [0, 1, 0]}, toy) is None
    assert adjacency({"a": [0, 1, 2]}, toy) == ("a", 2)
    case = prior["reports"]["P4/0"]
    proof = case["forward"]["trace"] + case["inverse"]["trace"]
    original = {tuple(cell): i for i, group in enumerate(case["groups"]) for cell in group}
    prior_partition = None
    history = []
    status = "UNKNOWN_CAP"
    for _ in range(12):
        root = roots_from(proof, size + 2)
        labels = {(n, t): root(83 * states[n, t] + rows[n][t]) for n, t in events}
        hidden = root(83 * states[events[0]] + rows[events[0][0]][0] + 83)
        if hidden in labels.values():
            status = "HIDDEN_IS_READ"
            break
        witness = adjacency(rows, labels)
        if witness:
            status = "LAG_TWO_COLLISION"
            break
        buckets = defaultdict(list)
        for cell, slot in labels.items():
            buckets[slot].append(cell)
        groups = [group for group in buckets.values() if len(group) > 1]
        partition = [tuple(group) for group in groups]
        if partition == prior_partition:
            status = "OPEN"
            break
        prior_partition = partition
        updates = [[(states[cell], states[cell] + 1) for cell in group] for group in groups]
        closure = close_inverse(83, len(states), updates, proof)
        history.append(dict(groups=groups, new_cells=[cell for group in groups
            for cell in group if cell not in original], closure=closure))
        if closure["status"] != "OPEN":
            status = closure["status"]
            break
        proof += closure["trace"]
    print(status, [(len(step["groups"]), len(step["new_cells"]), len(step["closure"]["trace"]))
                   for step in history])
    files += ["experiments/forced_head_feedback/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/involution_shuffle/run.py", "experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, status=status, history=history),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
