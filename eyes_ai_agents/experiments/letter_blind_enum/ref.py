"""Literal reference for the letter-blind deck cipher and the deck generators.

Independent of lbscan.cpp: decks are explicit lists that are physically
permuted after every cell. Used for plants, replay of reported keys and the
truncated-corpus cross-check.
"""
import json
import random
from pathlib import Path

N = 83
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


def load_corpus():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    rows = [list(full[name]) for name in NAMES]
    assert sum(map(len, rows)) == 1036
    return rows, raw


def load_ops(path=None):
    blob = (path or HERE / "ops.bin").read_bytes()
    return [list(blob[i:i + N]) for i in range(0, len(blob), N)]


def rot(s):
    return [(i + s) % N for i in range(N)]


def step(deck, g):
    return [deck[g[i]] for i in range(N)]


def trigger_perm(a, x, var):
    """Slot permutation for the trigger step. var 0: X, 1: A then X, 2: X then A."""
    if var == 0:
        return list(x)
    if var == 1:
        return [a[x[i]] for i in range(N)]
    return [x[a[i]] for i in range(N)]


def encrypt(plain_rows, deck0, a, b, j):
    out = []
    for row in plain_rows:
        deck = list(deck0)
        cells = []
        for p in row:
            cells.append(deck[p])
            deck = step(deck, b if p == j else a)
        out.append(cells)
    return out


def decode(rows, ext, k, deck0, a, b, j):
    """Return (ok, cells_passed, triggers, slot_rows). j None means no trigger."""
    passed = triggers = 0
    slots = []
    for row in rows:
        deck = list(deck0)
        line = []
        for c in row[ext:]:
            p = deck.index(c)
            if p >= k:
                return False, passed, triggers, slots
            passed += 1
            line.append(p)
            if j is not None and p == j:
                triggers += 1
                deck = step(deck, b)
            else:
                deck = step(deck, a)
        slots.append(line)
    return True, passed, triggers, slots


# ------------------------------------------------------------------ generators
class ParkMiller:
    def __init__(self, seed):
        self.s = seed

    def unit(self):
        hi, lo = divmod(self.s, 127773)
        v = 16807 * lo - 2836 * hi
        if v < 0:
            v += 2147483647
        self.s = v
        return float(v) * 4.656612875e-10


class Lcg15:
    def __init__(self, seed, mult, add):
        self.s, self.m, self.a = seed & 0xFFFFFFFF, mult, add

    def raw(self):
        self.s = (self.s * self.m + self.a) & 0xFFFFFFFF
        return (self.s >> 16) & 0x7FFF


def draw(gen, n, how):
    if how == "f":
        return int(n * gen.unit())
    if how == "r":
        return int((n - 1) * gen.unit() + 0.5)
    if how == "m":
        return gen.raw() % n
    if how == "j":
        while True:
            ret, mask = gen.raw(), 32767
            if ret // n < mask // n or mask % n == n - 1:
                return ret % n
    raise ValueError(how)


def shuffle_once(gen, a, shape, how):
    if shape == "d":
        for i in range(N - 1, 0, -1):
            j = draw(gen, i + 1, how)
            a[i], a[j] = a[j], a[i]
    elif shape == "u":
        for i in range(N - 1):
            j = i + draw(gen, N - i, how)
            a[i], a[j] = a[j], a[i]
    elif shape == "i":
        for i in range(1, N):
            j = draw(gen, i + 1, how)
            a[i], a[j] = a[j], a[i]
    else:
        for i in range(N):
            j = draw(gen, N, how)
            a[i], a[j] = a[j], a[i]


def sigma(kind, seed, code):
    shape, how = code[0], code[1]
    times = int(code[2]) if len(code) > 2 else 1
    a = list(range(N))
    if kind == "mt":
        rng = random.Random(seed)
        assert how in "32"
        for _ in range(times):
            if how == "3":
                assert shape == "d"
                rng.shuffle(a)
            else:
                for i in range(N - 1, 0, -1):
                    j = int(rng.random() * (i + 1))
                    a[i], a[j] = a[j], a[i]
        return a
    gen = {"pm": lambda: ParkMiller(seed),
           "msvc": lambda: Lcg15(seed, 214013, 2531011),
           "ansi": lambda: Lcg15(seed, 1103515245, 12345)}[kind]()
    for _ in range(times):
        shuffle_once(gen, a, shape, how)
    return a


def oriented(sig, o):
    """The deck (slot -> symbol) for orientation o of a shuffle result."""
    inv = [0] * N
    for i, v in enumerate(sig):
        inv[v] = i
    return [list(sig), list(sig[::-1]), inv, inv[::-1]][o]
