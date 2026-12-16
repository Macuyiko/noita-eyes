from collections import Counter
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
def read(p):
    return json.loads((root / p).read_bytes())

rows = read("data/corpus.json")["full"]
groups = next(p["groups"] for p in read("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
adj = {v: {v} for v in range(83)}
for group in groups:
    values = {rows[n][t + 1] for n, t in group}
    for v in values:
        adj[v].update(values)
prefix = Counter(rows["E4"][1:51] + rows["E5"][1:52])
odd = []
unseen = set(adj)
while unseen:
    frontier = [min(unseen)]
    found = set(frontier)
    while frontier:
        v = frontier.pop()
        frontier.extend(adj[v] - found)
        found.update(adj[v])
    unseen -= found
    if sum(prefix[v] for v in found) % 2:
        odd.append(sorted(found))
assert odd == [[27]]
assert [(n,t) for n,row in rows.items() for t,v in enumerate(row) if v==27] == [
    ("E4",0), ("W4",35), ("E5",33)]
assert rows["E4"][67] == rows["E5"][58] == 26
assert all(67 in c["cover"] and 57 not in c["cover"] for c in
           read("experiments/emitted_toggle/result.json")["cases"])
print("PASS independent component walk and shared local collision")
