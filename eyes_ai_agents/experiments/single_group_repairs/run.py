from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations


def enumerate_splits(groups, intervals):
    labels = {tuple(cell): i for i, g in enumerate(groups) for cell in g}
    eligible = set.intersection(*[{labels["E4", t - 1] for t in interval}
                                  for interval in intervals])
    for i in sorted(eligible):
        group = list(map(tuple, groups[i]))
        for tail in itertools.product((0, 1), repeat=len(group) - 1):
            assignment = (0, *tail)
            bit = dict(zip(group, assignment))
            if not all(any(("E4", t - 1) in bit and bit["E4", t - 1] != bit["E5", t]
                           for t in interval) for interval in intervals):
                continue
            parts = [[cell for cell in group if bit[cell] == side] for side in (0, 1)]
            yield i, parts


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/switched_reads/result.json"]
    corpus, policy, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    conflict, = prior["policies"]["full139"]["conflicts"]
    lo = conflict["left"][1]
    intervals = [range(lo + a, lo + b + 1) for a, b in conflict["conflicts"]]
    candidates = list(enumerate_splits(groups, intervals))
    assert len(candidates) <= 256
    observed, _ = observations(rows, 83, [], {})
    post = [observed((n, t)) + 83 for n, row in rows.items() for t in range(len(row))]
    hidden = [(post[0], node) for node in post[1:]]

    def signature(groups):
        return {frozenset(map(tuple, g)) for g in groups if len(g) > 1}

    refs = {p["name"]: signature(p["groups"]) for p in policy["policies"] if p["name"] != "full139"}
    answers = []
    for i, parts in candidates:
        merged = [g for j, g in enumerate(groups) if j != i] + parts
        anchors = [(observed(tuple(g[0])), observed(tuple(c))) for g in merged for c in g[1:]]
        generic = close(rows, merged, 83, anchors, [])
        common = close(rows, merged, 83, anchors + hidden, [])
        names = [n for n, sig in refs.items() if signature(merged) == sig]
        answers.append(dict(group=i, parts=parts, names=names,
                            generic=generic, common=common))
    print("candidates", len(answers), Counter((c["generic"]["status"], c["common"]["status"])
                                             for c in answers))
    print("historic", [(c["names"], c["group"]) for c in answers if c["names"]])
    files += ["experiments/single_group_repairs/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switched_symbol_classes/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, answers=answers),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
