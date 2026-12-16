"""Exact two-event projection for an unrestricted common R3 trigger."""

import hashlib
import json
import random
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PREVIOUS = HERE.parent / "r3_first_trigger/result.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def has_matching(domains, n):
    slots = [-1] * n
    for label in sorted(domains, key=lambda c: domains[c].bit_count()):
        seen = 0

        def augment(c):
            nonlocal seen
            options = domains[c]
            while options & ~seen:
                bit = (options & ~seen) & -(options & ~seen)
                seen |= bit
                slot = bit.bit_length() - 1
                if slots[slot] < 0 or augment(slots[slot]):
                    slots[slot] = c
                    return True
            return False

        if not augment(label):
            return False
    return True


def add_column(domains, labels, offset, trigger, n, k):
    shifted = sum(1 << ((offset + h) % n) for h in range(1, k))
    all_slots = (1 << n) - 1
    new = domains.copy()
    for c in labels:
        legal = 1 << offset if c == trigger else shifted
        new[c] = new.get(c, all_slots) & legal
    return new


def labels_at(rows, t):
    return sorted({row[t] for row in rows if t < len(row)})


def project(rows, n, k, s):
    horizon = max(map(len, rows))
    records = []
    start = {}
    for t in range(1, horizon):
        labels = labels_at(rows, t)
        offset = (t - 1) * s % n
        for label in labels:
            before = add_column(start, labels, offset, label, n, k)
            if not has_matching(before, n):
                continue
            virgin, changed = [], []
            for row in rows:
                (changed if t < len(row) and row[t] == label else virgin).append(row)
            after = {label: (1 << n) - (1 << k)}
            events = []
            for u in range(t + 1, horizon):
                first_labels = labels_at(virgin, u)
                second_labels = labels_at(changed, u)
                a, b = (u - 1) * s % n, (u - t - 1) * s % n
                a_options = [(c, d) for c in (None, *first_labels)
                             if has_matching(d := add_column(before, first_labels, a, c, n, k), n)]
                b_options = [(c, d) for c in (None, *second_labels)
                             if has_matching(d := add_column(after, second_labels, b, c, n, k), n)]
                events.extend((u, ca, cb) for ca, _ in a_options for cb, _ in b_options
                              if ca is not None or cb is not None)
                if not a_options or not b_options or a_options[0][0] is not None or b_options[0][0] is not None:
                    break
                before, after = a_options[0][1], b_options[0][1]
            else:
                u = horizon
            records.append(dict(t=t, label=label, triggering=[i for i, row in enumerate(rows) if row in changed],
                                first_ordinary_failure=u, second_events=events))
        start = add_column(start, labels, offset, None, n, k)
        if not has_matching(start, n):
            break
    return records


def physical(n, k, s, lengths, seed):
    rng = random.Random(seed)
    root = rng.sample(range(n), n)
    g = rng.sample(range(n), n)
    while g.index(0) < k:
        g = rng.sample(range(n), n)
    tapes = [[rng.randrange(k) for _ in range(length)] for length in lengths]
    tapes[0][1] = 0
    tapes[1][1] = 1
    tapes[1][2] = 0
    for row in tapes:
        row[0] = 1
    rows = []
    for tape in tapes:
        deck = root.copy()
        row = [rng.randrange(n)]
        for h in tape:
            row.append(deck[h])
            deck = deck[s:] + deck[:s] if h else [deck[x] for x in g]
        rows.append(row)
    return dict(n=n, k=k, s=s, root=root, g=g, tapes=tapes, rows=rows)


def main():
    corpus = json.loads(CORPUS.read_bytes())
    names = corpus["names"]
    rows = [corpus["full"][p] for p in names]
    assert sum(map(len, rows)) == 1036
    previous = json.loads(PREVIOUS.read_bytes())["target"]
    target = {}
    for k in (27, 37):
        settings = {}
        for s in range(k, 85-k):
            events = project(rows, 83, k, s)
            assert {(r["t"], r["label"]) for r in events} == {
                (r["t"], r["code"]) for r in previous[str(k)][str(s)] if r["matching"] is not None}
            settings[s] = events
        target[k] = settings
        branches = [r for events in settings.values() for r in events]
        print(k, len(branches), sum(bool(r["second_events"]) for r in branches),
              sum(len(r["second_events"]) for r in branches),
              max(r["first_ordinary_failure"] for r in branches), flush=True)
    plants = [physical(83, k, s, [len(r)-1 for r in rows], 116700+i)
              for i, (k, s) in enumerate(((27, 29), (37, 37)))]
    tiny = [physical(5, 2, 2 + i % 2, [4, 5, 4], 116710+i) for i in range(8)]
    for i, plant in enumerate(tiny):
        if i % 2:
            plant["rows"][1][3] = (plant["rows"][1][3] + 1) % 5
        plant["records"] = project(plant["rows"], plant["n"], plant["k"], plant["s"])
    for plant in plants:
        plant["records"] = project(plant["rows"], plant["n"], plant["k"], plant["s"])
    paths = (CORPUS, PREVIOUS, Path(__file__), HERE / "PLAN.md")
    out = dict(names=names, target=target, plants=plants, tiny=tiny,
               hashes={str(p.relative_to(ROOT)): digest(p) for p in paths})
    (HERE / "result.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
