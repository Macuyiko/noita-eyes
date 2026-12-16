from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
saved = json.loads((HERE / "result.json").read_bytes())
for relative, digest in saved["hashes"].items():
    assert sha256((ROOT / relative).read_bytes()).hexdigest() == digest
rows = json.loads((ROOT / "data/corpus.json").read_bytes())["full"]
windows = json.loads((ROOT / "experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
report = {}
for policy, item in saved["keys"].items():
    gap, trim = map(int, policy.split("_"))
    table = item["key"]
    assert sha256(json.dumps(table, separators=(",", ":")).encode()).hexdigest() == item["key_sha256"]
    assert len(table) == 83
    inverse = {}
    for b, block in enumerate(table):
        assert len(block) == 37
        expected = set(range(83)) - {b}
        for code, mapping in enumerate(block):
            assert len(mapping) == 83 and mapping[b] == -1
            assert set(mapping) == expected | {-1}
            for a in expected:
                c = mapping[a]
                assert (a, b, c) not in inverse
                inverse[a, b, c] = code
    decoded = {}
    for name, row in rows.items():
        state = (66, 5)
        for t in range(3, len(row)):
            a, b = state
            c = row[t]
            code = inverse[a, b, c]
            decoded[name, t] = code
            state = (b, table[b][code][a])
            assert state == tuple(row[t-1:t+1])
    assert len(decoded) == 1009 and len(set(decoded.values())) == 37
    used, reserved = [], []
    for i, (a, p, b, q, size) in enumerate(windows):
        for d in range(size):
            target = reserved if trim and (i in (1, 2) or d == 0) else used
            target.append([(a, p + d), (b, q + d)])
    for d in range(24):
        target = reserved if trim and d == 0 else used
        w = d + 2 * (d >= gap)
        target.append([("E2", 45+d), ("E2", 80+d), ("W1", 40+w), ("W1", 70+w)])
    assert all(len({decoded[c] for c in group}) == 1 for group in used)
    passed = sum(len({decoded[c] for c in group}) == 1 for group in reserved)
    report[policy] = {"used": len(used), "reserve_hits": passed, "reserve_total": len(reserved)}
    print(policy, report[policy])
(HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
