from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_slot_transport.run import fixture
from experiments.switched_symbol_classes.run import close, observations


def main():
    files = [
        ROOT / "data/corpus.json",
        ROOT / "experiments/xgak_policy_closure/result.json",
        ROOT / "experiments/previous_eye_gate/result.json",
    ]
    corpus, policy, prior = [json.loads(p.read_bytes()) for p in files]
    rows = {name: corpus["full"][name][1:] for name in corpus["names"]}
    assert sum(map(len, rows.values())) == 1027
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    class_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    observed, _ = observations(rows, 83, [], {})
    slot_a = 83 * (1027 + len(rows))
    fixed = [[(observed(tuple(group[0])), observed(tuple(cell))) for cell in group[1:]]
             for group in groups]
    fixture()
    control = close(rows, groups, 83, [pair for group in fixed for pair in group], [])
    assert control["status"] == "COLLISION"
    results = []
    for index, case in enumerate(prior["cases"]):
        selected = [class_of["E4", t - 1] for t in case["cover"]]
        labels = dict(zip(selected, case["partition"]))

        def gate(cell):
            name, t = cell
            return case["mask"] >> (rows[name][t - 1] // case["place"] % 5) & 1

        offset = gate(("E4", case["cover"][0] - 1))
        anchors = [pair for i, group in enumerate(fixed) if i not in labels for pair in group]
        for i, bit in labels.items():
            for cell in map(tuple, groups[i]):
                anchors.append((observed(cell), slot_a + (bit ^ gate(cell) ^ offset)))
        merged = [group for i, group in enumerate(groups) if i not in labels]
        for bit in sorted(set(labels.values())):
            merged.append([cell for i, label in labels.items() if label == bit for cell in groups[i]])
        result = close(rows, merged, 83, anchors, [])
        results.append(dict(index=index, **result))
        print(index, result["status"], flush=True)
    dependencies = files + [
        HERE / "PLAN.md", HERE / "run.py",
        ROOT / "experiments/switched_slot_transport/run.py",
        ROOT / "experiments/switched_symbol_classes/run.py",
    ]
    hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in dependencies}
    report = dict(hashes=hashes, control=control, cases=results)
    (HERE / "result.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")
    print(Counter(c["status"] for c in results))


if __name__ == "__main__":
    main()
