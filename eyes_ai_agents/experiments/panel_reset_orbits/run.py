from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from


def tagged_groups(rows, groups, case):
    labels = {tuple(cell): i for i, g in enumerate(groups) for cell in g}
    chosen = {} if case is None else {
        labels["E4", t - 1]: bit for t, bit in zip(case["cover"], case["partition"])
    }
    hits = defaultdict(list)
    for i, group in enumerate(groups):
        for n, t in group:
            tag = i
            if i in chosen:
                d = rows[n][t] // case["place"] % 5
                tag = ("switch", chosen[i] ^ ((case["mask"] >> d) & 1))
            hits[tag].append((n, rows[n][t + 1]))
    return list(hits.values())


def bound(names, groups, omitted=None):
    ids = {(n, c): 83 * i + c for i, n in enumerate(names) for c in range(83)}
    encoded = [[ids[cell] for cell in group if cell[0] != omitted] for group in groups]
    root = roots_from([(g[0], node, None) for g in encoded for node in g[1:]], len(ids))
    components = defaultdict(Counter)
    for (n, _), node in ids.items():
        if n != omitted:
            components[root(node)][n] += 1
    return max(max(values.values()) for values in components.values())


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json"]
    corpus, policy, gates = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    names = corpus["names"]
    assert sum(map(len, rows.values())) == 1036
    assert bound(["a", "b"], [[("a", 0), ("b", 1), ("a", 2)]]) == 2
    assert bound(["a", "b"], [[("a", 0), ("b", 1), ("a", 2)]], "a") == 1
    groups = {p["name"]: p["groups"] for p in policy["policies"]}

    def scan(policy_name, case=None):
        hits = tagged_groups(rows, groups[policy_name], case)
        return dict(full=bound(names, hits), omitted={n: bound(names, hits, n) for n in names})

    fixed = {n: scan(n) for n in ("P4", "P4_data")}
    switches = [scan("full139", case) for case in gates["cases"]]
    print(fixed)
    print("switch", Counter(c["full"] for c in switches))
    print("switch omitted", Counter(k for c in switches for k in c["omitted"].values()))
    files += ["experiments/panel_reset_orbits/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, fixed=fixed, switches=switches)) + "\n")


if __name__ == "__main__":
    main()
