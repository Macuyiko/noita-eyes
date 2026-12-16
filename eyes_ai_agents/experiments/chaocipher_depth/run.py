"""Exact short-depth key-ambiguity audit; no optimizer or language fitting."""
import hashlib
import itertools
import json
import math
import random
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus

SEED = 2026102728
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def codec(raw, key, encode=False, right_key=None):
    result = {}
    n = len(key)
    for name, row in raw.items():
        left, right = key.copy(), list(range(n)) if right_key is None else right_key.copy()
        decoded = []
        for value in row:
            r = (right if encode else left).index(value)
            decoded.append((left if encode else right)[r])
            left = left[r:] + left[:r]
            left.insert(n // 2, left.pop(1))
            r = (r + 1) % n
            right = right[r:] + right[:r]
            right.insert(n // 2, right.pop(2))
        result[name] = decoded
    return result


def prefixes(raw, depth):
    return {name: row[:depth] for name, row in raw.items()}


def score(codes):
    counts = Counter(x for row in codes.values() for x in row)
    total = sum(counts.values())
    numerator, denominator = sum(v * (v - 1) for v in counts.values()), total * (total - 1)
    return {'ordered_coincidences': numerator, 'ordered_pairs': denominator,
            'empirical_ic': str(Fraction(numerator, denominator))}


def bound(n, seen):
    k = n - len(seen)
    return {'unseen_count': k, 'distinct_key_lower_bound': str(math.factorial(k)),
            'log2_lower_bound': sum(math.log2(i) for i in range(1, k + 1))}


def canonical(key):
    first = key.index(0)
    return key[first:] + key[:first]


def analyse(raw, depth, key_a=None, key_b=None):
    n = 83
    observed = sorted(set(x for row in prefixes(raw, depth).values() for x in row))
    unseen = sorted(set(range(n)) - set(observed))
    assert len(unseen) >= 2
    if key_a is None:
        key_a = list(range(n))
        key_b = key_a.copy()
        a, b = unseen[:2]
        key_b[a], key_b[b] = key_b[b], key_b[a]
    assert canonical(key_a) != canonical(key_b)
    a_prefix, b_prefix = codec(prefixes(raw, depth), key_a), codec(prefixes(raw, depth), key_b)
    assert a_prefix == b_prefix
    decoded_a, decoded_b = codec(raw, key_a), codec(raw, key_b)
    differences = [(name, i) for name in raw for i, (a, b) in enumerate(zip(decoded_a[name], decoded_b[name])) if a != b]
    assert all(i >= depth for name, i in differences)
    return {'depth': depth, 'scored_cells': sum(map(len, a_prefix.values())),
            'observed_labels': observed, 'unseen_labels': unseen, 'bound': bound(n, observed),
            'key_a': key_a, 'key_b': key_b, 'key_a_sha256': digest(key_a), 'key_b_sha256': digest(key_b),
            'oracle_prefix_codes': a_prefix, 'prefix_score': score(a_prefix),
            'full_codes_a_sha256': digest(decoded_a), 'full_codes_b_sha256': digest(decoded_b),
            'outside_prefix_differing_cells': len(differences),
            'first_divergence': list(differences[0]) if differences else None}


def tiny_case(index):
    rng = random.Random(SEED + index)
    key = rng.sample(range(5), 5)
    if index < 48:
        depth = index % 2 + 1
        raw = {name: [rng.randrange(5) for _ in range(8)] for name in ('A', 'B')}
    else:
        depth = 5
        raw = {name: rng.sample(range(5), 5) + [rng.randrange(5) for _ in range(3)] for name in ('A', 'B')}
    return key, depth, raw


def full_case(index):
    rng = random.Random(SEED + 100 + index)
    key = rng.sample(range(83), 83)
    plain_codes = {name: [rng.randrange(83) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
    raw = codec(plain_codes, key, encode=True)
    observed = set(x for row in prefixes(raw, 8).values() for x in row)
    unseen = sorted(set(range(83)) - observed)
    permutation = list(range(83))
    for a, b in zip(unseen, unseen[1:] + unseen[:1]):
        permutation[a] = b
    alternate = [permutation[x] for x in key]
    return key, alternate, plain_codes, raw


def gates():
    tiny, full = [], []
    for index in range(64):
        key, depth, raw = tiny_case(index)
        data = prefixes(raw, depth)
        oracle = codec(data, key)
        seen = set(x for row in data.values() for x in row)
        unseen = sorted(set(range(5)) - seen)
        count = sum(codec(data, list(q)) == oracle for q in itertools.permutations(range(5)))
        assert count >= math.factorial(len(unseen))
        for images in itertools.permutations(unseen):
            permutation = dict(zip(unseen, images))
            assert codec(data, [permutation.get(c, c) for c in key]) == oracle
        if index >= 48:
            assert count == 1 and len(seen) == 5
        tiny.append({'key': key, 'depth': depth, 'raw': raw, 'oracle_prefix_codes': oracle,
                     'oracle_equivalent_keys': count, 'bound': bound(5, seen)})
    for index in range(32):
        key, alternate, plain, raw = full_case(index)
        assert codec(raw, key) == plain
        info = analyse(raw, 8, key, alternate)
        assert info['outside_prefix_differing_cells'] > 0
        first = raw[NAMES[0]][0]
        negative_tau = list(range(83))
        second = (first + 1) % 83
        negative_tau[first], negative_tau[second] = second, first
        negative_key = [negative_tau[x] for x in key]
        assert codec(prefixes(raw, 8), negative_key)[NAMES[0]][0] != plain[NAMES[0]][0]
        tau = random.Random(SEED + 10000 + index).sample(range(83), 83)
        relabeled = codec(raw, key, right_key=tau)
        assert relabeled == {n: [tau[x] for x in row] for n, row in plain.items()}
        assert score(relabeled) == score(plain)
        full.append({'raw_sha256': digest(raw), 'plain_codes_sha256': digest(plain),
                     'raw_label_coverage': len(set(sum(raw.values(), []))), 'analysis': info,
                     'negative_key_sha256': digest(negative_key), 'right_label_gauge_verified': True})
    p = [Fraction(82, 83), Fraction(1, 83)]
    char_collision = sum(x * x for x in p)
    code_collision = p[0] ** 2 / 82 + p[1] ** 2
    assert code_collision == Fraction(1, 83) and char_collision == Fraction(6725, 6889)
    return {'tiny': tiny, 'full': full, 'homophonic_population_example':
            {'character_probabilities': list(map(str, p)), 'carrier_counts': [82, 1],
             'character_collision': str(char_collision), 'expanded_code_collision': str(code_collision)}}


def main():
    path = ROOT / 'results/chaocipher_depth.json'
    assert not path.exists(), 'Preserve original report'
    corpus = load_corpus()
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    report = {'schema': 'eyes-chaocipher-short-depth-audit-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'depths': [8, 12], 'optimizer_fits': 0, 'plaintext_fits': 0, 'gates': gates(),
              'target': [analyse(corpus, depth) for depth in (8, 12)], 'controls': [],
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in
                         (ROOT / 'data/corpus.json', Path(__file__), HERE / 'check.py', HERE / 'test_engine.py',
                          HERE / 'PROTOCOL.md', HERE / 'prepare.py', HERE / 'resources/receipt.json',
                          HERE / 'resources/lasry.pdf', HERE / 'resources/chapter8.txt')},
              'scope': 'Unmodified short-depth objective cannot uniquely identify arbitrary completeLEFTkey;not cipher exclusion.'}
    for index in range(16):
        permutation = random.Random(SEED + 400 + index).sample(range(83), 83)
        raw = {name: [permutation[x] for x in row] for name, row in corpus.items()}
        results = []
        for target in report['target']:
            info = analyse(raw, target['depth'], [permutation[x] for x in target['key_a']],
                           [permutation[x] for x in target['key_b']])
            assert info['oracle_prefix_codes'] == target['oracle_prefix_codes']
            assert info['bound'] == target['bound']
            assert info['first_divergence'] == target['first_divergence']
            assert info['outside_prefix_differing_cells'] == target['outside_prefix_differing_cells']
            results.append(info)
        report['controls'].append({'index': index, 'raw_sha256': digest(raw),
                                   'permutation_sha256': digest(permutation), 'analyses': results})
    report['run_status'] = 'finished;independent audit pending'
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    for target in report['target']:
        print('depth', target['depth'], 'observed', len(target['observed_labels']),
              'unseen', target['bound']['unseen_count'], 'log2bound', target['bound']['log2_lower_bound'],
              'first divergence', target['first_divergence'])
    print('Report SHA256:', file_hash(path))


if __name__ == '__main__':
    main()
