from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations
from experiments.switch_decoder.run import roots_from
from experiments.involution_shuffle.run import close_inverse


def merged_groups(groups, marker, cells):
    index = {cell: i for i, cell in enumerate(cells)}
    links = [(index[tuple(g[0])], index[tuple(c)], None) for g in groups for c in g[1:]]
    links.extend((index[marker[0]], index[c], None) for c in marker[1:])
    root = roots_from(links, len(cells))
    merged = defaultdict(list)
    for cell in cells:
        merged[root(index[cell])].append(cell)
    return [g for g in merged.values() if len(g) > 1]


def main():
    assert merged_groups([[["a", 0], ["b", 0]]], [("a", 0), ("c", 0)],
                         [("a", 0), ("b", 0), ("c", 0)]) == [[("a", 0), ("b", 0), ("c", 0)]]
    assert close({"a": [0], "b": [1]}, [], 3, [(0, 1)], [])["status"] == "COLLISION"
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/lag_two_heads/result.json"]
    corpus, policy, lag = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    cells = [(n, t) for n, row in rows.items() for t in range(len(row))]
    observed, _ = observations(rows, 83, [], {})
    states = {cell: i for i, cell in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    freq = Counter(rows[n][t] for n, t in cells)
    cards = [c for c in sorted(freq) if freq[c] in (freq[0], freq[27])]
    stronger = lag["reports"]["P4/0"]
    old = [(a, b) for a, b, _ in stronger["forward"]["trace"] + stronger["inverse"]["trace"]]
    branches = [(p["name"], p["groups"], [], False)
                for p in policy["policies"] if p["name"] in ("P4", "P4_data")]
    branches.append(("P4/0", stronger["groups"], old, True))
    result = {}
    for name, groups, old_anchors, inverse in branches:
        result[name] = {}
        for card in cards:
            marker = [cell for cell in cells if rows[cell[0]][cell[1]] == card]
            merged = merged_groups(groups, marker, cells)
            anchors = old_anchors + [(observed(g[0]), observed(c)) for g in merged for c in g[1:]]
            normal = close(rows, merged, 83, anchors, [])
            extra = None
            if inverse and normal["status"] == "NO_COLLISION":
                updates = [[(states[c], states[c] + 1) for c in g] for g in merged]
                extra = close_inverse(83, len(states), updates, normal["trace"])
            status = (extra or normal)["status"]
            result[name][card] = dict(marker=marker, status=status, normal=normal, inverse=extra)
        print(name, {c: r["status"] for c, r in result[name].items()}, flush=True)
    files += ["experiments/marker_head_ties/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("switch_decoder/run.py", "switched_symbol_classes/run.py",
                                          "involution_shuffle/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=result),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
