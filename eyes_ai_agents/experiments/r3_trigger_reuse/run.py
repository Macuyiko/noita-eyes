"""Propagate one trigger map across the opening frames of N1167."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
EARLIER = HERE.parent / "r3_second_trigger/result.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def moved(mask, by, n):
    shift = by % n
    return ((mask << shift) & ((1 << n)-1)) | (mask >> (n-shift))


def matching(domains, n):
    slot_card = [-1] * n
    for card in sorted(domains, key=lambda c: domains[c].bit_count()):
        seen = 0

        def extend(c):
            nonlocal seen
            while domains[c] & ~seen:
                slot = ((domains[c] & ~seen) & -(domains[c] & ~seen)).bit_length()-1
                seen |= 1 << slot
                other = slot_card[slot]
                if other == -1 or extend(other):
                    slot_card[slot] = c
                    return True
            return False

        if not extend(card):
            return None
    return slot_card


def slot_support(domains, card, n):
    others = {c: mask for c, mask in domains.items() if c != card}
    match = matching(others, n)
    if match is None:
        return 0
    # A card may use any position that can be freed by an alternating path.
    reachable = sum(1 << slot for slot, c in enumerate(match) if c < 0)
    while True:
        more = reachable
        for slot, c in enumerate(match):
            if c >= 0 and (others[c] & reachable):
                more |= 1 << slot
        if more == reachable:
            return domains[card] & reachable
        reachable = more


def frames(rows, n, k, stride, first, second):
    t, label = first
    u, virgin, changed = second
    all_slots = (1 << n)-1
    ordinary = (1 << k)-2
    frame = [dict()]
    starts = [1]
    current = [0] * len(rows)
    arcs = []
    for at in range(1, u+2):
        transitions = {}
        for p, row in enumerate(rows):
            if at >= len(row):
                continue
            f, c = current[p], row[at]
            offset = (at-starts[f])*stride % n
            trigger = label if at == t else (virgin, changed)[f] if at == u else None
            mask = ordinary | 1 if at == u+1 else 1 if c == trigger else ordinary
            domain = moved(mask, offset, n)
            frame[f][c] = frame[f].get(c, all_slots) & domain
            if c == trigger:
                if f not in transitions:
                    to = len(frame)
                    frame.append({c: all_slots ^ ((1 << k)-1)})
                    starts.append(at+1)
                    arcs.append((f, to, offset, c))
                    transitions[f] = to
                current[p] = transitions[f]
        # A transfer becomes observable at the next column, so all changes
        # above concern distinct panels reading the old frame at this column.
    return frame, arcs


def singletons(domains, full):
    while True:
        pinned = 0
        for mask in domains:
            if not mask:
                return False
            if mask.bit_count() == 1:
                if pinned & mask:
                    return False
                pinned |= mask
        new = [mask if mask.bit_count() == 1 else mask & (full ^ pinned) for mask in domains]
        if new == domains:
            return True
        domains[:] = new


def fixed_map(frame, arcs, landing, n):
    full = (1 << n)-1
    domains = [[f.get(c, full) for c in range(n)] for f in frame]
    gamma = [landing] + [full] * (n-1)
    for _, dest, _, card in arcs:
        domains[dest][card] &= landing
    while True:
        old = [d.copy() for d in domains] + [gamma.copy()]
        if not all(singletons(d, full) for d in [*domains, gamma]):
            return "singleton"
        for left, right, offset, _ in arcs:
            source, dest = domains[left], domains[right]
            for c, (a, b) in enumerate(zip(source, dest, strict=True)):
                if a == b == full:
                    continue
                origins = moved(a, -offset, n)
                keep, outputs = 0, 0
                for i in bits(origins):
                    allowed = gamma[i] & b
                    if allowed:
                        keep |= 1 << i
                        outputs |= allowed
                if not keep:
                    return "transport"
                if keep.bit_count() == 1:
                    gamma[keep.bit_length()-1] &= b
                if outputs.bit_count() == 1:
                    for i in bits(full ^ keep):
                        gamma[i] &= full ^ outputs
                source[c] = moved(keep, offset, n)
                dest[c] = outputs
        if old == [*domains, gamma]:
            break
    for d in [*domains, gamma]:
        if matching({c: mask for c, mask in enumerate(d) if mask != full}, n) is None:
            return "matching"
    return "retained"


def project(rows, n, k, s, first, second, exact=None):
    frame, arcs = frames(rows, n, k, s, first, second)
    landing = ((1 << n)-1) ^ ((1 << k)-1)
    for _, dest, _, card in arcs:
        supported = slot_support(frame[dest], card, n)
        if exact is not None:
            alternate = sum(1 << h for h in bits(frame[dest][card])
                            if matching(frame[dest] | {card: 1 << h}, n) is not None)
            assert alternate == supported
        landing &= supported
    if not landing or matching(frame[0], n) is None:
        return "landing_or_frame", landing
    return fixed_map(frame, arcs, landing, n), landing


def census(rows, n, k, s, branches, exact=None):
    records = []
    for r in branches:
        first = r["t"], r["label"]
        for second in r["second_events"]:
            status, land = project(rows, n, k, s, first, second, exact)
            records.append([*first, *second, status, land])
    return records


def main():
    raw = json.loads(CORPUS.read_bytes())
    earlier = json.loads(EARLIER.read_bytes())
    rows = [raw["full"][name] for name in raw["names"]]
    assert sum(map(len, rows)) == 1036
    target = {}
    for k, settings in earlier["target"].items():
        target[k] = {s: census(rows, 83, int(k), int(s), branches)
                     for s, branches in settings.items()}
        counts = {}
        for records in target[k].values():
            for r in records:
                counts[r[-2]] = counts.get(r[-2], 0)+1
        print(k, counts, flush=True)
    controls = {}
    for family in ("tiny", "plants"):
        controls[family] = [census(f["rows"], f["n"], f["k"], f["s"], f["records"],
                                   exact=True if family == "tiny" else None) for f in earlier[family]]
    inputs = (CORPUS, EARLIER, Path(__file__), HERE / "PLAN.md")
    result = dict(target=target, controls=controls,
                  hashes={str(p.relative_to(ROOT)): digest(p) for p in inputs})
    (HERE / "result.json").write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
