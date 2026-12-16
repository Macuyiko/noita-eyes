"""N75 sources, causal mechanics and fresh plants; not imported by worker."""
import hashlib
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
ALPHABET = 'abcdefghiklmnopqrstuvwxyz'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i, r=0):
    return int.from_bytes(hashlib.sha256(f'N75|2026103075|{role}|{i}|{r}'.encode()).digest()[:4], 'big') & 0x7fffffff


def source(which):
    path, expected, normalized = (
        ('experiments/homophonic_language/resources/en.txt', '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0', '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331')
        if which == 'holmes' else
        ('experiments/reserve_plaintext/resources/frankenstein.txt', '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42', '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'))
    assert which in ('holmes', 'frankenstein') and sha(ROOT / path) == expected
    text = (ROOT / path).read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M).end()
    stop = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M).start()
    original = ''.join(c for c in unicodedata.normalize('NFC', text[start:stop]).lower() if 'a' <= c <= 'z')
    assert hashlib.sha256(original.encode()).hexdigest() == normalized
    folded = original.replace('j', 'i')
    values = np.array([ALPHABET.index(c) for c in folded], dtype=np.int64)
    return values, {'path': path, 'raw_sha256': expected, 'original26_sha256': normalized,
                    'folded25_sha256': hashlib.sha256(folded.encode()).hexdigest(), 'length': len(values)}


def model(training, a):
    counts = []
    for order in range(4):
        code = np.zeros(len(training) - order, dtype=np.int64)
        for j in range(order + 1):
            code = code * a + training[j:j + len(code)]
        counts.append(np.bincount(code, minlength=a ** (order + 1)).reshape((-1, a)).astype(float))
    p = (counts[0] + .5) / (counts[0].sum() + .5 * a)
    probabilities = [p.ravel().copy()]
    for order in range(1, 4):
        prior = probabilities[-1].reshape((-1, a))
        p = (counts[order] + 20 * np.tile(prior, (a, 1))) / (counts[order].sum(axis=1)[:, None] + 20)
        probabilities.append(p.ravel().copy())
    return np.log(probabilities[3]), probabilities[0], probabilities


def transform(raw):
    codes, states = {}, {}
    for name, row in raw.items():
        h, out, history = 0, [], []
        for x in row:
            assert type(x) is int and 0 <= x < 83
            history.append(h)
            out.append((x % 25 + h) % 25)
            h = (h + x // 25) % 25
        codes[name], states[name] = out, history
    return codes, states


def encode(plain, key, rng):
    inverse = [key.index(p) for p in range(25)]
    raw = {}
    for name, row in plain.items():
        h, previous, out = 0, None, []
        for letter in row:
            payload = (inverse[letter] - h) % 25
            legal = [tag for tag in range(4 if payload <= 7 else 3) if 25 * tag + payload != previous]
            assert len(legal) >= 2
            tag = rng.choice(legal)
            previous = 25 * tag + payload
            out.append(previous)
            h = (h + tag) % 25
        raw[name] = out
    return raw


def chunks(values):
    assert len(values) == 1036
    output, start = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        output[name] = list(map(int, values[start:start + length]))
        start += length
    return output


def positive(i, holmes, frankenstein):
    values = holmes[len(holmes) * 8 // 10 + 3000 * i:len(holmes) * 8 // 10 + 3000 * i + 1036] if i < 2 else frankenstein[240000 + (i - 2) * 10000:241036 + (i - 2) * 10000]
    plain = chunks(values)
    key = random.Random(seed('key', i)).sample(range(25), 25)
    raw = encode(plain, key, random.Random(seed('carrier', i)))
    return {'index': i, 'key': key, 'key_sha256': digest(key), 'plain': plain, 'plain_sha256': digest(plain),
            'raw': raw, 'raw_sha256': digest(raw)}


def corpus():
    path = ROOT / 'data/corpus.json'
    assert sha(path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads(path.read_text())['full']
    assert list(raw) == list(NAMES) and tuple(map(len, raw.values())) == LENGTHS
    return raw


def controls(raw):
    mask_path, old_path = ROOT / 'results/conditional_gap.json', ROOT / 'results/joint_reserve_language.json'
    assert sha(mask_path) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    assert sha(old_path) == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    pinned = json.loads(mask_path.read_text())['mask_fixed_indices']
    expected = json.loads(old_path.read_text())['raw_control_metadata']
    result = []
    for i in range(16):
        k = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{i}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng, changed = random.Random(k), {}
        for name, row in raw.items():
            cut = 2 * len(row) // 3
            first, last, fixed = Counter(row[:cut]), Counter(row[cut:]), {row[t] for t in pinned[name]}
            groups = defaultdict(list)
            for x in range(83):
                if x not in fixed:
                    groups[first[x], last[x]].append(x)
            f = list(range(83))
            for _, members in sorted(groups.items()):
                for x, image in zip(members, rng.sample(members, len(members))):
                    f[x] = image
            changed[name] = [f[x] for x in row]
        assert digest(changed) == expected[i]['raw_sha256']
        result.append(changed)
    return result
