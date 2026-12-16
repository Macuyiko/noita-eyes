"""N70 truth/source generation, never available in fitting worker inputs."""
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
    return int.from_bytes(hashlib.sha256(f'N70|2026102970|{role}|{i}|{r}'.encode()).digest()[:4], 'big') & 0x7fffffff


def model():
    old = ROOT / 'results/column_language.json'
    audit = ROOT / 'results/column_language_audit.json'
    assert sha(old) == 'e2022b27a2643312c03e9784085cb5d480cca08583a80335bc94369e89f1671b'
    assert sha(audit) == '2e7090d6d0ddac1b9f6ac59bd1bd3c13c4c7ae79ffa6ee0c62832f3befed7b4c'
    path = ROOT / 'results/column_language_model.npz'
    assert sha(path) == json.loads(old.read_text())['hashes'][path.relative_to(ROOT).as_posix()]
    with np.load(path, allow_pickle=False) as data:
        return data['logp'].copy(), data['offsets'].copy()


def book():
    path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    text = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():end.start()]).lower() if 'a' <= c <= 'z')
    assert len(text) == 332392 and hashlib.sha256(text.encode()).hexdigest() == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    return [ord(c) - 97 for c in text]


def generate(i, logp, offsets, source, control=False):
    rng = random.Random(seed('key', i))
    q, s = rng.sample(range(83), 83), rng.sample(range(30), 26)
    K = [rng.randrange(83)]
    for _ in range(136):
        K.append((K[-1] + rng.randint(30, 53)) % 83)
    plain = {}
    if i < 2:
        rng = random.Random(seed('plain', i))
        for name, length in zip(NAMES, LENGTHS):
            row = []
            for t in range(length):
                code = 0
                for p in row[-3:]:
                    code = 26 * code + p
                at = offsets[min(t, 3)] + code * 26
                row.append(rng.choices(range(26), weights=np.exp(logp[at:at + 26]), k=1)[0])
            plain[name] = row
    else:
        offset, cursor = 220000 + 10000 * (i - 2), 0
        for name, length in zip(NAMES, LENGTHS):
            plain[name] = source[offset + cursor:offset + cursor + length]
            cursor += length
    if control:
        rng = random.Random(seed('shuffle', i))
        for name, row in plain.items():
            cut = 2 * len(row) // 3
            left, right = row[:cut], row[cut:]
            rng.shuffle(left)
            rng.shuffle(right)
            plain[name] = left + right
    inv = [q.index(j) for j in range(83)]
    raw = {name: [inv[(s[p] - K[t]) % 83] for t, p in enumerate(row)] for name, row in plain.items()}
    return {'index': i + 4 * control, 'kind': 'control' if control else 'positive', 'q': q, 's': s, 'K': K,
            'plain': plain, 'raw': raw, 'key_sha256': digest({'q': q, 's': s, 'K': K}),
            'plain_sha256': digest(plain), 'raw_sha256': digest(raw)}


def small_model(training, a):
    blocks, offsets, at = [], [], 0
    for order in range(4):
        counts = np.zeros((a ** order, a))
        for t in range(order, len(training)):
            context = 0
            for p in training[t - order:t]:
                context = a * context + p
            counts[context, training[t]] += 1
        block = np.log((counts + .1) / (counts.sum(axis=1)[:, None] + .1 * a)).ravel()
        offsets.append(at)
        blocks.append(block)
        at += len(block)
    return np.concatenate(blocks), np.array(offsets, dtype=np.int64)


def tiny(i):
    rng = random.Random(seed('tiny', i))
    training = [rng.randrange(3) for _ in range(120)]
    lengths = np.array([5 + (i + r) % 3 for r in range(2 + i % 2)], dtype=np.int64)
    raw = np.full((len(lengths), int(max(lengths))), -1, dtype=np.int64)
    for r, length in enumerate(lengths):
        raw[r, :length] = [rng.randrange(7) for _ in range(length)]
    return training, raw, lengths
