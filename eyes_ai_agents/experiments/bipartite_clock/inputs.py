"""N67 known-clock proof fixtures, never an established Noita key or text."""
import hashlib
import json
import random

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N67|2026102967|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def graph_fixture(i):
    n, rng = 4 + i % 5, random.Random(seed('graph', i))
    a = 1 + i % (n // 2)
    b = 1 + (i // 4) % (n - a)
    h = [0] * n
    for x in range(n):
        for y in range(x + 1, n):
            if rng.random() < .5:
                h[x] |= 1 << y
                h[y] |= 1 << x
    return n, a, b, h


def positive(i, small=False):
    n, cap = ((7, 2) if i % 2 == 0 else (9, 3)) if small else (83, 30)
    names, lengths = (('A', 'B'), (20, 21)) if small else (NAMES, LENGTHS)
    rng = random.Random(seed('small' if small else 'positive', i))
    q = rng.sample(range(n), n)
    phases = [rng.randrange(n) for _ in range(max(lengths))]
    wheel = [q.index(p) for p in range(n)]
    raw, plain = {}, {}
    for name, length in zip(names, lengths):
        row, text = [], []
        for t in range(length):
            choices = [p for p in range(cap) if not row or wheel[(p - phases[t]) % n] != row[-1]]
            p = rng.choice(choices)
            text.append(p)
            row.append(wheel[(p - phases[t]) % n])
        raw[name], plain[name] = row, text
    return {'index': i, 'small': small, 'n': n, 'cap': cap, 'q': q, 'K': phases, 'raw': raw, 'plain': plain,
            'key_sha256': digest({'q': q, 'K': phases}), 'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}


def budget_graph(empty=False):
    h = [0] * 7
    if not empty:
        for x in (0, 1, 2):
            for y in (3, 4, 5, 6):
                h[x] |= 1 << y
                h[y] |= 1 << x
    return h
