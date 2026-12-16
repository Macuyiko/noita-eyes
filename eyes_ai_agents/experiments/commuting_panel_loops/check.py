import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]

def load(path):
    return json.loads((root / path).read_bytes())

report = load("experiments/commuting_panel_loops/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
policy = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
gates = load("experiments/previous_eye_gate/result.json")["cases"]
for name, data in report["policies"].items():
    label = {(n, t + 1): i for i, group in enumerate(policy[name]) for n, t in group}
    excluded = {label["E4", t] for case in gates for t in case["cover"]} if name == "full139" else set()
    assert sorted(excluded) == data["omitted"]
    answer = data["answer"]
    assert answer["status"] == "COLLISION"
    paths = [answer["left"] + answer["right"], answer["right"] + answer["left"]]
    endpoints = []
    for path in paths:
        value = answer["seed"]
        panel = answer["panel"]
        witness = []
        for index in path:
            edge = data["edges"][index]
            a, b, lo, hi, shift = edge["window"]
            assert all(label[a, t] == label[b, t + shift] for t in range(lo, hi))
            pairs = [((a, t), (b, t + shift)) for t in range(lo, hi)
                     if label[a, t] not in excluded]
            if edge["reverse"]:
                pairs = [(v, u) for u, v in pairs]
            source, target = next((u, v) for u, v in pairs
                                  if u[0] == panel and rows[u[0]][u[1]] == value)
            value = rows[target[0]][target[1]]
            panel = target[0]
            witness.append([source, target, value])
        assert panel == answer["panel"]
        endpoints.append(value)
        if name == "P4":
            print(witness)
    assert endpoints == answer["ends"] == [9, 14]
print("PASS: both raw paths and complete update alignments in all policies")
