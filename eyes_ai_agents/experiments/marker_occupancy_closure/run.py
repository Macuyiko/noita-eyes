from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def expand(seed, groups):
    closed = set(seed)
    for group in groups:
        if closed & group:
            closed.update(group)
    assert all(not closed & group or group <= closed for group in groups)
    return closed


def main():
    assert expand({("a", 1)}, [{("a", 1), ("a", 3)}]) == {("a", 1), ("a", 3)}
    assert expand({("a", 1)}, [{("a", 2), ("a", 3)}]) == {("a", 1)}
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json"]
    corpus, policies = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    cards = {(n, t): card for n, row in rows.items() for t, card in enumerate(row[1:], 1)}
    freq = Counter(cards.values())
    controls = [c for c in sorted(freq) if freq[c] in (freq[0], freq[27])]
    outcomes = {}
    for policy in policies["policies"]:
        groups = [{(n, t + 1) for n, t in group} for group in policy["groups"]]
        assert sum(map(len, groups)) == len(set().union(*groups))
        results = {}
        for marker in controls:
            closed = expand({cell for cell, card in cards.items() if card == marker}, groups)
            occupancy = Counter(n for n, _ in closed)
            results[marker] = dict(positions=sorted(closed), occupancy=sorted(occupancy.items()))
        outcomes[policy["name"]] = results
        print(policy["name"], {c: (len(r["positions"]), max(v for _, v in r["occupancy"]))
                               for c, r in results.items()})
    files += ["experiments/marker_occupancy_closure/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=outcomes)) + "\n")


if __name__ == "__main__":
    main()
