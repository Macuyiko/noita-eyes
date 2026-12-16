"""N56 exact single-panel initial-order marginal; no key fitting."""
import hashlib
import itertools
import json
import math
import random
import re
import unicodedata
from fractions import Fraction as F
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N56|2026102956|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def causal(row):
    seen, last, result = set(), {}, []
    for t, c in enumerate(row):
        rank = len(set(row[last[c] + 1:t])) if c in last else None
        result.append({'seen_before': len(seen), 'repeat_rank': rank})
        seen.add(c)
        last[c] = t
    return result


def collapsed_fraction(row, pi, A, C):
    n, a = len(C), len(pi)
    alpha = None
    for item in causal(row):
        k, s = item['repeat_rank'], item['seen_before']
        emission = C[k] if k is not None else [sum((C[r][l] for r in range(s, n)), F(0)) / (n - s) for l in range(a)]
        if alpha is None:
            alpha = [pi[l] * emission[l] for l in range(a)]
        else:
            alpha = [sum((alpha[j] * A[j][l] for j in range(a)), F(0)) * emission[l] for l in range(a)]
    return sum(alpha, F(0)) if alpha is not None else F(1)


def deck_fraction(row, initial, pi, A, C):
    deck, alpha = list(initial), None
    for c in row:
        rank = deck.index(c)
        emission = C[rank]
        if alpha is None:
            alpha = [pi[l] * emission[l] for l in range(len(pi))]
        else:
            alpha = [sum((alpha[j] * A[j][l] for j in range(len(pi))), F(0)) * emission[l] for l in range(len(pi))]
        deck.pop(rank)
        deck.insert(0, c)
    return sum(alpha, F(0)) if alpha is not None else F(1)


def joint_fraction(rows, pi, A, C):
    n = len(C)
    totals, shared = [F(0) for _ in rows], F(0)
    for initial in itertools.permutations(range(n)):
        probabilities = [deck_fraction(row, initial, pi, A, C) for row in rows]
        for i, probability in enumerate(probabilities):
            totals[i] += probability
        shared += math.prod(probabilities)
    marginals = [v / math.factorial(n) for v in totals]
    return {'marginals': [str(v) for v in marginals], 'shared_joint': str(shared / math.factorial(n)),
            'independent_product': str(math.prod(marginals)), 'initial_decks': math.factorial(n)}


def distribution(rng, size):
    values = [rng.randint(1, 7) for _ in range(size)]
    return [F(v, sum(values)) for v in values]


def tiny(i):
    rng, n = random.Random(seed('tiny', i)), 3 + i % 3
    pi = distribution(rng, 2)
    A = [distribution(rng, 2) for _ in range(2)]
    C = [[F(0), F(0)] for _ in range(n)]
    if i < 32:
        for letter in range(2):
            column = distribution(rng, n - 1)
            for r, value in enumerate(column, 1):
                C[r][letter] = value
    else:
        mapping = [0, 1] + [rng.randrange(2) for _ in range(n - 3)]
        rng.shuffle(mapping)
        for r, letter in enumerate(mapping, 1):
            C[r][letter] = F(1, mapping.count(letter))
    rows = [[rng.randrange(n) for _ in range(3)] for _ in range(2)]
    return rows, pi, A, C


def serialize_tiny(rows, pi, A, C):
    return {'raw': rows, 'pi': list(map(str, pi)), 'A': [list(map(str, row)) for row in A],
            'C': [list(map(str, row)) for row in C]}


def normalize(path):
    text = Path(path).read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    assert start and end and start.end() < end.start()
    letters = ''.join(c for c in unicodedata.normalize('NFC', text[start.end():end.start()]).lower() if 'a' <= c <= 'z')
    return np.array([ord(c) - 97 for c in letters], dtype=np.int64), hashlib.sha256(letters.encode()).hexdigest()


def language():
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    values, text_hash = normalize(path)
    assert text_hash == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    train = values[:7 * len(values) // 10]
    counts = np.bincount(train, minlength=26).astype(np.float64)
    pi = (counts + 0.5) / (len(train) + 13)
    pairs = np.bincount(train[:-1] * 26 + train[1:], minlength=26 ** 2).reshape(26, 26)
    A = (pairs + 20 * pi[None, :]) / (pairs.sum(axis=1)[:, None] + 20)
    return pi, A


def channel(mapping, a=26):
    C = np.zeros((len(mapping), a), dtype=np.float64)
    for letter in range(a):
        ranks = [r for r in range(1, len(mapping)) if mapping[r] == letter]
        assert ranks
        for r in ranks:
            C[r, letter] = 1 / len(ranks)
    return C


def forward(row, pi, A, C):
    n = len(C)
    tail = np.cumsum(C[::-1], axis=0)[::-1]
    alpha, total, history = None, 0.0, []
    for item in causal(row):
        k, s = item['repeat_rank'], item['seen_before']
        emission = C[k] if k is not None else tail[s] / (n - s)
        weights = pi * emission if alpha is None else (alpha @ A) * emission
        scale = float(weights.sum())
        assert scale > 0
        alpha = weights / scale
        total += math.log(scale)
        history.append(total)
    return history


def physical_ranks(raw, initial):
    deck, ranks = list(initial), []
    for c in raw:
        r = deck.index(c)
        ranks.append(r)
        deck.pop(r)
        deck.insert(0, c)
    return ranks


def positive(i, values, pi):
    counts = [1] * 26
    for _ in range(56):
        letter = max(range(26), key=lambda l: pi[l] / (counts[l] + 1))
        counts[letter] += 1
    multiset = [l for l, count in enumerate(counts) for _ in range(count)]
    rng = random.Random(seed('positive', i))
    initial = rng.sample(range(83), 83)
    rng.shuffle(multiset)
    mapping = [-1] + multiset
    offset = rng.randrange(len(values) - 1036 + 1)
    text = values[offset:offset + 1036].tolist()
    carriers = {l: [r for r in range(1, 83) if mapping[r] == l] for l in range(26)}
    raw, plain, ranks, at = {}, {}, {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name] = text[at:at + n]
        deck, output, inputs = list(initial), [], []
        for l in plain[name]:
            r = rng.choice(carriers[l])
            c = deck.pop(r)
            deck.insert(0, c)
            output.append(c)
            inputs.append(r)
        raw[name], ranks[name] = output, inputs
        at += n
    return {'index': i, 'initial': initial, 'F': mapping, 'source_offset': offset,
            'raw': raw, 'plain': plain, 'ranks': ranks,
            'key_sha256': digest({'initial': initial, 'F': mapping}),
            'raw_sha256': digest(raw), 'plain_sha256': digest(plain), 'rank_sha256': digest(ranks)}


def summarize(raw):
    per_panel = {}
    for name, row in raw.items():
        cut = 2 * len(row) // 3
        facts = causal(row)
        per_panel[name] = {'cut': cut, 'distinct_training': len(set(row[:cut])),
                           'training_repeats': sum(v['repeat_rank'] is not None for v in facts[:cut]),
                           'suffix_repeats': sum(v['repeat_rank'] is not None for v in facts[cut:]),
                           'causal': facts}
    M = max(p['distinct_training'] for p in per_panel.values())
    return {'panels': per_panel, 'M': M, 'tail_interval': [M, 83], 'tail_size': 83 - M,
            'suffix_repeats_in_training_unresolved_tail': sum(v['repeat_rank'] is not None and v['repeat_rank'] >= M
                                                            for p in per_panel.values() for v in p['causal'][p['cut']:])}
