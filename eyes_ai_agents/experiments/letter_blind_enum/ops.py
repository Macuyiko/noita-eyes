"""Generate the slot-operation list used as trigger actions, steps and decks.

Every operation is a permutation g of 83 slots applied as new[i] = old[g[i]].
Core operations come first so a prefix of the table is the reduced list.
Output: ops.bin (n rows of 83 bytes) and ops.json (names, counts, hash).
"""
import hashlib
import json
from math import gcd
from pathlib import Path

N = 83
HERE = Path(__file__).resolve().parent


def inverse(g):
    out = [0] * N
    for i, v in enumerate(g):
        out[v] = i
    return out


def from_order(order):
    """order = the new deck written as old slot indices."""
    assert sorted(order) == list(range(N))
    return list(order)


def interleave(a, b):
    out = []
    for i in range(max(len(a), len(b))):
        if i < len(a):
            out.append(a[i])
        if i < len(b):
            out.append(b[i])
    return out


def josephus(k):
    live = list(range(N))
    out = []
    at = 0
    while live:
        at = (at + k - 1) % len(live)
        out.append(live.pop(at))
    return out


def piles(m, reverse_pile, last_on_top):
    stacks = [[] for _ in range(m)]
    for i in range(N):
        stacks[i % m].append(i)
    if reverse_pile:
        stacks = [s[::-1] for s in stacks]
    if last_on_top:
        stacks = stacks[::-1]
    return [x for s in stacks for x in s]


def build():
    core, rest = [], []

    def add(name, g, is_core):
        g = list(g)
        assert sorted(g) == list(range(N)), name
        (core if is_core else rest).append((name, tuple(g)))

    def add_pair(name, g, is_core):
        add(name, g, is_core)
        add(name + "^-1", inverse(g), is_core)

    ident = list(range(N))
    # affine index maps (rotations and reflections are core)
    for a in range(1, N):
        for b in range(N):
            if a == 1 and b == 0:
                continue
            add(f"aff {a} {b}", [(a * i + b) % N for i in range(N)], a in (1, N - 1))
    # transpositions
    for i in range(N):
        for j in range(i + 1, N):
            g = ident[:]
            g[i], g[j] = j, i
            add(f"swap {i} {j}", g, i == 0 or j == N - 1 or j == i + 1)
    # block reversals
    for a in range(N):
        for b in range(a + 2, N + 1):
            g = ident[:]
            g[a:b] = g[a:b][::-1]
            add(f"rev {a} {b}", g, a == 0 or b == N)
    # block rotations: prefixes, suffixes, and single-card moves anywhere
    for a in range(N):
        for b in range(a + 2, N + 1):
            length = b - a
            for k in range(1, length):
                single = k in (1, length - 1)
                if not (a == 0 or b == N or single):
                    continue
                g = ident[:]
                g[a:b] = [a + (i + k) % length for i in range(length)]
                add(f"rotblk {a} {b} {k}", g, single and (a == 0 or b == N))
    # triple cuts
    for a in range(1, N):
        for b in range(a + 1, N):
            add(f"tricut {a} {b}", ident[b:] + ident[a:b] + ident[:a], False)
    # riffles
    for h in (41, 42):
        top, bottom = ident[:h], ident[h:]
        add_pair(f"faro {h} top", interleave(top, bottom), True)
        add_pair(f"faro {h} bottom", interleave(bottom, top), True)
    add_pair("faro82 keep0 a", [0] + interleave(ident[1:42], ident[42:]), True)
    add_pair("faro82 keep0 b", [0] + interleave(ident[42:], ident[1:42]), True)
    add_pair("faro82 keep82 a", interleave(ident[:41], ident[41:82]) + [82], True)
    add_pair("faro82 keep82 b", interleave(ident[41:82], ident[:41]) + [82], True)
    # Mongean and milk shuffles
    add_pair("mongean a", list(range(82, -1, -2)) + list(range(1, 82, 2)), True)
    add_pair("mongean b", list(range(81, 0, -2)) + list(range(0, 83, 2)), True)
    milk = []
    lo, hi = 0, N - 1
    while lo <= hi:
        milk.append(lo)
        if hi != lo:
            milk.append(hi)
        lo += 1
        hi -= 1
    add_pair("milk a", milk, True)
    add_pair("milk b", [N - 1 - x for x in milk], True)
    # elimination orders and pile deals
    for k in range(2, N + 1):
        add_pair(f"josephus {k}", josephus(k), True)
    for m in range(2, 42):
        for rp in (0, 1):
            for lt in (0, 1):
                add_pair(f"piles {m} {rp} {lt}", piles(m, rp, lt), True)
    # arithmetic maps
    for e in range(2, 82):
        if gcd(e, 82) == 1:
            add(f"pow {e}", [pow(i, e, N) for i in range(N)], True)
    for root in range(2, N):
        if len({pow(root, i, N) for i in range(1, N)}) == N - 1:
            add_pair(f"exp {root}", [0] + [pow(root, i, N) for i in range(1, N)], True)

    seen = {tuple(ident)}
    out_core, out_rest = [], []
    for source, target in ((core, out_core), (rest, out_rest)):
        for name, g in source:
            if g in seen:
                continue
            seen.add(g)
            target.append((name, g))
    return out_core, out_rest


def main():
    core, rest = build()
    table = core + rest
    blob = bytes(v for _, g in table for v in g)
    (HERE / "ops.bin").write_bytes(blob)
    meta = {
        "n": len(table),
        "ncore": len(core),
        "sha256": hashlib.sha256(blob).hexdigest(),
        "convention": "new[i] = old[g[i]]",
        "names": [name for name, _ in table],
    }
    (HERE / "ops.json").write_text(json.dumps(meta), encoding="utf-8")
    print(len(table), len(core), meta["sha256"])


if __name__ == "__main__":
    main()
