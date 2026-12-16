import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.shared_extra_pair.run import scan
from experiments.switch_decoder.run import roots_from


def bound(maybe, certainly):
    return len(maybe | certainly) - int(bool(maybe - certainly))


def main():
    assert bound({0, 1, 2}, {1, 3}) == 3
    assert bound({1}, {1, 2}) == 2
    files = ["data/corpus.json", "experiments/seam_retained/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    states = {(n, raw): i for i, (n, raw) in enumerate(
        (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
    out = {}
    for name, case in prior["outcomes"].items():
        hit = scan(rows, case["groups"])
        maybe = {card for items in hit["forced"].values() for _, _, card in items}
        root = roots_from(case["normal"]["trace"] + case["inverse"]["trace"], 83 * len(states) + 2)
        support = {root(83 * states[n, raw] + rows[n][raw])
                   for group in hit["mandatory"].values() for n, raw in group}
        first = corpus["names"][0]
        certainly = {card for card in range(83)
                     if root(83 * states[first, 1] + card) in support}
        h = root(83 * states[first, 2] + rows[first][1])
        hidden = [c for c in range(83) if root(83 * states[first, 1] + c) == h]
        lower = bound(maybe, certainly)
        if hidden and hidden[0] not in maybe:
            lower = len(maybe | certainly)
        opening = {row[1] for row in rows.values()}
        opening_bonus = len(opening) == 1 and not opening.intersection(maybe | certainly)
        if opening_bonus:
            lower = len(maybe | certainly)
        out[name] = dict(pooled=sorted(maybe), known_support=sorted(certainly),
                         opening=sorted(opening), opening_bonus=opening_bonus,
                         known_hidden=hidden, lower=lower)
        print(name, len(maybe), len(certainly), hidden, lower)
    files += ["experiments/common_reset_extra_support/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/shared_extra_pair/run.py", "experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, branches=out)) + "\n")


if __name__ == "__main__":
    main()
