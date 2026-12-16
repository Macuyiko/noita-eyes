"""Rebuild local domains by history and check against physical keys."""

import hashlib
import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def direct(rows, q, g, s, k, stop=None):
    decks = [q] * len(rows)
    events = []
    first_panels = set()
    for t in range(1, stop or max(map(len, rows))):
        trigger = {}
        for p, row in enumerate(rows):
            if t >= len(row):
                continue
            deck = decks[p]
            h = deck.index(row[t])
            if h >= k:
                return events, t
            if h == 0:
                trigger[p] = row[t]
                decks[p] = tuple(deck[x] for x in g)
            else:
                decks[p] = deck[s:] + deck[:s]
        if trigger and len(events) < 2:
            if not events:
                first_panels = set(trigger)
                events.append((t, next(iter(trigger.values()))))
            else:
                out = {c for p, c in trigger.items() if p not in first_panels}
                inc = {c for p, c in trigger.items() if p in first_panels}
                events.append((t, next(iter(out), None), next(iter(inc), None)))
        if len(events) == 2 and t == events[1][0]+1:
            return events, t+1
    return events, stop or max(map(len, rows))


def completes(domains):
    by_slot = {}
    for card in domains:
        previous = {card: None}
        visit = [card]
        for c in visit:
            free = domains[c] - by_slot.keys()
            if free:
                spot = min(free)
                while spot is not None:
                    by_slot[spot] = c
                    spot, c = previous[c] or (None, None)
                break
            for spot in domains[c]:
                found = by_slot[spot]
                if found not in previous:
                    previous[found] = spot, c
                    visit.append(found)
        else:
            return False
    return True


def reconstruct(rows, n, k, s, first, second):
    t, label = first
    u, virgin, changed = second
    hits = [len(row) > t and row[t] == label for row in rows]
    frame = {(): {}}
    arcs = {}
    for p, row in enumerate(rows):
        history = ()
        for at in range(1, min(u+2, len(row))):
            card = row[at]
            forced = at == t and hits[p] or at == u and card == (changed if hits[p] else virgin)
            heads = range(k) if at == u+1 else (0,) if forced else range(1,k)
            elapsed = at - (history[-1]+1 if history else 1)
            offset = elapsed * s % n
            domains = frame[history]
            slots = {(offset+h) % n for h in heads}
            domains[card] = domains.get(card, slots) & slots
            if forced:
                new = (*history, at)
                if new not in frame:
                    frame[new] = {card: set(range(k,n))}
                    arcs[new] = history, offset, card
                history = new
    return frame, arcs


def check_landing(frame, arcs, n, k):
    candidates = set(range(k, n))
    for dest, (_, _, card) in arcs.items():
        candidates = {d for d in candidates & frame[dest][card]
                      if completes(frame[dest] | {card: {d}})}
    return candidates


def oracle_filter(frame, arcs, permitted, n):
    all_slots = set(range(n))
    if not permitted or not completes(frame[()]):
        return False
    gamma = {i: all_slots.copy() for i in range(n)}
    gamma[0] &= permitted
    slots = {history: {c: domains.get(c,all_slots).copy() for c in range(n)}
             for history, domains in frame.items()}
    for dest, (_, _, card) in arcs.items():
        slots[dest][card] &= permitted
    groups = [*slots.values(), gamma]
    while True:
        measure = sum(len(v) for g in groups for v in g.values())
        for group in groups:
            pins = [next(iter(x)) for x in group.values() if len(x) == 1]
            if len(set(pins)) != len(pins) or any(not x for x in group.values()):
                return False
            for x in group.values():
                if len(x) != 1:
                    x.difference_update(pins)
        for dest, (src, offset, _) in arcs.items():
            for c in range(n):
                source, target = slots[src][c], slots[dest][c]
                if source == target == all_slots:
                    continue
                acceptable = {(x-offset) % n for x in source}
                choices = {i: gamma[i] & target for i in acceptable}
                choices = {i: vals for i, vals in choices.items() if vals}
                if not choices:
                    return False
                source.intersection_update((i+offset) % n for i in choices)
                target.intersection_update(set().union(*choices.values()))
                if len(choices) == 1:
                    gamma[next(iter(choices))].intersection_update(target)
                if len(target) == 1:
                    for i in all_slots - choices.keys():
                        gamma[i].difference_update(target)
        if measure == sum(len(v) for g in groups for v in g.values()):
            return all(completes({c: xs for c, xs in g.items() if xs != all_slots}) for g in groups)


def verify_controls(old, result):
    total_keys = witnessed = 0
    for fixture, records in zip(old["tiny"],result["controls"]["tiny"],strict=True):
        n,k,s = (fixture[key] for key in ("n","k","s"))
        indexed = {tuple(r[:5]): r[-2:] for r in records}
        orders = list(permutations(range(n)))
        triggers = [g for g in orders if g.index(0) >= k]
        known = set()
        for q, g in product(orders, triggers):
            events, stop = direct(fixture["rows"],q,g,s,k)
            if len(events) == 2 and stop > events[1][0]+1:
                key = (*events[0],*events[1])
                state, land = indexed[key]
                assert state == "retained" and land & (1 << g.index(0))
                known.add(key)
        total_keys += len(orders) * len(triggers)
        witnessed += len(known)
    for f, records in zip(old["plants"],result["controls"]["plants"],strict=True):
        events, stop = direct(f["rows"],tuple(f["root"]),f["g"],f["s"],f["k"])
        assert stop > events[1][0]+1
        [r] = [r for r in records if r[:5] == [*events[0], *events[1]]]
        assert r[-2] == "retained" and r[-1] & (1 << f["g"].index(0))
    return total_keys, witnessed


def main():
    here = HERE / "result.json"
    result = json.loads(here.read_bytes())
    assert all(digest(ROOT / p) == h for p, h in result["hashes"].items())
    data = json.loads((ROOT / "data/corpus.json").read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    old = json.loads((HERE.parent / "r3_second_trigger/result.json").read_bytes())
    counts = {}
    checked = 0
    for width, settings in result["target"].items():
        n,k = 83,int(width)
        counts[width] = Counter()
        for stride, records in settings.items():
            s = int(stride)
            expected = [[r["t"],r["label"],*e] for r in old["target"][width][stride] for e in r["second_events"]]
            assert expected == [r[:5] for r in records]
            for i, r in enumerate(records):
                status, mask = r[-2:]
                counts[width][status] += 1
                if status != "retained" or i % 113 == 0:
                    frame, arcs = reconstruct(rows,n,k,s,r[:2],r[2:5])
                    allowed = check_landing(frame,arcs,n,k)
                    assert mask == sum(1 << d for d in allowed)
                    assert oracle_filter(frame,arcs,allowed,n) == (status == "retained")
                    checked += 1
    exhaustive, witness = verify_controls(old,result)
    audit = dict(status="PASS", census=counts, independently_checked=checked,
                 tiny_physical_keys=exhaustive, witnessed_tiny_extensions=witness, plants=2,
                 code_sha256=digest(Path(__file__)), result_sha256=digest(here))
    (HERE / "audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__ == "__main__":
    main()
