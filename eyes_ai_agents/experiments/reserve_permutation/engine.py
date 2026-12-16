"""N49 exact full-model translation and streaming CNF; NO search backend."""
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.token_union.inputs import NAMES, LENGTHS, digest, sha, prefix, raw_controls


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N49|2026102849|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def encode(codes, initial, R):
    assert R[0] == 0 and sorted(R) == list(range(len(initial)))
    deck, raw = list(initial), []
    for h in codes:
        assert 0 < h < len(deck)
        deck[0], deck[h] = deck[h], deck[0]
        raw.append(deck[0])
        after = [None] * len(deck)
        for p, card in enumerate(deck):
            after[R[p]] = card
        deck = after
    return raw


def physical_support(raw, initial, R):
    support, codes = set(), {}
    for name, values in raw.items():
        deck, row = list(initial), []
        for card in values:
            h = deck.index(card)
            if h == 0:
                return None, None
            row.append(h)
            support.add(h)
            deck[0], deck[h] = deck[h], deck[0]
            after = [None] * len(deck)
            for p, c in enumerate(deck):
                after[R[p]] = c
            deck = after
        codes[name] = row
    return sorted(support), codes


def tokens(raw, H, n):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'status': 'REJECTED_TOP_ZERO', 'top': H, 'witness': [name, 0, H]}
    labels = [c for c in range(n) if c != H]
    index = {c: i for i, c in enumerate(labels)}
    rows, obs = {}, []
    for name, values in raw.items():
        owners, top, row = {c: c for c in labels}, H, []
        for t, card in enumerate(values):
            assert card != top
            b = owners.pop(card)
            owners[top], top = b, card
            row.append(b)
            obs.append([t, index[b]])
        rows[name] = row
    return {'status': 'TOKENS', 'top': H, 'labels': labels, 'rows': rows, 'observations': obs,
            'T': max(map(len, raw.values())) - 1}


def powers(F, T):
    rows = [list(range(len(F)))]
    for _ in range(T):
        rows.append([F[b] for b in rows[-1]])
    return rows


def required(info, F):
    table = powers(F, info['T'])
    return sorted({table[t][b] for t, b in info['observations']})


def conjugate(initial, R, selectors):
    H = initial[0]
    labels = sorted(initial[1:])
    index = {b: i for i, b in enumerate(labels)}
    F = [index[initial[R[initial.index(b)]]] for b in labels]
    A = sorted(index[initial[h]] for h in selectors)
    return {'top': H, 'labels': labels, 'F': F, 'A': A}


def canonical(key):
    return {'initial': [key['top']] + key['labels'], 'R': [0] + [1 + b for b in key['F']],
            'selectors': [1 + b for b in key['A']]}


def layout(m, T, cap):
    assert m > 0 and T >= 0 and 0 <= cap <= m
    start = m * m + (T + 1) * m
    variables = start + (m + 1) * (cap + 2)
    fixed_clauses = 2 * m * (1 + m * (m - 1) // 2) + 2 * T * m * m
    counter_clauses = m + 1 + cap + 1 + 4 * m * (cap + 1) + 1
    return {'m': m, 'T': T, 'cap': cap, 'counter_start': start, 'variables': variables,
            'fixed_clauses': fixed_clauses, 'counter_clauses': counter_clauses}


def P(s, b, j):
    return 1 + b * s['m'] + j


def C(s, t, b):
    return 1 + s['m'] ** 2 + t * s['m'] + b


def D(s, i, k):
    return 1 + s['counter_start'] + i * (s['cap'] + 2) + k


def counter_clauses(s):
    m, cap = s['m'], s['cap']
    for i in range(m + 1):
        yield [D(s, i, 0)]
    for k in range(1, cap + 2):
        yield [-D(s, 0, k)]
    for i in range(1, m + 1):
        for k in range(1, cap + 2):
            y, a, x, b = D(s, i, k), D(s, i - 1, k), C(s, 0, i - 1), D(s, i - 1, k - 1)
            yield [-a, y]
            yield [-x, -b, y]
            yield [-y, a, x]
            yield [-y, a, b]
    yield [-D(s, m, cap + 1)]


def clauses(s, observations):
    m = s['m']
    for columns in (False, True):
        for b in range(m):
            row = [P(s, j, b) if columns else P(s, b, j) for j in range(m)]
            yield row
            for j in range(m):
                for k in range(j + 1, m):
                    yield [-row[j], -row[k]]
    for t in range(s['T']):
        for b in range(m):
            for j in range(m):
                p, y, x = P(s, b, j), C(s, t + 1, b), C(s, t, j)
                yield [-p, -y, x]
                yield [-p, y, -x]
    yield from counter_clauses(s)
    for t, b in observations:
        yield [C(s, t, b)]


def fill_aux(s, assignment):
    for i in range(s['m'] + 1):
        assignment[D(s, i, 0)] = True
    for k in range(1, s['cap'] + 2):
        assignment[D(s, 0, k)] = False
    for i in range(1, s['m'] + 1):
        for k in range(1, s['cap'] + 2):
            assignment[D(s, i, k)] = assignment[D(s, i - 1, k)] or (assignment[C(s, 0, i - 1)] and assignment[D(s, i - 1, k - 1)])
    return assignment


def assignment(s, F, A):
    assert sorted(F) == list(range(s['m'])) and all(0 <= b < s['m'] for b in A)
    value = [False] * (s['variables'] + 1)
    for b, j in enumerate(F):
        value[P(s, b, j)] = True
    table, active = powers(F, s['T']), set(A)
    for t, row in enumerate(table):
        for b, image in enumerate(row):
            value[C(s, t, b)] = image in active
    return fill_aux(s, value)


def stream_summary(s, observations, value=None):
    count = s['fixed_clauses'] + s['counter_clauses'] + len(observations)
    header = f'p cnf {s["variables"]} {count}\n'.encode()
    h, bytes_count, literals, actual, violated = hashlib.sha256(header), len(header), 0, 0, 0
    for clause in clauses(s, observations):
        line = ((' '.join(map(str, clause)) + ' 0\n') if clause else '0\n').encode()
        h.update(line)
        bytes_count += len(line)
        literals += len(clause)
        actual += 1
        if value is not None:
            violated += not any(value[abs(lit)] == (lit > 0) for lit in clause)
    assert actual == count
    return {'variables': s['variables'], 'clauses': actual, 'literals': literals, 'bytes': bytes_count,
            'sha256': h.hexdigest(), 'violated_clauses': violated if value is not None else None}


def sample(role, i, n=83, cap=26, sizes=None, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    initial = rng.sample(range(n), n)
    R = [0] + rng.sample(range(1, n), n - 1)
    selectors = rng.sample(range(1, n), cap)
    sizes = sizes if sizes is not None else dict(zip(NAMES, LENGTHS))
    codes = {name: [rng.choice(selectors) for _ in range(length)] for name, length in sizes.items()}
    raw = {name: encode(row, initial, R) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'R': R, 'selectors': selectors, 'codes': codes, 'raw': raw}


def tiny_inputs():
    rng, values = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            raw = sample('tiny', i, 5, 2, {str(j): 12 for j in range(3)}, rng)['raw']
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        values.append(raw)
    return values
