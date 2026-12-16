"""N69 immutable N68 candidate/truth inputs and independent tiny fixture seeds."""
import gzip
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N69|2026102969|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def prefix(raw):
    return {name: row[:len(row) * 2 // 3] for name, row in raw.items()}


def cases():
    path = ROOT / 'results/column_language.json'
    audit_path = ROOT / 'results/column_language_audit.json'
    assert sha(path) == 'e2022b27a2643312c03e9784085cb5d480cca08583a80335bc94369e89f1671b'
    assert sha(audit_path) == '2e7090d6d0ddac1b9f6ac59bd1bd3c13c4c7ae79ffa6ee0c62832f3befed7b4c'
    result = json.loads(path.read_text())
    assert json.loads(audit_path.read_text())['result_sha256'] == sha(path)
    fixtures, fits, bindings = [], [], {path.relative_to(ROOT).as_posix(): sha(path), audit_path.relative_to(ROOT).as_posix(): sha(audit_path)}
    for entry in result['tests']:
        for field in ('fixture', 'fit', 'worker_input'):
            location = ROOT / entry[field]
            assert sha(location) == entry[field + '_sha256']
            bindings[location.relative_to(ROOT).as_posix()] = sha(location)
        fixtures.append(json.loads(gzip.decompress((ROOT / entry['fixture']).read_bytes())))
        fits.append(json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes())))
    records = []
    for dataset, fixture in enumerate(fixtures):
        records.append({'case': len(records), 'dataset': dataset, 'kind': 'given_true', 'restart': None, 'state': 'given_plaintext',
                        'raw': fixture['raw'], 'plain': fixture['plain'], 'given_key': {'q': fixture['q'], 's': fixture['s'], 'K': fixture['K']}})
    for dataset, (fixture, fit) in enumerate(zip(fixtures, fits)):
        for restart in fit['restarts']:
            for state in ('initial', 'best', 'final'):
                grid = restart[state]
                assert len(grid) == 9 and all(len(row) == 137 for row in grid)
                assert all(c == -1 for row, length in zip(grid, LENGTHS) for c in row[length:])
                plain = {name: row[:length] for name, row, length in zip(NAMES, grid, LENGTHS)}
                records.append({'case': len(records), 'dataset': dataset, 'kind': 'frozen_candidate',
                                'restart': restart['restart'], 'state': state, 'raw': fixture['raw'], 'plain': plain, 'given_key': None})
    assert len(records) == 200
    return records, bindings


def linear_fixture(i):
    n, rng = 1 + i % 6, random.Random(seed('linear', i))
    m = i % (n + 4)
    truth = [rng.randrange(5) for _ in range(n)] if i >= 64 else None
    rows = []
    for _ in range(m):
        values = [rng.randrange(5) for _ in range(n)]
        rhs = sum(a * b for a, b in zip(values, truth)) % 5 if truth is not None else rng.randrange(5)
        rows.append({'coeff': {j: value for j, value in enumerate(values) if value}, 'rhs': rhs})
    return n, rows


def clock_fixture(i):
    rng, cap = random.Random(seed('clock', i)), 2 + i % 2
    if i < 32:
        raw = {name: [rng.randrange(5) for _ in range(5)] for name in ('A', 'B')}
        plain = {name: [rng.randrange(2) for _ in range(5)] for name in ('A', 'B')}
    else:
        q, s = rng.sample(range(5), 5), rng.sample(range(cap), 2)
        phases = [rng.randrange(5) for _ in range(5)]
        plain = {name: [rng.randrange(2) for _ in range(5)] for name in ('A', 'B')}
        inverse = [q.index(p) for p in range(5)]
        raw = {name: [inverse[(s[p] - phases[t]) % 5] for t, p in enumerate(row)] for name, row in plain.items()}
    return raw, plain, cap
