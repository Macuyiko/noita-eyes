"""N38 synthetic inputs; no search or language scorer."""
import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026102838
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
CORPUS_HASH = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
SOURCE_HASH = '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
NORMALIZED_HASH = '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def source():
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == SOURCE_HASH
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    assert start and end
    body = unicodedata.normalize('NFC', text[start.end():end.start()]).lower()
    body = ''.join(c for c in body if 'a' <= c <= 'z')
    assert hashlib.sha256(body.encode()).hexdigest() == NORMALIZED_HASH
    return [ord(c) - 97 for c in body]


def canonical(q):
    n = len(q)
    origin = q[0]
    factor = pow((q[1] - origin) % n, -1, n)
    return [(v - origin) * factor % n for v in q]


def plant(index, values):
    offset = 419000 + 1200 * index
    passage = values[offset:offset + 1036]
    if len(passage) != 1036:
        return {'index': index, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT',
                'available_cells': len(passage)}
    plain, at = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = passage[at:at + length]
        at += length
    rng = random.Random(SEED + 100 + index)
    q = [0] + rng.sample(range(1, 83), 82)
    increments = rng.sample(range(1, 83), 26)
    order = [q.index(v) for v in range(83)]
    raw = {}
    for name, row in plain.items():
        position, encoded = 0, []
        for letter in row:
            position = (position + increments[letter]) % 83
            encoded.append(order[position])
        raw[name] = encoded
    return {'index': index, 'offset': offset, 'status': 'AVAILABLE', 'plain': plain,
            'q': q, 'increments': increments, 'raw': raw}


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def coverage(raw, n):
    return sorted({c for row in raw.values() for c in row}) == list(range(n))
