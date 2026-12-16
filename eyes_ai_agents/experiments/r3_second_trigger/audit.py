"""Check the target projection and exhaust small physical keys independently."""

import hashlib
import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def injective(window, n, k, s, landing=None):
    wanted = {} if landing is None else {landing: set(range(k, n))}
    for elapsed, labels, chosen in window:
        clock = list(range(n))
        for _ in range(elapsed):
            clock = clock[s:] + clock[:s]
        ordinary = set(clock[1:k])
        for c in labels:
            legal = {clock[0]} if c == chosen else ordinary
            wanted[c] = wanted.get(c, legal) & legal
    match = {}
    for label in wanted:
        routes = {label: None}
        queue = [label]
        for card in queue:
            free = wanted[card] - match.keys()
            if free:
                slot = min(free)
                while slot is not None:
                    match[slot] = card
                    slot, card = routes[card] if routes[card] is not None else (None, None)
                break
            for slot in sorted(wanted[card]):
                other = match[slot]
                if other not in routes:
                    routes[other] = slot, card
                    queue.append(other)
        else:
            return False
    return True


def audit_projection(rows, n, k, s, seen):
    positions = range(1, max(map(len, rows)))
    columns = {i: {p: row[i] for p, row in enumerate(rows) if i < len(row)} for i in positions}
    out = {}
    first_window = []
    for t in positions:
        for label in set(columns[t].values()):
            left = first_window + [(t-1, columns[t].values(), label)]
            if not injective(left, n, k, s):
                continue
            changed = {p for p, c in columns[t].items() if c == label}
            right = []
            second = set()
            for u in range(t+1, len(columns)+1):
                virgin = {c for p, c in columns[u].items() if p not in changed}
                reset = {c for p, c in columns[u].items() if p in changed}
                legal_left = [h for h in virgin | {None}
                              if injective(left + [(u-1, virgin, h)], n, k, s)]
                legal_right = [h for h in reset | {None}
                               if injective(right + [(u-t-1, reset, h)], n, k, s, label)]
                second.update((u, l, r) for l, r in product(legal_left, legal_right)
                              if (l, r) != (None, None))
                if None not in legal_left or None not in legal_right:
                    break
                left.append((u-1, virgin, None))
                right.append((u-t-1, reset, None))
            else:
                u = len(columns)+1
            out[t, label] = changed, u, second
        first_window.append((t-1, columns[t].values(), None))
        if not injective(first_window, n, k, s):
            break
    reported = {(r["t"], r["label"]): (set(r["triggering"]), r["first_ordinary_failure"],
                                        set(map(tuple, r["second_events"]))) for r in seen}
    assert out == reported
    return len(out)


def scan(rows, root, g, s, k):
    decks = [root] * len(rows)
    first = None
    stopped = max(map(len, rows))
    changed = set()
    for t in range(1, stopped):
        flags = {}
        next_decks = decks.copy()
        for p, row in enumerate(rows):
            if t >= len(row):
                continue
            q = decks[p]
            h = q.index(row[t])
            if h >= k:
                return first, t, None
            if h == 0:
                flags[p] = row[t]
                next_decks[p] = tuple(q[x] for x in g)
            else:
                next_decks[p] = q[s:] + q[:s]
        if flags:
            if first is not None:
                a = {c for p,c in flags.items() if p not in changed}
                b = {c for p,c in flags.items() if p in changed}
                assert len(a) <= 1 and len(b) <= 1
                return first, t, (t, next(iter(a), None), next(iter(b), None))
            assert len(set(flags.values())) == 1
            first = t, next(iter(flags.values()))
            changed = set(flags)
        decks = next_decks
    return first, stopped, None


def tiny(fixture):
    n, k, s = (fixture[h] for h in ("n", "k", "s"))
    orders = list(permutations(range(n)))
    triggers = [g for g in orders if g.index(0) >= k]
    oracle = {}
    for root, g in product(orders, triggers):
        first, u, second = scan(fixture["rows"], root, g, s, k)
        if first is not None:
            last, options = oracle.setdefault(first, [0, set()])
            oracle[first][0] = max(last, u)
            if second:
                options.add(second)
    reported = {(r["t"], r["label"]): [r["first_ordinary_failure"], set(map(tuple, r["second_events"]))]
                for r in fixture["records"]}
    assert reported == oracle
    return len(orders) * len(triggers)


def main():
    source = HERE / "result.json"
    result = json.loads(source.read_bytes())
    assert all(digest(ROOT / p) == h for p, h in result["hashes"].items())
    raw = json.loads((ROOT / "data/corpus.json").read_bytes())
    assert result["names"] == raw["names"]
    rows = [raw["full"][p] for p in raw["names"]]
    assert sum(map(len, rows)) == 1036
    census = {}
    for k in (27, 37):
        group = result["target"][str(k)]
        assert set(map(int, group)) == {s for s in range(1,83) if all((h-s) % 83 >= k for h in range(1,k))}
        total = sum(audit_projection(rows, 83, k, int(s), recs) for s, recs in group.items())
        records = [r for recs in group.values() for r in recs]
        census[k] = dict(verified=total, retained=sum(bool(r["second_events"]) for r in records),
                         first_only_max=max(r["first_ordinary_failure"] for r in records)-1,
                         second_positions=Counter(e[0] for r in records for e in r["second_events"]),
                         removed_strides=[s for s, recs in group.items() if not any(r["second_events"] for r in recs)],
                         removed_coordinates=sorted(set((r["t"],r["label"]) for r in records) -
                                                    set((r["t"],r["label"]) for r in records if r["second_events"])))
    for f in result["plants"]:
        first, _, second = scan(f["rows"], tuple(f["root"]), f["g"], f["s"], f["k"])
        [r] = [r for r in f["records"] if (r["t"],r["label"]) == first]
        assert second in map(tuple, r["second_events"])
    out = dict(status="PASS", result_sha256=digest(source), code_sha256=digest(Path(__file__)),
               tiny_keys=sum(tiny(f) for f in result["tiny"]), plants=len(result["plants"]), census=census)
    (HERE / "audit.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(out, flush=True)


if __name__ == "__main__":
    main()
