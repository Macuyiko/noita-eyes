"""N71 canonical inputs, unchanged N44 controls and supplied mechanical plants."""
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N71|2026102971|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def corpus():
    path = ROOT / 'data/corpus.json'
    assert sha(path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads(path.read_text())
    raw = data['full']
    assert list(raw) == list(NAMES) and tuple(map(len, raw.values())) == LENGTHS
    return raw


def controls(raw):
    mask = ROOT / 'results/conditional_gap.json'
    old = ROOT / 'results/joint_reserve_language.json'
    assert sha(mask) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    assert sha(old) == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    pinned = json.loads(mask.read_text())['mask_fixed_indices']
    metadata = json.loads(old.read_text())['raw_control_metadata']
    result = []
    for i in range(16):
        control_seed = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{i}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng, control = random.Random(control_seed), {}
        for name in NAMES:
            row = raw[name]
            split = 2 * len(row) // 3
            first, last = Counter(row[:split]), Counter(row[split:])
            fixed = {row[t] for t in pinned[name]}
            groups = defaultdict(list)
            for c in range(83):
                if c not in fixed:
                    groups[first[c], last[c]].append(c)
            rename = list(range(83))
            for _, members in sorted(groups.items()):
                for c, v in zip(members, rng.sample(members, len(members))):
                    rename[c] = v
            control[name] = [rename[c] for c in row]
        assert digest(control) == metadata[i]['raw_sha256']
        result.append(control)
    return result


def positive(i):
    rng = random.Random(seed('positive', i))
    q, s = rng.sample(range(83), 83), rng.sample(range(1, 83), 26)
    plain = {name: [rng.randrange(26) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
    inverse = [q.index(j) for j in range(83)]
    raw = {}
    for name, row in plain.items():
        previous, output = 0, []
        for letter in row:
            previous = inverse[(q[previous] + s[letter]) % 83]
            output.append(previous)
        raw[name] = output
    return {'index': i, 'q': q, 's': s, 'plain': plain, 'raw': raw,
            'key_sha256': digest({'q': q, 's': s}), 'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}
