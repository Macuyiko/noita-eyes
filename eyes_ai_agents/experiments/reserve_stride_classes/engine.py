"""N46 fixed-stride mechanics, conjugacy, coverage and unchanged exact solver."""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.token_union import engine as subset
from experiments.token_union.inputs import NAMES, LENGTHS, prefix, raw_controls, sha, digest


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N46|2026102846|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def encode(codes, initial, stride):
    deck, output = list(initial), []
    m = len(deck) - 1
    for h in codes:
        assert 1 <= h <= m
        deck[0], deck[h] = deck[h], deck[0]
        output.append(deck[0])
        reserve = deck[1:]
        deck = deck[:1] + [reserve[(p - stride) % m] for p in range(m)]
    return output


def patterns(raw, H, n=83, size=8, stride=2):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO', 'witness': {'panel': name, 'position': 0, 'card': H}}
    events = {c: [] for c in range(n) if c != H}
    for name, row in raw.items():
        owners, top = {c: c for c in events}, H
        for t, card in enumerate(row):
            assert card != top
            token = owners.pop(card)
            events[token].append({'panel': name, 'position': t, 'residue': stride * t % (n - 1)})
            owners[top], top = token, card
    rows = [{'token': c, 'residues': sorted({e['residue'] for e in es}), 'count': len(es),
             'occurrences': es} for c, es in events.items()]
    rows.sort(key=lambda r: (-len(r['residues']), -r['count'], r['token']))
    return {'top': H, 'status': 'PATTERNS', 'selected': rows[:min(size, n - 1)], 'all_patterns_sha256': digest(rows)}


def solve(rows, m=82, cap=26, limit=500000):
    return subset.solve(rows, m, cap, limit)


def screen(raw, n=83, cap=26, size=8, limit=500000, stride=2):
    entries = []
    for H in range(n):
        entry = patterns(raw, H, n, size, stride)
        if entry['status'] == 'PATTERNS':
            entry['search'] = solve(entry['selected'], n - 1, cap, limit)
            entry['status'] = entry['search']['status']
        entries.append(entry)
    excluded = all(e['status'] in ('UNSAT_SUBSET', 'REJECTED_TOP_ZERO') for e in entries)
    return {'status': 'EXCLUDED_FROZEN_PREFIX_MODEL' if excluded else 'UNKNOWN_FULL_MODEL',
            'n': n, 'cap': cap, 'stride': stride, 'subset_size': size, 'limit_per_top': limit,
            'entries': entries, 'visited_tops': len(entries),
            'tests': sum(e.get('search', {}).get('counts', {}).get('tests', 0) for e in entries)}


def coverage(raw, stride, n=83, cap=26):
    length = (n - 1) // math.gcd(stride, n - 1)
    bound, seen, witnesses = 1 + cap * length, set(), []
    for name, row in raw.items():
        for t, card in enumerate(row):
            if card not in seen:
                seen.add(card)
                if len(witnesses) <= bound:
                    witnesses.append({'panel': name, 'position': t, 'card': card})
    return {'stride': stride, 'n': n, 'cap': cap, 'orbit_length': length, 'bound': bound,
            'distinct_labels': len(seen), 'witness': witnesses,
            'status': 'EXCLUDED_ORBIT_COVERAGE' if len(seen) > bound else 'UNKNOWN_COVERAGE_ONLY'}


def coordinate(p, u, m):
    return 0 if p == 0 else 1 + u * (p - 1) % m


def transform(initial, codes, u):
    m = len(initial) - 1
    deck = [None] * len(initial)
    for p, c in enumerate(initial):
        deck[coordinate(p, u, m)] = c
    return deck, {name: [coordinate(h, u, m) for h in row] for name, row in codes.items()}


def classes():
    result = []
    for s in range(82):
        g = math.gcd(s, 82)
        rep = 0 if g == 82 else g
        u = next(u for u in range(82) if math.gcd(u, 82) == 1 and u * s % 82 == rep)
        result.append({'stride': s, 'representative': rep, 'unit': u})
    return result


def sample(role, i, n=83, stride=2, cap=26, sizes=None, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    initial = rng.sample(range(n), n)
    if stride is None:
        stride = rng.randrange(n - 1)
    active = rng.sample(range(1, n), cap)
    sizes = sizes if sizes is not None else dict(zip(NAMES, LENGTHS))
    codes = {name: [rng.choice(active) for _ in range(length)] for name, length in sizes.items()}
    raw = {name: encode(row, initial, stride) for name, row in codes.items()}
    return {'index': i, 'stride': stride, 'initial': initial, 'selectors': active, 'codes': codes, 'raw': raw}


def tiny_inputs():
    rng, data = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            raw = sample('tiny', i, 5, 2, 2, {str(j): 12 for j in range(3)}, rng)['raw']
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        data.append(raw)
    return data
