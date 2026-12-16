from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_reads.run import runs


def changed(first, second):
    direct = {a for a in first.keys() & second.keys() if first[a] != second[a]}
    left, right = ({v: k for k, v in m.items()} for m in (first, second))
    for b in left.keys() & right.keys():
        if left[b] != right[b]:
            direct.update((left[b], right[b]))
    return sorted(direct)


def screen(rows, groups):
    label = {(n, t + 1): i for i, g in enumerate(groups) for n, t in g}
    tracks = defaultdict(list)
    for a, b, lo, hi, d in runs(rows, groups):
        mapping = {rows[a][t]: rows[b][t + d] for t in range(lo, hi)}
        assert len(set(mapping.values())) == len(mapping)
        tracks[a, b, d].append((lo, hi, mapping))
    results = []
    for (a, b, d), windows in tracks.items():
        for (lo, hi, left), (start, stop, right) in itertools.combinations(windows, 2):
            gaps = [t for t in range(hi, start) if (a, t) not in label
                    or label[a, t] != label.get((b, t + d))]
            assert gaps
            moves = changed(left, right)
            if moves:
                results.append(dict(windows=[a, b, d, lo, hi, start, stop],
                                    gaps=gaps, changed=moves))
    return results


def main():
    assert changed({0: 1, 1: 2}, {0: 2, 2: 1}) == [0, 1, 2]
    assert changed({0: 1, 2: 3}, {1: 2, 2: 3}) == []
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/single_group_repairs/result.json"]
    corpus, policy, splits = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len, rows.values())) == 1036
    groups = {p["name"]: p["groups"] for p in policy["policies"]}
    split, = [a for a in splits["answers"] if a["common"]["status"] == "NO_COLLISION"]
    groups["retained"] = [g for i, g in enumerate(groups["full139"]) if i != split["group"]] + split["parts"]
    answers = {n: screen(rows, groups[n]) for n in ("P4", "P4_data", "retained")}
    for name, cases in answers.items():
        strongest = max(cases, key=lambda r: len(r["changed"]) / len(r["gaps"]))
        print(name, len(cases), strongest)
    files += ["experiments/relative_support_gap/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switched_reads/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, answers=answers)) + "\n")


if __name__ == "__main__":
    main()
