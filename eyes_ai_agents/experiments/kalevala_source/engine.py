"""N54 repeated-transition necessary source filter + unchanged N53 algebra."""
import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.source_linear import engine as linear
from experiments.overlap_blocks.engine import controls as raw_controls

HERE = Path(__file__).resolve().parent
NAMES, LENGTHS = linear.NAMES, linear.LENGTHS
sha, digest = linear.sha, linear.digest


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N54|2026102954|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def source():
    path = HERE / 'source_manifest.json'
    assert sha(path) == 'b83afcd3d70b24607243279dd70d5f19adcee3fc1e50c0a49bf9c2c11136ba4a'
    manifest = json.loads(path.read_text(encoding='utf-8'))
    assert sha(HERE / 'resources/receipt.json') == manifest['receipt_sha256']
    assert sha(HERE / 'PROTOCOL.md') == manifest['protocol_sha256']
    info = manifest['text']
    assert sha(ROOT / info['path']) == info['sha256']
    text = (ROOT / info['path']).read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    assert start and end
    normalized = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():end.start()]).lower() if 'a' <= c <= 'z')
    assert len(normalized) == manifest['normalized_letters'] == 643025
    assert hashlib.sha256(normalized.encode()).hexdigest() == manifest['normalized_sha256']
    return np.array([ord(c) - 97 for c in normalized], dtype=np.int64), manifest


def constraints(raw):
    first, result, at = {}, [], 0
    for name, row in raw.items():
        previous = 0
        for t, current in enumerate(row[:len(row) * 2 // 3]):
            pair = previous, current
            if pair in first:
                panel, position, absolute = first[pair]
                result.append({'pair': list(pair), 'first': [panel, position], 'second': [name, t],
                               'source_positions': [absolute, at + t]})
            else:
                first[pair] = name, t, at + t
            previous = current
        at += len(row)
    assert len(result) < 65535
    return result


@njit
def prefilter(values, positions, length, budget):
    available = len(values) - length + 1
    tested = min(available, budget)
    witnesses = np.full(tested, 65535, dtype=np.uint16)
    for offset in range(tested):
        for j in range(len(positions)):
            a, b = positions[j]
            if values[offset + a] != values[offset + b]:
                witnesses[offset] = j
                break
    return witnesses, tested == available


def fit(raw, values, counts, directory, label):
    records = constraints(raw)
    positions = np.array([r['source_positions'] for r in records], dtype=np.int64).reshape((-1, 2))
    witnesses, complete = prefilter(values, positions, 1036, 2000000)
    statuses = np.zeros(len(witnesses), dtype=np.uint8)
    descriptors, forms = linear.describe(raw)
    surviving_filter = np.flatnonzero(witnesses == 65535).tolist()
    for offset in surviving_filter:
        statuses[offset] = 1 + linear.classify(counts, offset, descriptors, forms, 83)[0]
    # 0filter rejection, 1linear contradiction, 2forced collision, 3q survivor, 4unknown.
    survivors = np.flatnonzero(statuses >= 3).tolist()
    selected = survivors[0] if survivors else None
    recovered = linear.recover(counts, selected, descriptors, forms) if selected is not None else None
    info = {'complete': bool(complete), 'candidates_tested': len(witnesses), 'constraints': records,
            'prefilter_survivors': surviving_filter, 'linear_calls': len(surviving_filter), 'survivors': survivors,
            'status_counts': {str(j): int(np.count_nonzero(statuses == j)) for j in range(5)},
            'selected_offset': selected, 'recovered': recovered,
            'frozen_selection_sha256': digest({'source_offset': selected, 'key': recovered}),
            'raw_sha256': digest(raw)}
    for field, data in (('witnesses', witnesses.astype('<u2').tobytes()), ('statuses', statuses.tobytes())):
        path = directory / f'{label}_{field}.bin'
        assert not path.exists(), 'Preserve original evidence arrays'
        path.write_bytes(data)
        info[field + '_path'] = path.relative_to(ROOT).as_posix()
        info[field + '_sha256'] = sha(path)
    return info


def plant(i, values):
    rng = random.Random(seed('plant', i))
    q = [0, 1] + rng.sample(range(2, 83), 81)
    s = rng.sample(range(1, 83), 26)
    offset = rng.randrange(len(values) - 1036 + 1)
    inverse = {position: label for label, position in enumerate(q)}
    text = values[offset:offset + 1036].tolist()
    raw, plain, at = {}, {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name] = text[at:at + n]
        coordinate, row = 0, []
        for c in plain[name]:
            coordinate = (coordinate + s[c]) % 83
            row.append(inverse[coordinate])
        raw[name] = row
        at += n
    return {'index': i, 'source': 'kalevala-crawford-5186', 'q': q, 's': s, 'offset': offset,
            'raw': raw, 'plain': plain, 'key_sha256': digest({'q': q, 's': s}),
            'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}
