"""N44 domain-separated seeds and cross-author plants, not a language scorer."""
import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_assignment.inputs import encode, NAMES, LENGTHS, prefix


def seed(role, i, H=None):
    value = f'N44|2026102844|{role}|{i}|{H}'.encode()
    return int.from_bytes(hashlib.sha256(value).digest()[:4], 'big') & 0x7fffffff


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source():
    path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    assert start and end
    letters = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():end.start()]).lower() if 'a' <= c <= 'z')
    assert len(letters) == 332392
    assert hashlib.sha256(letters.encode()).hexdigest() == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    return [ord(c) - 97 for c in letters]


def plant(i, values):
    offset = 5000 + 2000 * i
    passage = values[offset:offset + 1036]
    if len(passage) != 1036:
        return {'index': i, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT', 'available_cells': len(passage)}
    rng = random.Random(seed('plant', i))
    initial = rng.sample(range(83), 83)
    selectors = rng.sample(range(1, 83), 26)
    plain, raw, at = {}, {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name] = passage[at:at + n]
        raw[name] = encode([selectors[c] for c in plain[name]], initial)
        at += n
    return {'index': i, 'offset': offset, 'status': 'AVAILABLE', 'initial': initial,
            'selectors': selectors, 'plain': plain, 'raw': raw}


def overlap_check(plants):
    prior = {}
    for name in ('reserve_assignment', 'unknown_top'):
        report = json.loads((ROOT / f'results/{name}.json').read_text())
        for p in report['plants']:
            if 'planted_key_sha256' in p:
                prior.setdefault(p['planted_key_sha256'], []).append([name, p['index']])
    seen, records = set(), []
    for p in plants:
        if p['status'] != 'AVAILABLE':
            records.append({'index': p['index'], 'status': p['status']})
            continue
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposed = key in prior or key in seen
        records.append({'index': p['index'], 'key_sha256': key, 'prior_matches': prior.get(key, []),
                        'duplicate_within_new_plants': key in seen, 'status': 'UNKNOWN_EXPOSED_KEY' if exposed else 'UNEXPOSED_KEY'})
        seen.add(key)
    return records
