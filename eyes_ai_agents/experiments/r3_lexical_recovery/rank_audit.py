"""Independently verify ranking receipts and physical synthetic tapes."""

import hashlib
import json
from math import prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(key, row, s, g):
    positions = [key.index(c) for c in range(len(key))]
    inverse = [g.index(slot) for slot in range(len(g))]
    decoded = []
    for label in row:
        head = positions[label]
        if head > 26:
            break
        decoded.append(head)
        positions = [(x-s) % len(g) for x in positions] if head else [inverse[x] for x in positions]
    return decoded


def audit(name):
    source = HERE/f"{name}.json"
    record = json.loads(source.read_bytes())
    assert all(digest(ROOT / relative) == h for relative, h in record["hashes"].items())
    fix, check = record["fixture"], record["evaluation"]
    q, s, g, rows = (fix[k] for k in ("chart", "stride", "trigger", "rows"))
    assert sum(map(len, rows.values())) == 1027 and len(rows) == 9
    assert all(replay(q, row, s, g) == fix["tapes"][p] for p, row in rows.items())
    joint = name.startswith("joint")
    data = record["outcome" if joint else "result"]
    seeds = data["scan" if joint else "ranking"]
    assert len({seed["word"] for seed in seeds}) == len(seeds)
    for seed in seeds:
        assert prod(seed["probes"]) == seed["score"]
        assert len(seed["word"]) + 1 == seed["length"]
        expected = {}
        for i, letter in enumerate(seed["word"] + " "):
            h = 0 if letter == " " else ord(letter) - 96
            c = rows["E1"][i]
            slot = (h + i * s) % len(g)
            assert expected.setdefault(c, slot) == slot
        assert expected == dict(seed["pins"]) and len(set(expected.values())) == len(expected)
    valid = [seed for seed in seeds if seed["score"] > 0]
    priority = (lambda s: -s["diag"]["peak"]) if joint else (lambda s: s["score"])
    assert valid == sorted(valid, key=lambda s: (priority(s), s["order"]))
    if joint:
        assert len(seeds) <= data["survivors"]
        assert all(s["diag"]["expanded"] <= 64 for s in seeds)
    complete = not joint or data["complete"]
    expected = [s["word"] for s in valid[:12 if joint else 8]] if complete else []
    assert [s["word"] for s in data["attempts"]] == expected
    if complete:
        word = fix["sources"]["E1"].split()[0]
        assert check["word"] == word
        [(rank, seed)] = [(i, k) for i, k in enumerate(valid, 1) if k["word"] == word]
        assert all(q[h] == c for c, h in seed["pins"])
        assert rank == check["rank"]
        assert sorted(valid, key=lambda k: k["order"]).index(seed)+1 == check["baseline"]
        ties = [i for i, k in enumerate(valid, 1) if priority(k) == priority(seed)]
        assert check["tie"] == [min(ties), max(ties)]
    exact = False
    for attempt in data["attempts"]:
        key = attempt["key"]
        if key is None:
            continue
        assert sorted(key) == list(range(83))
        seed = next(seed for seed in seeds if seed["word"] == attempt["word"])
        assert all(key[h] == c for c, h in seed["pins"])
        wanted = {p: fix["tapes"][p] for p in ("W4", "E5")}
        assert attempt["reserve"] == {p: replay(key, rows[p], s, g) for p in wanted}
        exact |= key == q and attempt["reserve"] == wanted
    assert exact == check["exact"]
    return dict(sha256=digest(source), audited_seeds=len(seeds), full_recovery=exact)


if __name__ == "__main__":
    out = {name: audit(name) for name in ("rank2", "rank3", "joint4", "joint5")}
    assert not any((HERE/f"{prefix}{rule}.json").exists()
                   for prefix in ("rank", "joint") for rule in ("mongean", "inverse"))
    raw = dict(status="PASS", code_sha256=digest(Path(__file__)), synthetic_body_cells=4108, runs=out)
    (HERE / "rank_audit.json").write_text(json.dumps(raw, indent=2), encoding="utf-8")
    print(raw)
