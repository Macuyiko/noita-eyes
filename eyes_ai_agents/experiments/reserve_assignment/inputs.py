"""Fresh N41 conditional plants, not a plaintext scorer or Noita replacement."""
import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026102841
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def source():
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    letters = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():end.start()]).lower() if 'a' <= c <= 'z')
    assert hashlib.sha256(letters.encode()).hexdigest() == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    return [ord(c) - 97 for c in letters]


def encode(selectors, initial):
    deck, output = list(initial), []
    for h in selectors:
        deck[0], deck[h] = deck[h], deck[0]
        output.append(deck[0])
        deck = deck[:1] + deck[-1:] + deck[1:-1]
    return output


def plant(index, letters):
    offset = 200000 + 1200 * index
    passage = letters[offset:offset + 1036]
    if len(passage) != 1036:
        return {'index': index, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT', 'available_cells': len(passage)}
    rng = random.Random(SEED + 100 + index)
    initial = rng.sample(range(83), 83)
    selectors = rng.sample(range(1, 83), 26)
    plain, raw, at = {}, {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = passage[at:at + length]
        raw[name] = encode([selectors[c] for c in plain[name]], initial)
        at += length
    return {'index': index, 'offset': offset, 'status': 'AVAILABLE', 'initial': initial,
            'selectors': selectors, 'plain': plain, 'raw': raw}


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}
