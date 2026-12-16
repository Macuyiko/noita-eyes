"""N45 stdlib-only mechanical positives and unchanged N44 raw controls."""
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N45|2026102845|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def control_seed(j):
    return int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{j}|None'.encode()).digest()[:4], 'big') & 2147483647


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def encode(codes, initial):
    deck, raw = list(initial), []
    for h in codes:
        deck[0], deck[h] = deck[h], deck[0]
        raw.append(deck[0])
        deck = deck[:1] + deck[-1:] + deck[1:-1]
    return raw


def positive(i):
    rng = random.Random(seed('positive', i))
    initial = rng.sample(range(83), 83)
    active = rng.sample(range(1, 83), 26)
    codes = {name: [rng.choice(active) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
    raw = {name: encode(row, initial) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'selectors': active, 'codes': codes, 'raw': raw}


def tiny_inputs():
    rng, result = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            initial = rng.sample(range(5), 5)
            active = rng.sample(range(1, 5), 2)
            codes = {str(j): [rng.choice(active) for _ in range(12)] for j in range(3)}
            raw = {name: encode(row, initial) for name, row in codes.items()}
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        result.append(raw)
    return result


def raw_controls(corpus):
    mask_report = ROOT / 'results/conditional_gap.json'
    assert sha(mask_report) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    pinned = {name: set(xs) for name, xs in json.loads(mask_report.read_text())['mask_fixed_indices'].items()}
    original = json.loads((ROOT / 'results/joint_reserve_language.json').read_text())
    assert sha(ROOT / 'results/joint_reserve_language.json') == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    output = []
    for j in range(16):
        rng, raw = random.Random(control_seed(j)), {}
        for name in NAMES:
            row, groups = corpus[name], defaultdict(list)
            cut = 2 * len(row) // 3
            train, suffix = Counter(row[:cut]), Counter(row[cut:])
            fixed = {row[t] for t in pinned[name]}
            for c in range(83):
                if c not in fixed:
                    groups[train[c], suffix[c]].append(c)
            rename = list(range(83))
            for _, members in sorted(groups.items()):
                for c, image in zip(members, rng.sample(members, len(members))):
                    rename[c] = image
            raw[name] = [rename[c] for c in row]
            assert Counter(raw[name][:cut]) == train and Counter(raw[name][cut:]) == suffix
            assert all(raw[name][t] == row[t] for t in pinned[name])
            assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
        assert digest(raw) == original['raw_control_metadata'][j]['raw_sha256']
        output.append(raw)
    return output
