"""Frozen N36input regeneration only; no optimizer or candidate selection."""
import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 2026102836
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
RESULT_HASH = 'b7c1b09f3cdd955b1fd930dc3e694386560c4d796db98db5e5814435757aaf4c'
AUDIT_HASH = '9bcebb1544ae99f9fdb0dbc59baa42a171ae8abb06a9ac07e17ec49eb22d4afa'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def load():
    path = ROOT / 'results/increment_entropy.json'
    audit_path = ROOT / 'results/increment_entropy_audit.json'
    assert sha(path) == RESULT_HASH and sha(audit_path) == AUDIT_HASH
    report = json.loads(path.read_text())
    assert json.loads(audit_path.read_text())['report_sha256'] == RESULT_HASH
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['seed'] == SEED and len(report['full_plants']) == 8
    assert report['capability_gate_passed'] is False
    return report


def source():
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    body = unicodedata.normalize('NFC', text[start.end():end.start()]).lower()
    body = ''.join(c for c in body if 'a' <= c <= 'z')
    assert hashlib.sha256(body.encode()).hexdigest() == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    return [ord(c) - 97 for c in body]


def plant(index, values):
    offset = 302023 + 75000 + 5000 * index
    passage = values[offset:offset + 1036]
    assert len(passage) == 1036
    plain, at = {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name], at = passage[at:at + n], at + n
    rng = random.Random(SEED + 100 + index)
    q = [0] + rng.sample(range(1, 83), 82)
    increments = rng.sample(range(1, 83), 26)
    order = [q.index(p) for p in range(83)]
    raw = {}
    for name, row in plain.items():
        position, encoded = 0, []
        for letter in row:
            position = (position + increments[letter]) % 83
            encoded.append(order[position])
        raw[name] = encoded
    return offset, plain, q, increments, raw


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}
