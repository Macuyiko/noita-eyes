"""Minimal Eyes corpus utilities. Standard library only; no plaintext assumptions."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
HEADER = re.compile(r'Message (\d+) \((East|West) (\d+)\)')


def decode_pair(top, bottom, row=0):
    """Return (values, coordinate triples); coordinates are zero-based."""
    if not top or not bottom or any(c not in '01234' for c in top + bottom):
        raise ValueError('expected two nonempty rows of digits 0..4')
    a = b = 0
    upright = True
    values, positions = [], []
    while a < len(top) or b < len(bottom):
        if upright:
            if a + 2 > len(top) or b + 1 > len(bottom):
                raise ValueError('incomplete upright triangle')
            digits = top[a:a + 2] + bottom[b]
            coords = ((row, a), (row, a + 1), (row + 1, b))
            a += 2
            b += 1
        else:
            if a + 1 > len(top) or b + 2 > len(bottom):
                raise ValueError('incomplete inverted triangle')
            digits = bottom[b + 1] + bottom[b] + top[a]
            coords = ((row + 1, b + 1), (row + 1, b), (row, a))
            a += 1
            b += 2
        values.append(int(digits, 5))
        positions.append(coords)
        upright = not upright
    return values, positions


def parse_transcription(path=ROOT / 'data/raw/messages.txt'):
    """Parse only numbered glyph blocks; ignore legacy prose outside them.

    Unexpected content *inside* a glyph block is an error, not a silent omission.
    """
    rows = {}
    current = None
    seen = []
    for raw in Path(path).read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        match = HEADER.fullmatch(line)
        if match:
            index, side, number = match.groups()
            name = side[0] + number
            if name in rows or int(index) != len(seen):
                raise ValueError('duplicate panel or unexpected panel index')
            seen.append(name)
            rows[name] = []
            current = name
        elif not line:
            if current is not None and not rows[current]:
                raise ValueError('empty panel')
            current = None
        elif current is not None:
            if not re.fullmatch(r'[0-4]+5', line):
                raise ValueError(f'invalid glyph row in {current}: {line!r}')
            rows[current].append(line[:-1])
    if tuple(seen) != NAMES:
        raise ValueError('expected exactly the nine ordered panels')
    corpus, coordinates = {}, {}
    for name in NAMES:
        rs = rows[name]
        if not rs or len(rs) % 2:
            raise ValueError(f'{name}: expected nonempty paired rows')
        values, coords = [], []
        for i in range(0, len(rs), 2):
            v, c = decode_pair(rs[i], rs[i + 1], i)
            values.extend(v)
            coords.extend(c)
        corpus[name], coordinates[name] = values, coords
    return corpus, coordinates


def validate(corpus):
    if set(corpus) != set(NAMES):
        raise ValueError('wrong panel set')
    for name, length in zip(NAMES, LENGTHS):
        seq = corpus[name]
        if not isinstance(seq, list) or len(seq) != length:
            raise ValueError(f'{name}: expected {length} full symbols')
        if any(type(v) is not int or not 0 <= v <= 82 for v in seq):
            raise ValueError(f'{name}: invalid trigram value')
    return corpus


def load_corpus(path=ROOT / 'data/corpus.json'):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if data.get('schema') != 'eyes-full-ciphertext-v1':
        raise ValueError('not the full canonical ciphertext schema')
    return validate(data['full'])


def pattern(sequence):
    """Canonical equality pattern: [7,3,7] -> (0,1,0)."""
    ids = {}
    return tuple(ids.setdefault(value, len(ids)) for value in sequence)


def partial_bijection(left, right):
    """Return observed label pairs, or None on a conflict. Never fill missing edges."""
    if len(left) != len(right):
        raise ValueError('unequal window lengths')
    forward, backward = {}, {}
    for a, b in zip(left, right):
        if (a in forward and forward[a] != b) or (b in backward and backward[b] != a):
            return None
        forward[a], backward[b] = b, a
    return forward
