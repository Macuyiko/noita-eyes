from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from


def components(groups, width=83):
    root = roots_from([(g[0], c, None) for g in groups for c in g[1:]], width)
    parts = defaultdict(list)
    for card in range(width):
        parts[root(card)].append(card)
    return sorted(parts.values(), key=lambda g: (-len(g), g))


def observed_groups(rows, groups, case=None):
    labels = {tuple(cell): i for i, g in enumerate(groups) for cell in g}
    selected = {} if case is None else {
        labels["E4", t - 1]: bit for t, bit in zip(case["cover"], case["partition"])}
    fixed = [[rows[n][t + 1] for n, t in g] for i, g in enumerate(groups) if i not in selected]
    switched = [[], []]
    if case is not None:
        def gate(card):
            return (case["mask"] >> (card // case["place"] % 5)) & 1

        for i, bit in selected.items():
            for n, t in groups[i]:
                switched[bit ^ gate(rows[n][t])].append(rows[n][t + 1])
    return fixed, switched


def main():
    toy = list(range(6))
    hits = defaultdict(list)
    for h in (0, 3, 0, 3, 0, 3):
        hits[h].append(toy[h])
        toy[h], toy[h + 1] = toy[h + 1], toy[h]
    assert components(list(hits.values()), 6) == [[0, 1], [3, 4], [2], [5]]
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json"]
    corpus, policy, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    groups = {p["name"]: p["groups"] for p in policy["policies"]}
    fixed = {n: components(observed_groups(rows, groups[n])[0]) for n in ("P4", "P4_data")}
    switched = []
    for case in prior["cases"]:
        others, heads = observed_groups(rows, groups["full139"], case)
        separate = components(others + heads)
        joined = components(others + [heads[0] + heads[1]])
        switched.append(dict(separate=separate, joined=joined))
    print({n: list(map(len, c)) for n, c in fixed.items()})
    print(Counter((len(c["separate"][0]), len(c["joined"][0])) for c in switched))
    files += ["experiments/shared_reset_orbits/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, fixed=fixed, switched=switched)) + "\n")


if __name__ == "__main__":
    main()
