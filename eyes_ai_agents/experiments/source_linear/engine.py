"""N53 26-variable known-source equations; no Noita fitting."""
import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N53|2026102953|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def source(which):
    path, expected = (
        ('experiments/reserve_plaintext/resources/frankenstein.txt', '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42')
        if which == 'frankenstein' else
        ('experiments/homophonic_language/resources/en.txt', '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'))
    assert which in {'frankenstein', 'holmes'} and sha(ROOT / path) == expected
    text = (ROOT / path).read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    assert start and end
    letters = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():end.start()]).lower() if 'a' <= c <= 'z')
    if which == 'frankenstein':
        assert len(letters) == 332392 and hashlib.sha256(letters.encode()).hexdigest() == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    return np.array([ord(c) - 97 for c in letters], dtype=np.int64), {
        'path': path, 'sha256': expected, 'normalized_letters': len(letters),
        'normalized_sha256': hashlib.sha256(letters.encode()).hexdigest()}


def table(values, alphabet=26):
    counts = np.zeros((len(values) + 1, alphabet), dtype=np.int64)
    for j, c in enumerate(values):
        counts[j + 1] = counts[j]
        counts[j + 1, c] += 1
    return counts


def describe(raw, p=83):
    # A q-coordinate is (counts[end]-counts[start]).s, except fixed q0/q1.
    forms = np.full((p, 2), -1, dtype=np.int64)
    forms[0] = forms[1] = (0, 0)
    descriptors, at = [], 0
    for row in raw.values():
        for t, c in enumerate(row[:2 * len(row) // 3]):
            start, end = at, at + t + 1
            if c in (0, 1):
                descriptors.append((start, end, 0, 0, c))
            elif forms[c, 0] < 0:
                forms[c] = (start, end)
            else:
                a, b = forms[c]
                descriptors.append((start, end, a, b, 0))
        at += len(row)
    return np.array(descriptors, dtype=np.int64).reshape((-1, 5)), forms


@njit
def eliminate(matrix, p):
    n = matrix.shape[1] - 1
    basis = np.zeros((n, n + 1), dtype=np.int64)
    active = np.zeros(n, dtype=np.uint8)
    inverses = np.zeros(p, dtype=np.int64)
    inverses[1] = 1
    for a in range(2, p):
        inverses[a] = (p - (p // a) * inverses[p % a]) % p
    for r in range(matrix.shape[0]):
        row = matrix[r].copy() % p
        for j in range(n):
            a = row[j]
            if not a:
                continue
            if active[j]:
                for k in range(j, n + 1):
                    row[k] = (row[k] - a * basis[j, k]) % p
            else:
                basis[j] = row * inverses[a] % p
                active[j] = 1
                break
        else:
            if row[n] != 0:
                return False, basis, active
    return True, basis, active


@njit
def project(coefficients, basis, active, p):
    n = len(coefficients)
    row = coefficients.copy() % p
    value = 0
    for j in range(n):
        if active[j] and row[j]:
            a = row[j]
            value = (value + a * basis[j, n]) % p
            for k in range(j, n):
                row[k] = (row[k] - a * basis[j, k]) % p
    out = np.zeros(n + 1, dtype=np.int64)
    out[:n] = row
    out[n] = value
    return out


@njit
def classify(counts, offset, descriptors, forms, p):
    n = counts.shape[1]
    # Rows are made lazily: inconsistent wrong offsets need not process later rows.
    basis = np.zeros((n, n + 1), dtype=np.int64)
    active = np.zeros(n, dtype=np.uint8)
    inv = np.zeros(p, dtype=np.int64)
    inv[1] = 1
    for a in range(2, p):
        inv[a] = (p - (p // a) * inv[p % a]) % p
    for r in range(len(descriptors)):
        start, end, a, b, rhs = descriptors[r]
        row = np.zeros(n + 1, dtype=np.int64)
        row[:n] = (counts[offset + end] - counts[offset + start] - counts[offset + b] + counts[offset + a]) % p
        row[n] = rhs
        for j in range(n):
            factor = row[j]
            if not factor:
                continue
            if active[j]:
                for k in range(j, n + 1):
                    row[k] = (row[k] - factor * basis[j, k]) % p
            else:
                basis[j] = row * inv[factor] % p
                active[j] = 1
                break
        else:
            if row[n]:
                return 0, basis, active
    q = np.zeros((p, n + 1), dtype=np.int64)
    seen = np.zeros(p, dtype=np.uint8)
    q[1, n] = 1
    seen[0] = seen[1] = 1
    complete = True
    for c in range(2, p):
        a, b = forms[c]
        if a < 0:
            complete = False
            continue
        seen[c] = 1
        q[c] = project(counts[offset + b] - counts[offset + a], basis, active, p)
        if np.any(q[c, :n]):
            complete = False
    for a in range(p):
        if seen[a]:
            for b in range(a):
                if seen[b] and np.all(q[a] == q[b]):
                    return 1, basis, active
    increments = np.zeros((n, n + 1), dtype=np.int64)
    for j in range(n):
        unit = np.zeros(n, dtype=np.int64)
        unit[j] = 1
        increments[j] = project(unit, basis, active, p)
        if np.all(increments[j] == 0):
            return 1, basis, active
        for k in range(j):
            if np.all(increments[j] == increments[k]):
                return 1, basis, active
    return 2 if complete else 3, basis, active


@njit
def scan(counts, descriptors, forms, length, max_candidates, p=83):
    available = len(counts) - length
    tested = min(available, max_candidates)
    status = np.empty(tested, dtype=np.uint8)
    for offset in range(tested):
        status[offset] = classify(counts, offset, descriptors, forms, p)[0]
    return status, tested == available


def recover(counts, offset, descriptors, forms, p=83):
    status, basis, active = classify(counts, offset, descriptors, forms, p)
    if status < 2:
        return {'status': int(status), 'q': None, 's': None}
    alphabet = counts.shape[1]
    q = [0, 1] + [None] * (p - 2)
    for c in range(2, p):
        start, end = forms[c]
        if start >= 0:
            result = project(counts[offset + end] - counts[offset + start], basis, active, p)
            if not np.any(result[:-1]):
                q[c] = int(result[-1])
    s = []
    for j in range(alphabet):
        unit = np.zeros(alphabet, dtype=np.int64)
        unit[j] = 1
        result = project(unit, basis, active, p)
        s.append(None if np.any(result[:-1]) else int(result[-1]))
    return {'status': int(status), 'q': q, 's': s}


def plant(i, frankenstein, holmes):
    generator = random.Random(seed('plant', i))
    q = [0, 1] + generator.sample(range(2, 83), 81)
    s = generator.sample(range(1, 83), 26)
    source_values = frankenstein if i < 8 else holmes
    offset = generator.randrange(len(source_values) - 1036 + 1)
    text = source_values[offset:offset + 1036].tolist()
    inverse = {x: c for c, x in enumerate(q)}
    plain, raw, at = {}, {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name] = text[at:at + n]
        coordinate = 0
        row = []
        for c in plain[name]:
            coordinate = (coordinate + s[c]) % 83
            row.append(inverse[coordinate])
        raw[name] = row
        at += n
    return {'index': i, 'source': 'frankenstein' if i < 8 else 'holmes', 'offset': offset,
            'q': q, 's': s, 'plain': plain, 'raw': raw,
            'key_sha256': digest({'q': q, 's': s}), 'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}


def validate_key(q, s, p=83):
    assert len(q) == p and sorted(q) == list(range(p)) and q[:2] == [0, 1]
    assert len(set(s)) == len(s) and all(type(c) is int and 0 < c < p for c in s)


def evaluate(p, selected_offset, recovered):
    if recovered is None:
        return {'gate_passed': False, 'status': 'NO_SURVIVOR', 'suffix_correct': None}
    q, s = recovered['q'], recovered['s']
    prefix_letters = {c for row in p['plain'].values() for c in row[:2 * len(row) // 3]}
    q_exact = q == p['q']
    s_exact = all(s[c] == p['s'][c] for c in prefix_letters)
    inverse = {value: c for c, value in enumerate(s) if value is not None}
    decoded, correct, unknown, total = {}, 0, 0, 0
    for name, row in p['raw'].items():
        previous, out = 0, []
        for t, current in enumerate(row):
            letter = None if q[current] is None or q[previous] is None else inverse.get((q[current] - q[previous]) % 83)
            out.append(letter)
            if t >= 2 * len(row) // 3:
                total += 1
                unknown += letter is None
                correct += letter == p['plain'][name][t]
            previous = current
        decoded[name] = out
    return {'gate_passed': p['index'] < 8 and selected_offset == p['offset'] and q_exact and s_exact and correct >= 0.9 * total,
            'selected_true_offset': selected_offset == p['offset'] if p['index'] < 8 else False,
            'q_exact': q_exact, 'prefix_s_exact': s_exact, 'known_s': sum(x is not None for x in s),
            'suffix_correct': correct, 'suffix_total': total, 'suffix_unknown': unknown,
            'decoded': decoded, 'recovered_key_sha256': digest({'q': q, 's': s})}
