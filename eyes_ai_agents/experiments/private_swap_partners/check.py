import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]

def load(file):
    return json.loads((root / file).read_bytes())

report = load("experiments/private_swap_partners/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
policies = load("experiments/xgak_policy_closure/result.json")["policies"]
for policy in policies:
    groups = {tuple((n, t + 1) for n, t in group) for group in policy["groups"]}
    assert any({("E1", 41), ("E1", 69), ("E2", 46)} <= set(group) for group in groups)
    assert any({("E2", 22), ("E1", 22)} <= set(group) for group in groups)
    for raw in (41, 69):
        assert rows["E1"][raw] not in rows["E1"][1:raw]
    assert rows["E2"][22] == rows["E2"][46]
    assert any(c["panel"] == "E1" and c["first"] == [41, 69]
               for c in report["cases"][policy["name"]])
print("PASS: direct raw certificate", rows["E1"][41], rows["E1"][69], rows["E2"][22])
