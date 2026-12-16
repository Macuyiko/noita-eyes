import hashlib
import json
import runpy
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT = 16000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def subsets(items, width):
    choices = []
    for pick in range(1 << (len(items)-1)):
        two = [items[0], 0]
        for index, x in enumerate(items[1:]):
            j = (pick >> index) & 1
            two[j] |= x
            if two[j].bit_count() > width:
                break
        else:
            choices.append(tuple(sorted(g for g in two if g)))
    return set(choices)


def intervals(records, limit, capped, base, raw_groups):
    alive = set()
    min_leaf_excess = None
    leaf_count = 0
    stopped = False
    partial = None

    def visit(groups):
        nonlocal stopped, leaf_count, min_leaf_excess, partial
        if groups in alive:
            return None
        if len(alive) == capped:
            stopped = True
            return None
        alive.add(groups)
        touch = defaultdict(list)
        for s in groups:
            for c in base["labels"](s):
                touch[c].append(s)
        choices = []
        ranking = None
        for eye in sorted(touch):
            many = touch[eye]
            if len(many) < 3:
                continue
            options = subsets(many, limit)
            if not options:
                return None
            score = (len(options), -len(many), eye)
            if ranking is None or score < ranking:
                ranking = score
                rest = set(groups) - set(many)
                choices = [base["maximal"](rest | set(pair)) for pair in options]
        if not choices:
            leaf_count += 1
            bonus = sum(max(0, g.bit_count()-2) for g in groups)
            if min_leaf_excess is None or bonus < min_leaf_excess:
                min_leaf_excess = bonus
                partial = groups
            cover = [list(base["labels"](g)) for g in groups]
            if bonus > 92 and len(cover) <= 37:
                return None
            return base["complete"](raw_groups, limit, cover)
        for child in sorted(set(choices), key=lambda g: (
            sum(x.bit_count()-2 for x in g), len(g), g
        )):
            hit = visit(child)
            if hit:
                return hit
        return None

    fit = visit(records)
    return dict(visited=len(alive), capped=stopped, leaf_count=leaf_count,
                min_leaf_excess=min_leaf_excess, closed=not stopped and not leaf_count,
                width=limit, cover=None if partial is None else [list(base["labels"](g)) for g in partial],
                full37=fit)


def main():
    prior = (HERE / "result.json").read_bytes()
    raw = (ROOT / "data/corpus.json").read_bytes()
    old = json.loads(prior)
    assert old["corpus_sha256"] == sha(raw)
    rows = json.loads(raw)["full"]
    base = runpy.run_path(str(HERE / "run.py"))
    trials = []
    for record in old["tests"]:
        trim = record["trim"]
        all_groups, _ = base["build"](rows, old["spans"], trim)
        initial = base["maximal"](all_groups)
        budgets = (13, 14, 16, 20) if not trim else (11, 12, 13, 16, 20)
        outcomes = []
        for width in budgets:
            outcome = intervals(initial, width, LIMIT, base, all_groups)
            outcomes.append(outcome)
            print(trim, width, outcome["visited"], outcome["capped"],
                  outcome["min_leaf_excess"], bool(outcome["full37"]), flush=True)
            if outcome["full37"]:
                break
        trials.append(dict(trim=trim, outcomes=outcomes))
    report = dict(prior_sha256=sha(prior), source_sha256=sha(Path(__file__).read_bytes()),
                  node_cap=LIMIT, trials=trials)
    (HERE / "bipartitions.json").write_text(json.dumps(report, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
