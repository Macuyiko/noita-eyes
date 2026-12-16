import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
load = lambda name: json.loads((root / name).read_bytes())
corpus = load("data/corpus.json")["full"]
policies = load("experiments/xgak_policy_closure/result.json")["policies"]
cases = load("experiments/previous_eye_gate/result.json")["cases"]
row = corpus["E1"]
# Without an initial-buffer link, a return follows the read just after
# the previous occurrence. The initial-buffer link can join just two paths,
# and one of those paths must start at raw 1.
first = {}
previous = {}
for t in range(1, len(row)):
    earlier = previous.get(row[t])
    first[t] = t if earlier is None else first[earlier + 1]
    previous[row[t]] = t
for policy in policies:
    group_of = {tuple(cell): i for i, group in enumerate(policy["groups"]) for cell in group}
    switched = {group_of["E4", t - 1] for case in cases for t in case["cover"]} if policy["name"] == "full139" else set()
    certificates = []
    for i, group in enumerate(policy["groups"]):
        if i in switched:
            continue
        locations = [t + 1 for panel, t in group if panel == "E1"]
        if len({first[t] for t in locations} - {1}) >= 2:
            certificates.append([(t, row[t], first[t]) for t in locations])
    assert certificates
    print(policy["name"], certificates[0])
two_apart = next((n, t, row[t]) for n, row in corpus.items()
                 for t in range(1, len(row) - 2) if row[t] == row[t + 2])
print("FIFO depth witness", two_apart)
