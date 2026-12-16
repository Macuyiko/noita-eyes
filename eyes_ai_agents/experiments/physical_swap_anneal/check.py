import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here / "result.json").read_bytes())
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
fixture = report["fixture"]
result = report["result"]


def replay(key):
    hidden, extra = key
    answer = []
    for row in fixture["rows"]:
        pos = list(range(83))
        word = []
        for card in row:
            h = pos[card]
            assert h != hidden
            a, b = extra[h]
            assert 0 <= a <= b < 83 and not {h, hidden} & {a, b}
            word.append(h)
            slot_map = {h: hidden, hidden: h, a: b, b: a}
            pos = [slot_map.get(p, p) for p in pos]
        answer.append(word)
    return answer


assert replay(fixture["key"]) == fixture["truth"]
decoded = replay(result["key"])
assert len(result["starts"]) == 4
split = result["split"]
groups = [g for g in fixture["groups"] if all(t < split[n] for n, t in g)]
assert sum(len(g) - 1 for g in groups) == result["train_edges"]
assert sum(decoded[n][t] == decoded[g[0][0]][g[0][1]] for g in groups
           for n, t in g[1:]) == result["best"]
correct = sum(x == y for a, b, t in zip(decoded, fixture["truth"], split, strict=True)
              for x, y in zip(a[t:], b[t:], strict=True))
assert correct == report["correct"]
assert report["actual"] is None and correct * 10 < 9 * report["total"]
print("PASS: independent physical replay, training score and reserve gate")
