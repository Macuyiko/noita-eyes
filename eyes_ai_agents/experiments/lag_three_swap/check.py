import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

rows = load("data/corpus.json")["full"]
groups = load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]["groups"]
group_at = {(n, t + 1): i for i, g in enumerate(groups) for n, t in g}
returns = load("experiments/lag_three_swap/result.json")
other = load("experiments/lag_three_swap/nonreturn_result.json")
for report in (returns, other):
    for file, digest in report["hashes"].items():
        assert hashlib.sha256((root / file).read_bytes()).hexdigest() == digest
windows = {(n, t - 3) for n, row in rows.items() for t in range(4, len(row))
           if row[t] == row[t - 3] and row[t] not in row[t - 2:t]}
assert windows == {(n, t) for n, t, *_ in returns["events"]}
assert not other["needed"]
for (n, t), group in group_at.items():
    if t > 1 and t + 2 < len(rows[n]) and group_at.get((n, t + 2)) == group:
        assert rows[n][t - 1] in rows[n][t:t + 3]
print("PASS: all nine return windows and nonreturn coverage")
