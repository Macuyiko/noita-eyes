"""Independent N33 column-count/DP/physical-wheel audit; no runner imports."""
import hashlib
import itertools
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict, deque
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 2026102833
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
MODES = ('clock_injective', 'clock_homophonic', 'feedback_homophonic')
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def count_by_columns(raw, mask=None, details=False):
    records = []
    for i in range(max(map(len, raw.values()))):
        names = [name for name in NAMES if i < len(raw[name])]
        counts = Counter(raw[name][i] for name in names)
        hits = sum(n * (n - 1) // 2 for n in counts.values())
        fixed_counts = Counter(raw[name][i] for name in names if mask and i in mask[name])
        fixed = sum(n * (n - 1) // 2 for n in fixed_counts.values())
        records.append([i, len(names) * (len(names) - 1) // 2, hits, fixed])
    result = {}
    for cut in (0, 25, 50):
        cols = records[cut:]
        tests, matches, fixed = [sum(row[j] for row in cols) for j in (1, 2, 3)]
        out = {'tests': tests, 'matches': matches, 'per_thousand': 1000 * matches / tests,
               'both_mask_fixed_matches': fixed, 'other_matches': matches - fixed}
        if details:
            out['column_counts'] = cols
            out['pair_counts'] = [[a, b, max(0, min(len(raw[a]), len(raw[b])) - cut),
                                   sum(raw[a][i] == raw[b][i] for i in range(cut, min(len(raw[a]), len(raw[b]))))]
                                  for a, b in itertools.combinations(NAMES, 2)]
        result[str(cut)] = out
    return result


def allocation_dp(probabilities, total):
    # Independent exact dynamic programming, not greedy marginal selection.
    table = {0: Fraction()}
    for a, p in enumerate(probabilities):
        next_table = {}
        reserve = len(probabilities) - a - 1
        for used, value in table.items():
            for k in range(1, total - reserve - used + 1):
                candidate = value + p * p / k
                if used + k not in next_table or candidate < next_table[used + k]:
                    next_table[used + k] = candidate
        table = next_table
    return table[total]


def compositions(n, count):
    if count == 1:
        yield [n]
    else:
        for k in range(1, n - count + 2):
            for rest in compositions(n - k, count - 1):
                yield [k] + rest


def allocation_cases():
    cases = []
    for i in range(64):
        rng = random.Random(SEED + 500000 + i)
        count = 2 + i % 3
        weights = [rng.randrange(1, 11) for _ in range(count)]
        p = [Fraction(w, sum(weights)) for w in weights]
        total = count + i % 5
        optimum = min(sum((x * x / k for x, k in zip(p, groups)), Fraction())
                      for groups in compositions(total, count))
        cases.append((p, total, optimum))
    return cases


def tiny_checks():
    cases = allocation_cases()
    for p, total, value in cases:
        assert allocation_dp(p, total) == value
    return {'tiny_allocation_oracles': 64,
            'allocation_oracle_sha256': digest([[list(map(str, p)), total, str(value)] for p, total, value in cases])}


def source():
    text = (ROOT / 'experiments/homophonic_language/resources/en.txt').read_bytes().decode('utf-8-sig')
    lines = text.splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.startswith('*** START OF ')) + 1
    end = next(i for i, line in enumerate(lines) if line.startswith('*** END OF '))
    body = unicodedata.normalize('NFC', ''.join(lines[start:end])).lower()
    body = ' '.join(''.join(c if c in ALPHABET[:-1] else ' ' for c in body).split())
    assert hashlib.sha256(body.encode()).hexdigest() == 'e32fd5fc3bcae562c61d25041b7c89e6e2e71aab7b9e349ce178393a027a4f23'
    values = [ALPHABET.index(c) for c in body]
    cut = len(values) * 7 // 10
    assert cut == 376126
    counts = Counter(values[:cut])
    p = [Fraction(counts[a], cut) for a in range(27)]
    return body, values, p


def audit_plant(entry, values, groups):
    mode, i = entry['mode'], entry['index']
    m = MODES.index(mode)
    seed = SEED + 1000 * m + i
    assert entry['seed'] == seed and 0 <= i < 8
    offset = 376126 + 5000 + 7000 * i
    assert entry['offset'] == offset
    passage = values[offset:offset + 1036]
    assert len(passage) == 1036
    plain, at = {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name], at = passage[at:at + n], at + n
    assert entry['plaintext_sha256'] == digest(plain)
    key = entry['key']
    assert entry['key_sha256'] == digest(key)
    q, clocks, mapping = key['q'], key['keystream'], key['code_to_character']
    assert sorted(q) == list(range(83)) and len(mapping) == 83
    assert key['feedback_reset_position'] == (0 if m == 2 else None)
    rng = random.Random(seed)
    assert q == rng.sample(range(83), 83)
    expected_map = ([None] if m == 2 else []) + [a for a, count in enumerate(groups) for _ in range(count)]
    expected_map += [None] * (83 - len(expected_map))
    assert mapping == expected_map
    codes = {name: [rng.choice([h for h, char in enumerate(mapping) if char == a]) for a in plain[name]] for name in NAMES}
    assert entry['expanded_codes'] == codes and entry['expanded_sha256'] == digest(codes)
    raw = entry['raw']
    assert entry['raw_sha256'] == digest(raw) and tuple(len(raw[name]) for name in NAMES) == LENGTHS
    assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
    assert entry['unobserved_raw_labels'] == sorted(set(range(83)) - set(sum(raw.values(), [])))
    order = sorted(range(83), key=q.__getitem__)
    decoded = {}
    if m == 2:
        assert clocks == []
        for name in NAMES:
            decoded[name] = []
            previous = 0
            for j, c in enumerate(raw[name]):
                wheel = deque(order)
                wheel.rotate(-previous)
                h = wheel.index(c)
                assert 1 <= h <= 82 and h == codes[name][j]
                decoded[name].append(mapping[h])
                previous = order.index(c)
        assert entry['independent_phase_diagnostic'] is None
    else:
        assert len(clocks) == max(LENGTHS)
        for j, k in enumerate(clocks):
            # Independent explicit forbidden-phase check, then reproduce the draw.
            allowed = []
            for candidate in range(83):
                if all(not j or j >= len(codes[name]) or order[(codes[name][j] - candidate) % 83] != raw[name][j - 1]
                       for name in NAMES):
                    allowed.append(candidate)
            assert len(allowed) >= 74 and k == rng.choice(allowed)
        wheels = []
        for k in clocks:
            wheel = deque(order)
            wheel.rotate(k)
            wheels.append(wheel)
        for name in NAMES:
            decoded[name] = []
            for j, c in enumerate(raw[name]):
                h = wheels[j].index(c)
                assert h == codes[name][j] and mapping[h] is not None
                decoded[name].append(mapping[h])
        assert count_by_columns(raw) == count_by_columns(codes)
        probe_rng = random.Random(SEED + 100000 + 1000 * m + i)
        probe_keys = [probe_rng.randrange(83) for _ in range(max(LENGTHS))]
        shifted = []
        for k in probe_keys:
            wheel = deque(order)
            wheel.rotate(k)
            shifted.append(wheel)
        probe = {name: [shifted[j][h] for j, h in enumerate(codes[name])] for name in NAMES}
        assert count_by_columns(probe) == count_by_columns(raw)
        assert entry['independent_phase_diagnostic'] == {
            'key_sha256': digest(probe_keys), 'raw_sha256': digest(probe), 'same_statistics': True,
            'adjacent_doubles': sum(a == b for row in probe.values() for a, b in zip(row, row[1:]))}
    assert decoded == plain
    stats = count_by_columns(raw)
    assert entry['statistics'] == stats
    assert entry['classified_positional'] == (stats['50']['matches'] * 1000 >= 39 * stats['50']['tests'])
    return {'mode': mode, 'index': i, 'exact_source_roundtrip': True,
            'late_matches': stats['50']['matches'], 'classified_positional': entry['classified_positional']}


def regenerate_control(corpus, mask, rng):
    raw, permutations = {}, {}
    for name in NAMES:
        row = corpus[name]
        fixed = {row[j] for j in mask[name]}
        buckets = defaultdict(list)
        for a in range(83):
            if a not in fixed:
                signature = (row[:25].count(a), row[25:50].count(a), row[50:].count(a))
                buckets[signature].append(a)
        perm = list(range(83))
        for signature in sorted(buckets):
            labels = buckets[signature]
            images = rng.sample(labels, len(labels))
            for a, b in zip(labels, images):
                perm[a] = b
        assert sorted(perm) == list(range(83))
        raw[name] = [perm[c] for c in row]
        permutations[name] = perm
    return raw, permutations


def audit_control(raw, corpus, mask):
    images = defaultdict(set)
    changed = 0
    for name in NAMES:
        before, after = corpus[name], raw[name]
        assert len(after) == len(before)
        for lo, hi in ((0, 25), (25, 50), (50, len(after))):
            assert Counter(before[lo:hi]) == Counter(after[lo:hi])
        assert all(before[i] == after[i] for i in mask[name])
        assert all(a != b for a, b in zip(after, after[1:]))
        local = defaultdict(set)
        for a, b in zip(before, after):
            local[a].add(b)
            images[a].add(b)
            changed += a != b
        assert all(len(group) == 1 for group in local.values())
        assert len({next(iter(group)) for group in local.values()}) == len(local)
    equivalent = all(len(v) == 1 for v in images.values()) and len({next(iter(v)) for v in images.values()}) == len(images)
    assert set(sum(raw.values(), [])) == set(sum(corpus.values(), []))
    return {'changed_cells': changed, 'global_renaming_equivalent': equivalent}


def main():
    path = ROOT / 'results/positional_kappa.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-positional-kappa-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open' and report['analysis_symbols_loaded'] == 1036
    assert report['cuts'] == [0, 25, 50] and report['threshold_per_thousand'] == 39
    assert report['target_key_fits'] == report['language_fits'] == 0
    assert report['run_status'] == 'finished;independent audit pending'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert report['hashes']['experiments/homophonic_language/resources/en.txt'] == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    assert report['hashes']['experiments/conditional_gap/resources/analytical_overview.txt'] == '8ba36129b1b17449c1c41c0ee3dc8ed06a1cca2c06793c4ade679b75fb7c1b36'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    overview = (ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt').read_text(encoding='utf-8-sig')
    section = overview.split('Kappa Test (Positional)', 1)[1].split('Aperiodic Polyalphabetic Ciphers', 1)[0]
    assert report['public_section_sha256'] == hashlib.sha256(section.encode()).hexdigest()
    counts = list(zip(map(int, re.findall(r'Tests:\s+(\d+)', section)), map(int, re.findall(r'Matches:\s+(\d+)', section))))
    assert counts == [(3887, 338), (2987, 76), (2087, 31)]
    mask_report = ROOT / 'results/conditional_gap.json'
    assert sha(mask_report) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    mask = {name: set(v) for name, v in json.loads(mask_report.read_text())['mask_fixed_indices'].items()}
    assert sum(map(len, mask.values())) == 534
    assert report['mask_sha256'] == digest({name: sorted(mask[name]) for name in NAMES})
    observed = count_by_columns(corpus, mask, details=True)
    assert report['observed'] == observed
    assert [(observed[str(c)]['tests'], observed[str(c)]['matches']) for c in (0, 25, 50)] == counts
    body, values, p = source()
    resource = report['resource']
    assert resource['normalized_sha256'] == hashlib.sha256(body.encode()).hexdigest()
    assert resource['train_characters'] == 376126 and resource['alphabet'] == ALPHABET
    assert resource['probabilities'] == list(map(str, p))
    assert resource['character_collision'] == str(sum(x * x for x in p))
    for n in (82, 83):
        groups = resource['allocations'][str(n)]
        assert len(groups) == 27 and min(groups) >= 1 and sum(groups) == n
        actual = sum(x * x / k for x, k in zip(p, groups))
        assert actual == allocation_dp(p, n)
        assert resource['code_collision'][str(n)] == str(actual) and actual >= Fraction(1, n)
    expected_gates = dict(tiny_checks(), count_and_clock_identity=64, real_allocation_dp=2)
    assert report['gates'] == expected_gates
    # Independently regenerate count/clock fixtures; inspect their exact preserved identity.
    for i in range(64):
        rng = random.Random(SEED + 400000 + i)
        n = 5 if i % 2 else 7
        codes = {name: [rng.randrange(n) for _ in range(LENGTHS[j])] for j, name in enumerate(NAMES)}
        keys, perm = [rng.randrange(n) for _ in range(max(LENGTHS))], rng.sample(range(n), n)
        cipher = {name: [perm[(h + keys[j]) % n] for j, h in enumerate(row)] for name, row in codes.items()}
        assert count_by_columns(cipher) == count_by_columns(codes)
    audit = {'schema': 'eyes-positional-kappa-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'gates': expected_gates, 'published_counts_reproduced': True, 'plants': [], 'controls_checked': 2048,
             'global_invariances_checked': 16, 'no_target_key_or_language_fits': True,
             'boundary': 'Inference audit only; no Noita key/plaintext/cipher/language exclusion or solution.'}
    assert len(report['plants']) == 24
    for index, entry in enumerate(report['plants']):
        m, i = divmod(index, 8)
        assert entry['mode'] == MODES[m] and entry['index'] == i
        groups = [1] * 27 if m == 0 else resource['allocations']['83' if m == 1 else '82']
        audit['plants'].append(audit_plant(entry, values, groups))
    assert len(report['controls']) == 2048
    rng = random.Random(SEED + 200000)
    late_values = []
    for i, entry in enumerate(report['controls']):
        raw, mappings = regenerate_control(corpus, mask, rng)
        expected = audit_control(raw, corpus, mask)
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw) and entry['mappings_sha256'] == digest(mappings)
        assert all(entry[k] == v for k, v in expected.items())
        stats = count_by_columns(raw, mask)
        assert entry['statistics'] == stats
        late_values.append(stats['50']['matches'])
    nondegenerate = all(e['changed_cells'] > 0 and not e['global_renaming_equivalent'] for e in report['controls']) and len(set(late_values)) > 1
    assert report['control_gate'] == ('PASSED' if nondegenerate else 'UNKNOWN_CONTROL_DEGENERACY')
    hits = observed['50']['matches']
    assert report['conditional_late_distribution'] == {'minimum': min(late_values), 'maximum': max(late_values),
                                                       'mean': sum(late_values) / 2048,
                                                       'less_than_observed': sum(x < hits for x in late_values),
                                                       'equal_to_observed': late_values.count(hits), 'draws': 2048}
    assert len(report['invariances']) == 16
    for i, entry in enumerate(report['invariances']):
        perm = random.Random(SEED + 300000 + i).sample(range(83), 83)
        raw = {name: [perm[c] for c in row] for name, row in corpus.items()}
        assert count_by_columns(raw, mask) == count_by_columns(corpus, mask)
        assert entry == {'index': i, 'permutation_sha256': digest(perm), 'raw_sha256': digest(raw), 'same_statistics': True}
    classes = {mode: sum(e['classified_positional'] for e in report['plants'] if e['mode'] == mode) for mode in MODES}
    assert report['classification_counts'] == classes
    assert report['injective_sensitivity_gate'] == (classes['clock_injective'] >= 7)
    audit['classification_counts'] = classes
    audit['control_gate'] = report['control_gate']
    output = ROOT / 'results/positional_kappa_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: all source/count/allocation/key/roundtrip/control/classification checks')
    print('Classification counts:', classes, '; control gate:', report['control_gate'])
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
