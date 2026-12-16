"""N33 parameter-free positional-statistic audit; no key/language optimization."""
import hashlib
import itertools
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED, CUTS, DRAWS = 2026102833, (0, 25, 50), 2048
MODES = ('clock_injective', 'clock_homophonic', 'feedback_homophonic')
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '
SOURCE = ROOT / 'experiments/homophonic_language/resources/en.txt'
OVERVIEW = ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt'
MASK_SOURCE = ROOT / 'results/conditional_gap.json'
EXPECTED = {0: (3887, 338), 25: (2987, 76), 50: (2087, 31)}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resource():
    assert sha(SOURCE) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text = SOURCE.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.MULTILINE)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.MULTILINE)
    body = unicodedata.normalize('NFC', text[start.end():end.start()]).lower()
    body = re.sub(' +', ' ', ''.join(c if c in ALPHABET[:-1] else ' ' for c in body)).strip()
    assert hashlib.sha256(body.encode()).hexdigest() == 'e32fd5fc3bcae562c61d25041b7c89e6e2e71aab7b9e349ce178393a027a4f23'
    values = [ALPHABET.index(c) for c in body]
    cut = len(values) * 7 // 10
    assert cut == 376126
    counts = Counter(values[:cut])
    probabilities = [Fraction(counts[i], cut) for i in range(27)]
    passages = []
    for i in range(8):
        offset = cut + 5000 + 7000 * i
        values_i = values[offset:offset + 1036]
        assert len(values_i) == 1036, 'UNEVALUATED_FIXED_RESOURCE_LENGTH'
        panel, at = {}, 0
        for name, n in zip(NAMES, LENGTHS):
            panel[name] = values_i[at:at + n]
            at += n
        passages.append((offset, panel))
    return body, probabilities, passages


def allocate(probabilities, total):
    groups = [1] * len(probabilities)
    while sum(groups) < total:
        a = max(range(len(groups)), key=lambda a: (probabilities[a] ** 2 / (groups[a] * (groups[a] + 1)), -a))
        groups[a] += 1
    return groups


def collision(p, groups):
    return sum((x * x / m for x, m in zip(p, groups)), Fraction())


def summary(raw, mask=None, details=False):
    output = {}
    for cut in CUTS:
        tests = matches = fixed = 0
        pairs = []
        for a, b in itertools.combinations(NAMES, 2):
            end = min(len(raw[a]), len(raw[b]))
            hits = [i for i in range(cut, end) if raw[a][i] == raw[b][i]]
            tests += max(0, end - cut)
            matches += len(hits)
            fixed += sum(i in mask[a] and i in mask[b] for i in hits) if mask else 0
            pairs.append([a, b, max(0, end - cut), len(hits)])
        record = {'tests': tests, 'matches': matches, 'per_thousand': 1000 * matches / tests,
                  'both_mask_fixed_matches': fixed, 'other_matches': matches - fixed}
        if details:
            cols = []
            for i in range(cut, max(map(len, raw.values()))):
                names = [name for name in NAMES if i < len(raw[name])]
                hits = [(a, b) for a, b in itertools.combinations(names, 2) if raw[a][i] == raw[b][i]]
                cols.append([i, len(names) * (len(names) - 1) // 2, len(hits),
                             sum(i in mask[a] and i in mask[b] for a, b in hits) if mask else 0])
            record.update(pair_counts=pairs, column_counts=cols)
        output[str(cut)] = record
    return output


def positional(stat):
    return stat['50']['matches'] * 1000 >= 39 * stat['50']['tests']


def encode(plain, groups, mode, seed):
    rng = random.Random(seed)
    q = rng.sample(range(83), 83)
    inverse = [q.index(p) for p in range(83)]
    mapping = [None] * 83
    pools, at = [], int(mode == 'feedback_homophonic')
    for letter, count in enumerate(groups):
        pool = list(range(at, at + count))
        for h in pool:
            mapping[h] = letter
        pools.append(pool)
        at += count
    codes = {name: [rng.choice(pools[a]) for a in plain[name]] for name in NAMES}
    keys = []
    raw = {name: [] for name in NAMES}
    if mode == 'feedback_homophonic':
        for name in NAMES:
            position = 0
            for h in codes[name]:
                position = (position + h) % 83
                raw[name].append(inverse[position])
    else:
        for i in range(max(LENGTHS)):
            forbidden = {(codes[name][i] - q[raw[name][-1]]) % 83 for name in NAMES
                         if i and i < len(codes[name])}
            allowed = [k for k in range(83) if k not in forbidden]
            assert len(allowed) >= 74
            k = rng.choice(allowed)
            keys.append(k)
            for name in NAMES:
                if i < len(codes[name]):
                    raw[name].append(inverse[(codes[name][i] - k) % 83])
    return raw, codes, {'q': q, 'code_to_character': mapping, 'keystream': keys,
                        'feedback_reset_position': 0 if mode == 'feedback_homophonic' else None}


def mask_for(corpus):
    assert sha(MASK_SOURCE) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    record = json.loads(MASK_SOURCE.read_text())
    assert record['hashes']['data/corpus.json'] == sha(ROOT / 'data/corpus.json')
    mask = {name: set(record['mask_fixed_indices'][name]) for name in NAMES}
    assert sum(map(len, mask.values())) == 534
    return mask


def control(raw, mask, rng):
    output, mappings = {}, {}
    for name in NAMES:
        row = raw[name]
        pinned = {row[i] for i in mask[name]}
        counts = [Counter(row[:25]), Counter(row[25:50]), Counter(row[50:])]
        buckets = defaultdict(list)
        for c in range(83):
            if c not in pinned:
                buckets[tuple(count[c] for count in counts)].append(c)
        mapping = list(range(83))
        for _, labels in sorted(buckets.items()):
            for a, b in zip(labels, rng.sample(labels, len(labels))):
                mapping[a] = b
        output[name] = [mapping[c] for c in row]
        mappings[name] = mapping
    return output, mappings


def invariants(raw, original, mask):
    changed = 0
    images = defaultdict(set)
    for name in NAMES:
        row, before = raw[name], original[name]
        assert len(row) == len(before)
        for lo, hi in ((0, 25), (25, 50), (50, len(row))):
            assert Counter(row[lo:hi]) == Counter(before[lo:hi])
        assert all(a != b for a, b in zip(row, row[1:]))
        assert all(row[i] == before[i] for i in mask[name])
        function = {}
        for a, b in zip(before, row):
            assert a not in function or function[a] == b
            function[a] = b
            images[a].add(b)
            changed += a != b
        assert len(set(function.values())) == len(function)
    assert set(sum(raw.values(), [])) == set(sum(original.values(), []))
    global_equivalent = all(len(v) == 1 for v in images.values()) and len({next(iter(v)) for v in images.values()}) == len(images)
    return {'changed_cells': changed, 'global_renaming_equivalent': global_equivalent}


def preflight():
    from check import allocation_cases, allocation_dp, count_by_columns, tiny_checks
    body, p, passages = resource()
    tests = tiny_checks()
    for probabilities, total, optimum in allocation_cases():
        assert collision(probabilities, allocate(probabilities, total)) == optimum
    for total in (82, 83):
        groups = allocate(p, total)
        assert collision(p, groups) == allocation_dp(p, total)
    for i in range(64):
        rng = random.Random(SEED + 400000 + i)
        n = 5 if i % 2 else 7
        codes = {name: [rng.randrange(n) for _ in range(LENGTHS[j])] for j, name in enumerate(NAMES)}
        keys = [rng.randrange(n) for _ in range(max(LENGTHS))]
        q = rng.sample(range(n), n)
        transformed = {name: [q[(h + keys[j]) % n] for j, h in enumerate(row)] for name, row in codes.items()}
        assert summary(codes) == count_by_columns(codes)
        assert summary(codes) == summary(transformed) == count_by_columns(transformed)
    return body, p, passages, dict(tests, count_and_clock_identity=64, real_allocation_dp=2)


def main():
    output = ROOT / 'results/positional_kappa.json'
    assert not output.exists(), 'Preserve original evaluated N33 result'
    body, p, passages, gates = preflight()
    print('Preflight passed:', gates, flush=True)
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    mask = mask_for(corpus)
    assert sha(OVERVIEW) == '8ba36129b1b17449c1c41c0ee3dc8ed06a1cca2c06793c4ade679b75fb7c1b36'
    source_text = OVERVIEW.read_text(encoding='utf-8-sig')
    section = source_text.split('Kappa Test (Positional)', 1)[1].split('Aperiodic Polyalphabetic Ciphers', 1)[0]
    source_pairs = list(zip(map(int, re.findall(r'Tests:\s+(\d+)', section)),
                            map(int, re.findall(r'Matches:\s+(\d+)', section))))
    assert source_pairs == list(EXPECTED.values())
    observed = summary(corpus, mask, details=True)
    assert [(observed[str(cut)]['tests'], observed[str(cut)]['matches']) for cut in CUTS] == source_pairs
    allocations = {'82': allocate(p, 82), '83': allocate(p, 83)}
    report = {'schema': 'eyes-positional-kappa-v1', 'seed': SEED, 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'cuts': list(CUTS), 'threshold_per_thousand': 39,
              'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): sha(path) for path in
                         (ROOT / 'data/corpus.json', SOURCE, OVERVIEW, MASK_SOURCE, Path(__file__),
                          HERE / 'check.py', HERE / 'test_engine.py', HERE / 'PROTOCOL.md')},
              'public_section_sha256': hashlib.sha256(section.encode()).hexdigest(),
              'resource': {'normalized_sha256': hashlib.sha256(body.encode()).hexdigest(), 'train_characters': 376126,
                           'alphabet': ALPHABET, 'probabilities': list(map(str, p)), 'allocations': allocations,
                           'character_collision': str(collision(p, [1] * 27)),
                           'code_collision': {n: str(collision(p, groups)) for n, groups in allocations.items()}},
              'gates': gates, 'observed': observed, 'plants': [], 'controls': [], 'invariances': [],
              'target_key_fits': 0, 'language_fits': 0, 'run_status': 'running', 'python': sys.version,
              'mask_sha256': digest({name: sorted(mask[name]) for name in NAMES}),
              'limitations': ['Retrospective; dependent panel pairs/tails,not independent replications.',
                              'Known keys test mechanisms/statistic,not unknown-key recovery.',
                              'Conditional percentiles are not p-values,cipher probabilities or exclusions.',
                              'Homophonic clock has83expanded positions,not N32cap30; no Noita refit.']}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    for m, mode in enumerate(MODES):
        groups = [1] * 27 if m == 0 else allocations['83' if m == 1 else '82']
        for i, (offset, plain) in enumerate(passages):
            seed = SEED + 1000 * m + i
            raw, codes, key = encode(plain, groups, mode, seed)
            assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
            stats = summary(raw)
            independent = None
            if m != 2:
                assert stats == summary(codes)
                rng = random.Random(SEED + 100000 + 1000 * m + i)
                phases = [rng.randrange(83) for _ in range(max(LENGTHS))]
                order = sorted(range(83), key=key['q'].__getitem__)
                probe = {name: [order[(h - phases[j]) % 83] for j, h in enumerate(row)] for name, row in codes.items()}
                assert summary(probe) == stats
                independent = {'key_sha256': digest(phases), 'raw_sha256': digest(probe),
                               'same_statistics': True, 'adjacent_doubles': sum(a == b for row in probe.values() for a, b in zip(row, row[1:]))}
            entry = {'mode': mode, 'index': i, 'seed': seed, 'offset': offset,
                     'plaintext_sha256': digest(plain), 'raw': raw, 'raw_sha256': digest(raw),
                     'expanded_codes': codes, 'expanded_sha256': digest(codes), 'key': key, 'key_sha256': digest(key),
                     'statistics': stats, 'classified_positional': positional(stats),
                     'unobserved_raw_labels': sorted(set(range(83)) - set(sum(raw.values(), []))),
                     'independent_phase_diagnostic': independent}
            report['plants'].append(entry)
            print(mode, i, 'late', stats['50']['matches'], '/', stats['50']['tests'],
                  'positional', entry['classified_positional'], flush=True)
        save()
    rng = random.Random(SEED + 200000)
    for i in range(DRAWS):
        raw, mappings = control(corpus, mask, rng)
        invariant = invariants(raw, corpus, mask)
        report['controls'].append(dict(invariant, index=i, raw_sha256=digest(raw), mappings_sha256=digest(mappings),
                                       statistics=summary(raw, mask)))
    for i in range(16):
        mapping = random.Random(SEED + 300000 + i).sample(range(83), 83)
        raw = {name: [mapping[c] for c in row] for name, row in corpus.items()}
        assert summary(raw, mask) == summary(corpus, mask)
        report['invariances'].append({'index': i, 'permutation_sha256': digest(mapping), 'raw_sha256': digest(raw),
                                      'same_statistics': True})
    values = [entry['statistics']['50']['matches'] for entry in report['controls']]
    nondegenerate = all(entry['changed_cells'] > 0 and not entry['global_renaming_equivalent'] for entry in report['controls']) and len(set(values)) > 1
    report['control_gate'] = 'PASSED' if nondegenerate else 'UNKNOWN_CONTROL_DEGENERACY'
    observed_late = observed['50']['matches']
    report['conditional_late_distribution'] = {'minimum': min(values), 'maximum': max(values),
                                              'mean': sum(values) / DRAWS,
                                              'less_than_observed': sum(v < observed_late for v in values),
                                              'equal_to_observed': values.count(observed_late), 'draws': DRAWS}
    classes = {mode: sum(entry['classified_positional'] for entry in report['plants'] if entry['mode'] == mode) for mode in MODES}
    report['classification_counts'] = classes
    report['injective_sensitivity_gate'] = classes['clock_injective'] >= 7
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Positional classifications /8:', classes, flush=True)
    print('Control gate:', report['control_gate'], report['conditional_late_distribution'], flush=True)
    print('Report SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
