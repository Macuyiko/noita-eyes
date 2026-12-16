"""Exact short-return obstruction for an explicitly bounded Wadsworth family."""
import hashlib
import itertools
import json
import random
from collections import defaultdict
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


def reciprocal(edges):
    return any(a != b and (b, a) in edges for a, b in edges)


def tiny_oracle(edges, length):
    count = 0
    for wheel in itertools.permutations(range(5)):
        positions = {value: i for i, value in enumerate(wheel)}
        count += all(1 <= (positions[b] - positions[a]) % 5 <= length for a, b in edges)
    return count


def facts(corpus):
    returns, training, edges = [], [], defaultdict(list)
    for name in NAMES:
        row = corpus[name]
        for i in range(len(row) - 1):
            edges[(row[i], row[i + 1])].append([name, i, i + 1])
        for i in range(len(row) - 2):
            if row[i] == row[i + 2] and row[i] != row[i + 1]:
                record = {'panel': name, 'interval': [i, i + 3], 'values': row[i:i + 3]}
                returns.append(record)
                if i + 2 < len(row) * 2 // 3:
                    training.append(record)
    pairs = [{'labels': [a, b], 'forward': edges[(a, b)], 'reverse': edges[(b, a)]}
             for a, b in sorted(edges) if a < b and (b, a) in edges]
    return {'full_returns': returns, 'training_returns': training,
            'first_training_certificate': training[0] if training else None,
            'reciprocal_pairs': pairs,
            'status': 'EXCLUDED_ONLY_FOR_NAMED_L_LE_41_FAMILY' if training else 'UNKNOWN_TRAINING'}


def plant(length, seed, boundary=False):
    rng = random.Random(seed)
    wheel = rng.sample(range(83), 83)
    positions = {value: i for i, value in enumerate(wheel)}
    raw, plain, phases = {}, {}, {}
    for name, count in zip(NAMES, LENGTHS):
        initial_p, initial_c = rng.randrange(length), rng.randrange(83)
        targets = [rng.randrange(length) for _ in range(count)]
        if boundary and name == 'E1':
            initial_p = initial_c = 0
            targets[:3] = [1, 0, 0]
        p, c, row = initial_p, initial_c, []
        for target in targets:
            step = (target - p) % length or length
            c = (c + step) % 83
            row.append(wheel[c])
            p = target
        # Independent of any inferred plaintext: replay the supplied key by
        # cipher distances, including a full plaintext turn for repeated targets.
        p, c, recovered = initial_p, initial_c, []
        for value in row:
            next_c = positions[value]
            step = (next_c - c) % 83
            assert 1 <= step <= length
            p = (p + step) % length
            recovered.append(p)
            c = next_c
        assert recovered == targets
        raw[name], plain[name] = row, targets
        phases[name] = [initial_p, initial_c]
    observed = set(sum(raw.values(), []))
    assert observed <= set(range(83)) and sum(map(len, raw.values())) == 1036
    assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
    info = facts(raw)
    if boundary:
        assert length == 42 and info['full_returns'][0]['interval'] == [0, 3]
        assert raw['E1'][0] == raw['E1'][2] != raw['E1'][1]
    else:
        assert not info['full_returns'] and not info['reciprocal_pairs']
    return {'length': length, 'seed': seed, 'boundary_control': boundary, 'phases': phases,
            'cipher_wheel_sha256': digest(wheel), 'plaintext_sha256': digest(plain),
            'raw_sha256': digest(raw), 'full_return_count': len(info['full_returns']),
            'reciprocal_pair_count': len(info['reciprocal_pairs']),
            'observed_cipher_labels': len(observed), 'missing_cipher_labels': sorted(set(range(83)) - observed)}


def gates():
    tiny = []
    for length in range(1, 5):
        for a in range(5):
            for b in range(5):
                if a == b:
                    continue
                count = tiny_oracle([(a, b), (b, a)], length)
                assert bool(count) == (2 * length >= 5)
                tiny.append({'length': length, 'labels': [a, b], 'feasible_orders': count})
    rng = random.Random(SEED)
    options = list(itertools.permutations(range(5), 2))
    graphs = []
    for _ in range(64):
        length = rng.randint(1, 4)
        edges = rng.sample(options, rng.randrange(13))
        count = tiny_oracle(edges, length)
        excluded = 2 * length < 5 and reciprocal(edges)
        assert not excluded or count == 0
        graphs.append({'length': length, 'edges': edges, 'feasible_orders': count,
                       'bound_status': 'EXCLUDED' if excluded else 'UNKNOWN'})
    plants = [plant((26, 27, 29, 30)[i // 4], SEED + 100 + i) for i in range(16)]
    boundary = [plant(42, SEED + 200 + i, True) for i in range(16)]
    return {'all_tiny_returns': tiny, 'tiny_graphs': graphs, 'mechanical_plants': plants,
            'boundary_positive_controls': boundary, 'passed': True}


def signature(info):
    return digest({'returns': [[r['panel'], r['interval']] for r in info['full_returns']],
                   'training': [[r['panel'], r['interval']] for r in info['training_returns']],
                   'reciprocal_occurrences': sorted([sorted([r['forward'], r['reverse']]) for r in info['reciprocal_pairs']]),
                   'status': info['status']})


def main():
    capability = gates()
    path = ROOT / 'data/corpus.json'
    assert file_hash(path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads(path.read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    real = facts(corpus)
    controls = []
    for i in range(16):
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        changed = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        result = facts(changed)
        assert signature(result) == signature(real)
        controls.append({'seed': SEED + 400 + i, 'permutation_sha256': digest(permutation),
                         'raw_sha256': digest(changed), 'invariant_signature_sha256': signature(result)})
    pinned = (path, Path(__file__), HERE / 'PROTOCOL.md',
              ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt')
    report = {'schema': 'eyes-wadsworth-short-return-v1', 'seed': SEED, 'key': None,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'model': {'cipher_wheel_positions': 83, 'plaintext_wheel_max_positions': 41,
                        'cipher_order': 'any permutation', 'initial_phases': 'arbitrary',
                        'advance': 'forward,no more than one plaintext revolution per output'},
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in pinned},
              'capability_checks': capability, 'real': real, 'invariance_controls': controls,
              'limitations': ['Exact bounded-family exclusion only; not a historical mechanism or language identification.',
                              'L>=42,extra turns,variable/rewired output alphabets and other cipher families not excluded.',
                              'Training certificate is retrospective; no frozen key or suffix plaintext forecast.',
                              'Mechanical calibration/invariance are not key recovery,independent replications or pvalues.']}
    output = ROOT / 'results/wadsworth_bound.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(real['status'])
    print('First training certificate:', real['first_training_certificate'])
    print('Training/full returns:', len(real['training_returns']), len(real['full_returns']))
    print('Reciprocal directed-bigram pairs:', len(real['reciprocal_pairs']))
    print('Report SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
