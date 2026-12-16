import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]

def load(path):
    return json.loads((root / path).read_bytes())

report = load("experiments/commuting_robustness/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
policies = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
prior = load("experiments/commuting_panel_loops/result.json")["policies"]
for name, result in report["policies"].items():
    label = {(n, t + 1): i for i, group in enumerate(policies[name]) for n, t in group}
    original = prior[name]["answer"]
    support = {label[n, t] for i in original["left"] + original["right"]
               for n, _, lo, hi, _ in [prior[name]["edges"][i]["window"]] for t in range(lo, hi)}
    assert support == set(result["support"])
    assert support == set(map(int, result["single"]))
    unresolved = []
    for removed, answer in result["single"].items():
        removed = int(removed)
        if answer["status"] != "COLLISION":
            unresolved.append(removed)
            continue
        ends = []
        for path in (answer["left"] + answer["right"], answer["right"] + answer["left"]):
            panel, card = answer["panel"], answer["seed"]
            for i in path:
                edge = answer["maps"][str(i)]
                n, m, lo, hi, delta = edge["window"]
                assert all(label[n, t] == label[m, t + delta] != removed for t in range(lo, hi))
                pairs = [(rows[n][t], rows[m][t + delta]) for t in range(lo, hi)
                         if label[n, t] not in prior[name]["omitted"]]
                if edge["reverse"]:
                    n, m = m, n
                    pairs = [(b, a) for a, b in pairs]
                assert n == panel
                card, panel = dict(pairs)[card], m
            assert panel == answer["panel"]
            ends.append(card)
        assert ends == answer["ends"] and ends[0] != ends[1]
    print(name, "unresolved", [[i, policies[name][i]] for i in unresolved])
print("PASS: all recovered squares replay against the original raw corpus")
