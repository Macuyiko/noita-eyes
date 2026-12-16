from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations
from experiments.involution_shuffle.run import close_inverse
from experiments.switch_decoder.run import roots_from


def main():
    files = ["data/corpus.json", "experiments/lag_two_heads/result.json",
             "experiments/single_group_repairs/result.json"]
    corpus, prior, splits = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    case = prior["reports"]["P4/0"]
    split, = [a for a in splits["answers"] if a["common"]["status"] == "NO_COLLISION"]
    extra, = [list(map(tuple, g)) for g in split["parts"] if len(g) > 1]
    assert set(extra) == {("E5", 68), ("W4", 70)}
    states = {(n, t): i for i, (n, t) in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    cells = [(n, t) for n, row in rows.items() for t in range(len(row))]
    observed, _ = observations(rows, 83, [], {})
    anchors = [(a, b) for a, b, _ in case["forward"]["trace"] + case["inverse"]["trace"]]
    outcomes = {}
    for tag, additions in [("P4", []), ("retained", [extra])]:
        ties = case["groups"] + additions
        eq = [(states[tuple(g[0])], states[tuple(cell)], None) for g in ties for cell in g[1:]]
        head = roots_from(eq, len(states))
        classes = defaultdict(list)
        for cell in cells:
            classes[head(states[cell])].append(cell)
        groups = [g for g in classes.values() if len(g) > 1]
        assert len(groups) >= len(case["groups"]) - 1
        merged = [(observed(g[0]), observed(c)) for g in groups for c in g[1:]]
        normal = close(rows, groups, 83, anchors + merged, [])
        inverse = None
        status = normal["status"]
        if status == "NO_COLLISION":
            steps = [[(states[c], states[c] + 1) for c in group] for group in groups]
            inverse = close_inverse(83, len(states), steps, normal["trace"])
            status = inverse["status"]
            if status == "OPEN":
                root = roots_from(normal["trace"] + inverse["trace"], 83 * len(states) + 2)
                hidden = root(observed(cells[0]) + 83)
                if any(root(observed(cell)) == hidden for cell in cells):
                    status = "HIDDEN_IS_READ"
                if any(root(observed((n, t))) == root(observed((n, t + 1))) and row[t - 1] != row[t + 1]
                       for n, row in rows.items() for t in range(1, len(row) - 1)):
                    status = "LAG_TWO_COLLISION"
        outcomes[tag] = dict(groups=groups, status=status, normal=normal, inverse=inverse)
        print(tag, len(groups), sum(map(len, groups)), status, flush=True)
    files += ["experiments/seam_retained/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("switched_symbol_classes/run.py", "involution_shuffle/run.py",
                                          "switch_decoder/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, outcomes=outcomes),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
