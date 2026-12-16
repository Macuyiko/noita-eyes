"""Independent two-physical-wheel replay, tiny oracle and source certificates."""
import hashlib
import itertools
import json
import random
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102721


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def oracle(edges, length):
    feasible = 0
    for order in itertools.permutations(range(5)):
        allowed = {}
        for label in order:
            wheel = deque(order)
            while wheel[0] != label:
                wheel.rotate(-1)
            following = set()
            for _ in range(length):
                wheel.rotate(-1)
                following.add(wheel[0])
            allowed[label] = following
        feasible += all(b in allowed[a] for a, b in edges)
    return feasible


def observations(corpus):
    full, training = [], []
    for name in NAMES:
        row = corpus[name]
        for end in range(3, len(row) + 1):
            left, middle, right = row[end - 3:end]
            if left == right and left != middle:
                record = {'panel': name, 'interval': [end - 3, end], 'values': [left, middle, right]}
                full.append(record)
                if end <= len(row) * 2 // 3:
                    training.append(record)
    ordered = defaultdict(list)
    for name in NAMES:
        for end in range(1, len(corpus[name])):
            pair = (corpus[name][end - 1], corpus[name][end])
            ordered[pair].append([name, end - 1, end])
    pairs = []
    labels = sorted(set(sum((corpus[name] for name in NAMES), [])))
    for a, b in itertools.combinations(labels, 2):
        if (a, b) in ordered and (b, a) in ordered:
            pairs.append({'labels': [a, b], 'forward': ordered[(a, b)], 'reverse': ordered[(b, a)]})
    return {'full_returns': full, 'training_returns': training,
            'first_training_certificate': training[0] if training else None,
            'reciprocal_pairs': pairs,
            'status': 'EXCLUDED_ONLY_FOR_NAMED_L_LE_41_FAMILY' if training else 'UNKNOWN_TRAINING'}


def regenerate(length, seed, boundary):
    rng = random.Random(seed)
    order = rng.sample(range(83), 83)
    plain, raw, phases = {}, {}, {}
    for name, count in zip(NAMES, LENGTHS):
        initial_p, initial_c = rng.randrange(length), rng.randrange(83)
        targets = [rng.randrange(length) for _ in range(count)]
        if boundary and name == 'E1':
            initial_p = initial_c = 0
            targets[:3] = [1, 0, 0]
        p, c, emitted = deque(range(length)), deque(order), []
        p.rotate(-initial_p)
        c.rotate(-initial_c)
        for target in targets:
            # Strictly advance to the next occurrence, including a complete
            # plaintext revolution when the target already faces the pointer.
            steps = 0
            while True:
                p.rotate(-1)
                c.rotate(-1)
                steps += 1
                if p[0] == target:
                    break
            assert 1 <= steps <= length
            emitted.append(c[0])
        p, c, decoded = deque(range(length)), deque(order), []
        p.rotate(-initial_p)
        c.rotate(-initial_c)
        for target in emitted:
            steps = 0
            while True:
                p.rotate(-1)
                c.rotate(-1)
                steps += 1
                if c[0] == target:
                    break
                assert steps < 83
            assert steps <= length
            decoded.append(p[0])
        assert decoded == targets
        raw[name], plain[name], phases[name] = emitted, targets, [initial_p, initial_c]
    observed = set(sum(raw.values(), []))
    assert observed <= set(range(83)) and sum(map(len, raw.values())) == 1036
    assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
    info = observations(raw)
    if boundary:
        assert length == 42 and info['full_returns'][0]['interval'] == [0, 3]
    else:
        assert not info['full_returns'] and not info['reciprocal_pairs']
    return {'length': length, 'seed': seed, 'boundary_control': boundary, 'phases': phases,
            'cipher_wheel_sha256': digest(order), 'plaintext_sha256': digest(plain),
            'raw_sha256': digest(raw), 'full_return_count': len(info['full_returns']),
            'reciprocal_pair_count': len(info['reciprocal_pairs']),
            'observed_cipher_labels': len(observed), 'missing_cipher_labels': sorted(set(range(83)) - observed)}


def check_gates(stored):
    actual = []
    for length in range(1, 5):
        for a in range(5):
            for b in range(5):
                if a != b:
                    count = oracle([(a, b), (b, a)], length)
                    assert bool(count) == (2 * length >= 5)
                    actual.append({'length': length, 'labels': [a, b], 'feasible_orders': count})
    assert actual == stored['all_tiny_returns'] and len(actual) == 80
    rng = random.Random(SEED)
    options = list(itertools.permutations(range(5), 2))
    assert len(stored['tiny_graphs']) == 64
    for record in stored['tiny_graphs']:
        length = rng.randint(1, 4)
        edges = rng.sample(options, rng.randrange(13))
        count = oracle(edges, length)
        has_return = any((b, a) in edges for a, b in edges)
        excluded = 2 * length < 5 and has_return
        assert not excluded or count == 0
        assert record == {'length': length, 'edges': [list(e) for e in edges],
                          'feasible_orders': count, 'bound_status': 'EXCLUDED' if excluded else 'UNKNOWN'}
    assert len(stored['mechanical_plants']) == len(stored['boundary_positive_controls']) == 16
    for i in range(16):
        assert stored['mechanical_plants'][i] == regenerate((26, 27, 29, 30)[i // 4], SEED + 100 + i, False)
        assert stored['boundary_positive_controls'][i] == regenerate(42, SEED + 200 + i, True)
    assert stored['passed']


def invariant(info):
    # Sorting the two direction-occurrence lists removes the arbitrary choice
    # of smaller numeric label as "forward" after a global renaming.
    reciprocal = [sorted([record['forward'], record['reverse']]) for record in info['reciprocal_pairs']]
    return digest({'returns': [[r['panel'], r['interval']] for r in info['full_returns']],
                   'training': [[r['panel'], r['interval']] for r in info['training_returns']],
                   'reciprocal_occurrences': sorted(reciprocal), 'status': info['status']})


def main():
    path = ROOT / 'results/wadsworth_bound.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-wadsworth-short-return-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['key'] is None
    assert report['model'] == {'cipher_wheel_positions': 83, 'plaintext_wheel_max_positions': 41,
                               'cipher_order': 'any permutation', 'initial_phases': 'arbitrary',
                               'advance': 'forward,no more than one plaintext revolution per output'}
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert set(sum((corpus[name] for name in NAMES), [])) == set(range(83))
    check_gates(report['capability_checks'])
    actual = observations(corpus)
    assert actual == report['real']
    certificate = actual['first_training_certificate']
    if certificate:
        start, end = certificate['interval']
        row = corpus[certificate['panel']]
        a, b, c = row[start:end]
        assert [a, b, c] == certificate['values'] and a == c != b
        assert end <= len(row) * 2 // 3
        assert 0 < 2 <= 2 * report['model']['plaintext_wheel_max_positions'] < 83
        # Both advances positive (distinct labels), both <=41. Returning on a
        # fixed83wheel would require a positive83multiple, but sum<=82.
        assert not any(total % 83 == 0 for total in range(2, 83))
    assert len(report['invariance_controls']) == 16
    for i, stored in enumerate(report['invariance_controls']):
        seed = SEED + 400 + i
        permutation = random.Random(seed).sample(range(83), 83)
        changed = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        assert stored['seed'] == seed and stored['permutation_sha256'] == digest(permutation)
        assert stored['raw_sha256'] == digest(changed)
        assert stored['invariant_signature_sha256'] == invariant(observations(changed)) == invariant(actual)
    audit = {'schema': 'eyes-wadsworth-short-return-independent-audit-v1',
             'report_sha256': file_hash(path), 'checker_sha256': file_hash(Path(__file__)),
             'tiny_return_cases': 80, 'tiny_graph_cases': 64,
             'mechanical_full_corpus_plants': 16, 'L42_boundary_positive_controls': 16,
             'global_invariance_controls': 16, 'source_certificate': certificate,
             'all_full_returns_and_reciprocal_occurrences_verified': True,
             'key': None, 'scope': 'Bounded Wadsworth family only,no complete Noita solution.'}
    output = ROOT / 'results/wadsworth_bound_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS:independent physical-wheel replay/tiny exhaustive/source-certificate/control checks')
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
