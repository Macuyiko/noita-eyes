"""N66 fresh synthetic keys/passages, not imported by raw-only key fitter."""
import hashlib
import json
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N66|2026102966|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def source():
    path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    stop = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    text = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():stop.start()]).lower() if 'a' <= c <= 'z')
    assert len(text) == 332392 and hashlib.sha256(text.encode()).hexdigest() == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    return [ord(c) - 97 for c in text]


def generate(i, values, control=False):
    rng = random.Random(seed('key', i))
    q = [0] + rng.sample(range(1, 83), 82)
    increments = rng.sample(range(1, 83), 26)
    if i < 4:
        frequencies = Counter(values)
        plain_values = random.Random(seed('plain', i)).choices(range(26), weights=[frequencies[x] for x in range(26)], k=1036)
        offset = None
    else:
        offset = 120000 + 5000 * (i - 4)
        plain_values = values[offset:offset + 1036]
        assert len(plain_values) == 1036
    plain, at = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = plain_values[at:at + length]
        at += length
    if control:
        rng = random.Random(seed('shuffle', i))
        for name in NAMES:
            cut = 2 * len(plain[name]) // 3
            left, right = plain[name][:cut], plain[name][cut:]
            rng.shuffle(left)
            rng.shuffle(right)
            plain[name] = left + right
    inverse = [q.index(p) for p in range(83)]
    raw = {}
    for name, letters in plain.items():
        pos, row = 0, []
        for c in letters:
            pos = (pos + increments[c]) % 83
            row.append(inverse[pos])
        raw[name] = row
    canonical = [(p * pow(q[1], -1, 83)) % 83 for p in q]
    return {'index': i, 'kind': 'control' if control else 'positive', 'plain_kind': 'IID' if i < 4 else 'BOOK',
            'source_offset': offset, 'q': q, 'normalized_q': canonical, 'increments': increments,
            'plain': plain, 'raw': raw, 'key_sha256': digest({'q': q, 'increments': increments}),
            'plain_sha256': digest(plain), 'raw_sha256': digest(raw)}


def ideal(i):
    n = (5 if i % 2 == 0 else 7) if i < 16 else 83
    rng = random.Random(seed('ideal', i))
    q = [0] + rng.sample(range(1, n), n - 1)
    steps = rng.sample(range(1, n), 3)
    inverse = [q.index(p) for p in range(n)]
    matrix = [[0] * n for _ in range(n)]
    for u in range(n):
        for d, weight in zip(steps, (1, 2, 4)):
            matrix[u][inverse[(q[u] + d) % n]] += weight
    return {'index': i, 'n': n, 'q': q, 'increments': steps, 'weights': [1, 2, 4], 'counts': matrix}
