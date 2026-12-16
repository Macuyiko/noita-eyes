"""N68 sources and synthetic truth, never imported by the fitting worker."""
import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i, r=0):
    return int.from_bytes(hashlib.sha256(f'N68|2026102968|{role}|{i}|{r}'.encode()).digest()[:4], 'big') & 0x7fffffff


def source(which):
    assert which in ('holmes', 'frankenstein')
    name, h, normalized_hash = (
        ('experiments/homophonic_language/resources/en.txt', '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0', '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331')
        if which == 'holmes' else
        ('experiments/reserve_plaintext/resources/frankenstein.txt', '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42', '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'))
    path = ROOT / name
    assert sha(path) == h
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    stop = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    text = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():stop.start()]).lower() if 'a' <= c <= 'z')
    assert hashlib.sha256(text.encode()).hexdigest() == normalized_hash
    return np.array([ord(c) - 97 for c in text], dtype=np.int64)


def model(values, alphabet=26):
    parts, offsets, at = [], [], 0
    for order in range(4):
        codes = np.zeros(len(values) - order, dtype=np.int64)
        for position in range(order + 1):
            codes = codes * alphabet + values[position:position + len(codes)]
        counts = np.bincount(codes, minlength=alphabet ** (order + 1)).astype(np.float64).reshape(-1, alphabet)
        probabilities = (counts + .1) / (counts.sum(axis=1)[:, None] + alphabet * .1)
        weights = np.log(probabilities).ravel()
        offsets.append(at)
        at += len(weights)
        parts.append(weights)
    return np.concatenate(parts), np.array(offsets, dtype=np.int64)


def classes(raw):
    lengths = np.array([len(row) for row in raw.values()], dtype=np.int64)
    grid = np.full((len(raw), int(max(lengths))), -1, dtype=np.int64)
    for t in range(grid.shape[1]):
        mapping = {}
        for r, row in enumerate(raw.values()):
            if t < len(row):
                mapping.setdefault(row[t], len(mapping))
                grid[r, t] = mapping[row[t]]
    return grid, lengths


def generate(i, logp, offsets, book, control=False):
    rng = random.Random(seed('key', i))
    q = rng.sample(range(83), 83)
    slots = rng.sample(range(30), 26)
    phases = [rng.randrange(83)]
    for _ in range(136):
        phases.append((phases[-1] + rng.randint(30, 53)) % 83)
    plain = {}
    if i < 2:
        rng = random.Random(seed('plain', i))
        for name, length in zip(NAMES, LENGTHS):
            row, context = [], []
            for t in range(length):
                key = 0
                for c in context[-3:]:
                    key = key * 26 + c
                index = offsets[min(t, 3)] + key * 26
                probabilities = np.exp(logp[index:index + 26])
                c = rng.choices(range(26), weights=probabilities, k=1)[0]
                row.append(c)
                context.append(c)
            plain[name] = row
        source_offset = None
    else:
        source_offset = 200000 + 10000 * (i - 2)
        text = book[source_offset:source_offset + 1036]
        assert len(text) == 1036
        at = 0
        for name, length in zip(NAMES, LENGTHS):
            plain[name] = text[at:at + length].tolist()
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
    raw = {name: [inverse[(slots[c] - phases[t]) % 83] for t, c in enumerate(row)] for name, row in plain.items()}
    return {'index': i, 'kind': 'control' if control else 'positive', 'source_type': 'EXACT_LM' if i < 2 else 'BOOK',
            'source_offset': source_offset, 'q': q, 's': slots, 'K': phases, 'plain': plain, 'raw': raw,
            'key_sha256': digest({'q': q, 's': slots, 'K': phases}), 'plain_sha256': digest(plain), 'raw_sha256': digest(raw)}
