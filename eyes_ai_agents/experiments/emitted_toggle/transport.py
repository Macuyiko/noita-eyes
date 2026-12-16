from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_slot_transport.run import fixture
from experiments.switched_symbol_classes.run import close, observations

files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
         "experiments/emitted_toggle/result.json", "experiments/emitted_toggle/PLAN.md",
         "experiments/emitted_toggle/transport.py",
         "experiments/switched_slot_transport/run.py", "experiments/switched_symbol_classes/run.py"]
corpus, policy, prior = [json.loads((ROOT / p).read_bytes()) for p in files[:3]]
assert prior["global_free"] == [[27]]
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len, rows.values())) == 1027
groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
class_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
observed, _ = observations(rows, 83, [], {})
slot_a = 83 * (1027 + len(rows))
fixed = [[(observed(tuple(group[0])), observed(tuple(cell))) for cell in group[1:]]
         for group in groups]
fixture()
assert close(rows, groups, 83, [pair for group in fixed for pair in group], [])["status"] == "COLLISION"
cases = []
for entry in prior["cases"]:
    cover = entry["cover"]
    for partition in itertools.product((0, 1), repeat=3):
        labels = {class_of["E4", t - 1]: b for t, b in zip(cover, (0, *partition), strict=True)}
        anchors = [pair for i, group in enumerate(fixed) if i not in labels for pair in group]
        for i, bit in labels.items():
            for n, t in groups[i]:
                phase = rows[n][:t].count(27) % 2
                anchors.append((observed((n, t)), slot_a + (bit ^ phase)))
        merged = [group for i, group in enumerate(groups) if i not in labels]
        for bit in sorted(set(labels.values())):
            merged.append([cell for i, label in labels.items() if label == bit for cell in groups[i]])
        cases.append(dict(cover=cover, partition=(0, *partition), result=close(rows, merged, 83, anchors, [])))
print(Counter(c["result"]["status"] for c in cases))
hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
(HERE / "transport.json").write_text(json.dumps(dict(hashes=hashes, cases=cases)) + "\n")
