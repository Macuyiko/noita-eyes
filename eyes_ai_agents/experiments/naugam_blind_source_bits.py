"""Book-wide necessary equal-head return tests with arbitrary distinct letter slots."""
import hashlib
import json
import random
import re
from pathlib import Path

import numpy as np

base = Path(__file__).parent
source = base / 'kalevala_source/resources/text.bin'
corpus = base.parent / 'data/corpus.json'
length = 120


def encrypt(text, distance, spin, rng):
    root = rng.sample(range(83), 83)
    heads = rng.sample(range(37), 26)
    deck = root.copy()
    result = []
    for ch in text:
        i = heads[ch - 97]
        result.append(deck[i])
        j = (i + distance) % 83
        deck[i], deck[j] = deck[j], deck[i]
        deck = deck[-spin:] + deck[:-spin]
    return result, [root, heads, distance, spin]


def returns(ct):
    seen = {}
    for j, c in enumerate(ct):
        if c in seen:
            yield seen[c], j
        seen[c] = j


def scan(ct, equality, limit, true_start=None, true_rate=None):
    # Bit j denotes book start j. Shift the global equality mask to local offset i.
    bounded = (1 << limit) - 1
    windows = [(j-i, equality[j-i] >> i) for i, j in returns(ct)]
    possible = 0
    pairs = 0
    recovered = None
    for rate in range(1, 83):
        selected = bounded
        for gap, mask in windows:
            if (1 + gap*rate) % 83 >= gap:
                selected &= ~mask
        possible |= selected
        pairs += selected.bit_count()
        if rate == true_rate:
            recovered = bool((selected >> true_start) & 1)
    return dict(locations=possible.bit_count(), pairs=pairs, true_pair=recovered)


if __name__ == '__main__':
    prose = re.sub('[^a-z]', '', source.read_bytes().decode('utf-8-sig').lower()).encode()
    arr = np.frombuffer(prose, dtype=np.uint8)
    equality = {g: int.from_bytes(np.packbits(arr[:-g] == arr[g:], bitorder='little').tobytes(), 'little')
                for g in range(1, length + 16)}
    limit = len(prose) - length - 16 + 1
    rng = random.Random(1951001)
    plants = []
    for d, s in [(33, 8), (30, 11), (19, 21), (13, 31)]:
        start = rng.randrange(limit)
        ct, key = encrypt(prose[start:start+length+16], d, s, rng)
        rate = s * pow(d, -1, 83) % 83
        row = ct[:length]
        actual = scan(row, equality, limit, start, rate)
        assert actual['true_pair']
        extended = scan(ct, equality, limit, start, rate)
        assert extended['true_pair']
        control = scan(row[60:]+row[:60], equality, limit)
        plants.append(dict(start=start, rate=rate, actual=actual, control=control, extended=extended,
                           key_sha256=hashlib.sha256(json.dumps(key).encode()).hexdigest()))
    gate = all(p['actual']['locations'] == 1 for p in plants)
    target = {}
    if gate:
        for name, row in json.loads(corpus.read_bytes())['full'].items():
            if len(row) >= length:
                target[name] = scan(row[:length], equality, limit)
    report = dict(book_starts=limit, plants=plants, gate=gate, target=target,
                  split='120 fit, 16 continuation; all starts with room for both. Target raw[0,120) if gated.',
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source, corpus, Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report, indent=2))
    print(limit, [(p['actual']['locations'], p['control']['locations'],p['extended']['locations']) for p in plants])
