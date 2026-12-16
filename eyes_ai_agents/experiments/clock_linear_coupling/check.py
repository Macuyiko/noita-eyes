"""N69 independent full-cell equations, reverse elimination and source proofs."""
import gzip
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i):
    return int.from_bytes(hashlib.sha256(f'N69|2026102969|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def accumulate(row, c, value, p):
    new = (row.get(c, 0) + value) % p
    if new:
        row[c] = new
    elif c in row:
        del row[c]


def reverse_rank(rows, modulus):
    basis = {}
    for original in rows:
        row = {int(c): int(v) % modulus for c, v in original['coeff'].items() if int(v) % modulus}
        rhs = original['rhs'] % modulus
        while row:
            column = max(row)
            scale = row[column]
            if column not in basis:
                inverse = pow(scale, -1, modulus)
                basis[column] = ({c: value * inverse % modulus for c, value in row.items()}, rhs * inverse % modulus)
                break
            old, target = basis[column]
            for c, value in old.items():
                accumulate(row, c, -scale * value, modulus)
            rhs = (rhs - scale * target) % modulus
        else:
            if rhs:
                return False, None
    return True, len(basis)


def verify_certificate(rows, terms, modulus):
    assert terms and len({i for i, _ in terms}) == len(terms)
    left, right = {}, 0
    for i, coefficient in terms:
        assert 0 <= i < len(rows) and 0 < coefficient < modulus
        for c, value in rows[i]['coeff'].items():
            accumulate(left, int(c), coefficient * int(value), modulus)
        right = (right + coefficient * rows[i]['rhs']) % modulus
    assert not left and right == 1


def validate_linear(rows, result, variables, modulus):
    assert result['variables'] == variables and result['modulus'] == modulus and result['input_rows'] == len(rows)
    consistent, rank = reverse_rank(rows, modulus)
    if result['status'] == 'LINEAR_UNSAT':
        assert not consistent
        verify_certificate(rows, result['contradiction'], modulus)
        assert 1 <= result['processed_rows'] <= len(rows)
        return
    assert result['status'] == 'LINEAR_AFFINE_SPACE' and consistent and result['rank'] == rank
    x, vectors, free = result['particular'], result['nullspace'], result['free_variables']
    assert len(x) == variables and len(vectors) == len(free) == variables - rank
    assert sorted(result['pivots'] + free) == list(range(variables))
    assert all(len(v) == variables for v in vectors)
    assert all(0 <= value < modulus for v in [x] + vectors for value in v)
    assert [[v[c] for c in free] for v in vectors] == [[int(i == j) for j in range(len(free))] for i in range(len(free))]
    for row in rows:
        assert sum(int(value) * x[int(c)] for c, value in row['coeff'].items()) % modulus == row['rhs'] % modulus
        assert all(sum(int(value) * v[int(c)] for c, value in row['coeff'].items()) % modulus == 0 for v in vectors)
    assert result['forced'] == [all(v[c] == 0 for v in vectors) for c in range(variables)]


def systems(raw, plain, n, alphabet):
    assert list(raw) == list(plain)
    assert all(c in range(n) for row in raw.values() for c in row)
    assert all(p in range(alphabet) for row in plain.values() for p in row)
    anchor = min(p for row in plain.values() for p in row)
    T = max(map(len, raw.values()))
    gauges = [{'coeff': {0: 1}, 'rhs': 0, 'kind': 'q0'}, {'coeff': {1: 1}, 'rhs': 1, 'kind': 'q1'},
              {'coeff': {n + anchor: 1}, 'rhs': 0, 'kind': 's_anchor'}]
    full = [dict(row) for row in gauges]
    cell_ids = {}
    for name in raw:
        assert len(raw[name]) == len(plain[name])
        for t, c in enumerate(raw[name]):
            cell_ids[name, t] = len(full)
            full.append({'coeff': {c: 1, n + plain[name][t]: n - 1, n + alphabet + t: 1}, 'rhs': 0})
    projected, expansion, references = gauges[:], [[(i, 1)] for i in range(3)], []
    for t in range(T):
        available = [name for name in raw if t < len(raw[name])]
        reference = available[0]
        references.append([reference, t])
        for name in available[1:]:
            current_id, ref_id = cell_ids[name, t], cell_ids[reference, t]
            coefficients = {}
            for column, value in full[current_id]['coeff'].items():
                accumulate(coefficients, column, value, n)
            for column, value in full[ref_id]['coeff'].items():
                accumulate(coefficients, column, -value, n)
            assert all(column < n + alphabet for column in coefficients)
            projected.append({'coeff': coefficients, 'rhs': 0, 'kind': 'column_difference',
                              'cell': [name, t], 'reference': [reference, t]})
            expansion.append([(current_id, 1), (ref_id, n - 1)])
    return full, projected, expansion, anchor, references


def full_affine_check(raw, plain, n, alphabet, linear, full, expansion, refs):
    consistent, rank = reverse_rank(full, n)
    if linear['status'] == 'LINEAR_UNSAT':
        assert not consistent
        combo = {}
        for i, coefficient in linear['contradiction']:
            for j, factor in expansion[i]:
                accumulate(combo, j, coefficient * factor, n)
        verify_certificate(full, sorted(combo.items()), n)
        return
    assert consistent and rank - len(refs) == linear['rank']
    for index, vector in enumerate([linear['particular']] + linear['nullspace']):
        extension = vector + [(vector[n + plain[name][t]] - vector[raw[name][t]]) % n for name, t in refs]
        for row in full:
            expected = row['rhs'] if index == 0 else 0
            assert sum(value * extension[c] for c, value in row['coeff'].items()) % n == expected


def validate(raw, plain, payload, n, alphabet, cap):
    assert (payload['n'], payload['alphabet'], payload['cap']) == (n, alphabet, cap)
    assert payload['ciphertext_sha256'] == digest(raw) and payload['hypothesis_sha256'] == digest(plain)
    assert payload['cells'] == sum(map(len, raw.values()))
    full, rows, expansion, anchor, refs = systems(raw, plain, n, alphabet)
    assert payload['anchor_letter'] == anchor and payload['phase_references'] == refs and payload['equations'] == len(rows)
    observed_q = sorted({c for row in raw.values() for c in row})
    observed_s = sorted({p for row in plain.values() for p in row})
    assert payload['observed_raw'] == observed_q and payload['observed_letters'] == observed_s
    linear = payload['linear']
    validate_linear(rows, linear, n + alphabet, n)
    full_affine_check(raw, plain, n, alphabet, linear, full, expansion, refs)
    if linear['status'] == 'LINEAR_UNSAT':
        assert payload['status'] == 'EXCLUDED_FIXED_TEXT_LINEAR_CONTRADICTION' and payload['witness'] is None
        return
    x, fixed, null = linear['particular'], linear['forced'], linear['nullspace']
    phases = []
    for name, t in refs:
        a, b = raw[name][t], n + plain[name][t]
        phases.append((x[b] - x[a]) % n if all((v[b] - v[a]) % n == 0 for v in null) else None)
    assert phases == payload['phase_values']
    collision = None
    for start, length, tag in ((0, n, 'Q'), (n, alphabet, 'S')):
        seen = {}
        for c in range(start, start + length):
            if fixed[c]:
                if x[c] in seen:
                    collision = (tag, [seen[x[c]] - start, c - start])
                    break
                seen[x[c]] = c
        if collision:
            break
    if collision:
        assert payload['status'] == 'EXCLUDED_FIXED_TEXT_FORCED_' + collision[0] + '_COLLISION'
        assert payload['collision'] == collision[1] and payload['witness'] is None
        return
    observed = observed_q + [n + p for p in observed_s]
    if not all(fixed[c] for c in observed):
        assert payload['status'] == 'UNKNOWN_LINEAR_AMBIGUITY' and payload['witness'] is None
        return
    pure = all(v == [int(c == f) for c in range(n + alphabet)] for f, v in zip(linear['free_variables'], null))
    if not pure:
        assert payload['status'] == 'UNKNOWN_NONUNIT_UNOBSERVED_DIRECTIONS' and payload['witness'] is None
        return
    pairs = []
    for scale in range(1, n):
        shifts = set(range(n))
        for letter in range(alphabet):
            if fixed[n + letter]:
                shifts &= {(slot - scale * x[n + letter]) % n for slot in range(cap)}
        pairs.extend([[scale, b] for b in sorted(shifts)])
    assert pairs == payload['gauge_pairs']
    if not pairs:
        assert payload['status'] == 'EXCLUDED_FIXED_TEXT_NO_CAP_GAUGE' and payload['witness'] is None
        return
    assert payload['status'] == 'COMPATIBLE_FIXED_CORE_WITH_MARKED_FILLERS'
    witness = payload['witness']
    assert [witness['scale'], witness['offset']] == pairs[0]
    q, s, K = witness['q'], witness['s'], witness['K']
    assert sorted(q) == list(range(n)) and len(s) == alphabet and len(set(s)) == alphabet
    assert all(value in range(cap) for value in s) and len(K) == len(refs)
    assert q[0] == 0
    assert witness['unidentified_q_fillers'] == [c for c in range(n) if not fixed[c]]
    assert witness['unidentified_s_fillers'] == [p for p in range(alphabet) if not fixed[n + p]]
    for c in range(n):
        if fixed[c]:
            assert q[c] == witness['scale'] * x[c] % n
    for p in range(alphabet):
        if fixed[n + p]:
            assert s[p] == (witness['scale'] * x[n + p] + witness['offset']) % n
    assert all((q[c] + K[t]) % n == s[plain[name][t]] for name, row in raw.items() for t, c in enumerate(row))


def predictions(raw, payload):
    result = []
    reject = payload['status'].startswith('EXCLUDED_')
    n = payload['n']
    linear = payload['linear']
    lookup = {} if reject else {linear['particular'][n + p]: p for p in payload['observed_letters'] if linear['forced'][n + p]}
    for name, row in raw.items():
        for t in range(len(row) * 2 // 3, len(row)):
            letter = None
            if reject:
                reason = 'NO_PREFIX_MODEL'
            elif t >= len(payload['phase_values']):
                reason = 'UNKNOWN_UNTRAINED_PHASE'
            elif not linear['forced'][row[t]]:
                reason = 'UNKNOWN_UNIDENTIFIED_Q'
            elif payload['phase_values'][t] is None:
                reason = 'UNKNOWN_UNIDENTIFIED_PHASE'
            else:
                rank = (linear['particular'][row[t]] + payload['phase_values'][t]) % n
                letter = lookup.get(rank)
                reason = 'KNOWN_FORCED_LETTER' if letter is not None else 'UNKNOWN_UNTRAINED_SLOT'
            result.append({'panel': name, 'position': t, 'prediction': letter, 'reason': reason})
    return result


def normalized_truth(key, anchor, n):
    scale = pow((key['q'][1] - key['q'][0]) % n, -1, n)
    return [((value - key['q'][0]) * scale) % n for value in key['q']] + [((value - key['s'][anchor]) * scale) % n for value in key['s']]


def verify_true(payload, key, raw, plain):
    assert not payload['status'].startswith('EXCLUDED_')
    n, alphabet, anchor = payload['n'], payload['alphabet'], payload['anchor_letter']
    assert sorted(key['q']) == list(range(n))
    assert len(key['s']) == alphabet and len(set(key['s'])) == alphabet
    assert all(p in range(payload['cap']) for p in key['s'])
    assert len(key['K']) >= max(map(len, raw.values()))
    assert all((key['q'][cipher] + key['K'][t]) % n == key['s'][plain[name][t]]
               for name, row in raw.items() for t, cipher in enumerate(row))
    truth = normalized_truth(key, anchor, n)
    linear = payload['linear']
    assert linear['status'] == 'LINEAR_AFFINE_SPACE'
    for c, forced in enumerate(linear['forced']):
        if forced:
            assert linear['particular'][c] == truth[c]
    _, rows, _, _, _ = systems(raw, plain, n, alphabet)
    assert all(sum(value * truth[c] for c, value in row['coeff'].items()) % n == row['rhs'] for row in rows)
    if payload['gauge_pairs'] is not None:
        pair = [(key['q'][1] - key['q'][0]) % n, key['s'][anchor]]
        assert pair in payload['gauge_pairs']


def linear_fixture(i):
    variables, rng = 1 + i % 6, random.Random(number('linear', i))
    m = i % (variables + 4)
    truth = [rng.randrange(5) for _ in range(variables)] if i >= 64 else None
    rows = []
    for _ in range(m):
        vector = [rng.randrange(5) for _ in range(variables)]
        rhs = rng.randrange(5) if truth is None else sum(x * y for x, y in zip(vector, truth)) % 5
        rows.append({'coeff': {c: value for c, value in enumerate(vector) if value}, 'rhs': rhs})
    return variables, rows


def clock_fixture(i):
    rng, cap = random.Random(number('clock', i)), 2 + i % 2
    if i < 32:
        raw = {name: [rng.randrange(5) for _ in range(5)] for name in ('A', 'B')}
        plain = {name: [rng.randrange(2) for _ in range(5)] for name in ('A', 'B')}
    else:
        q, s = rng.sample(list(range(5)), 5), rng.sample(list(range(cap)), 2)
        keys = [rng.randrange(5) for _ in range(5)]
        plain = {name: [rng.randrange(2) for _ in range(5)] for name in ('A', 'B')}
        inverse = {p: c for c, p in enumerate(q)}
        raw = {name: [inverse[(s[letter] - keys[t]) % 5] for t, letter in enumerate(row)] for name, row in plain.items()}
    return raw, plain, cap


def clock_oracle(raw, plain, cap):
    keys = []
    for q in itertools.permutations(range(5)):
        for s in itertools.permutations(range(cap), 2):
            phases = [(s[plain['A'][t]] - q[raw['A'][t]]) % 5 for t in range(5)]
            if all((q[c] + phases[t]) % 5 == s[plain[name][t]] for name, row in raw.items() for t, c in enumerate(row)):
                keys.append({'q': list(q), 's': list(s), 'K': phases})
    return keys


def negatives():
    output = []
    def reject(name, run):
        try:
            run()
        except AssertionError:
            output.append(name)
            return
        raise AssertionError(name + ' accepted')
    rows = [{'coeff': {0: 1}, 'rhs': 0}, {'coeff': {0: 1}, 'rhs': 1}]
    verify_certificate(rows, [[0, 4], [1, 1]], 5)
    reject('bad_certificate_coefficient', lambda: verify_certificate(rows, [[0, 1], [1, 1]], 5))
    reject('bad_certificate_source', lambda: verify_certificate(rows, [[2, 1]], 5))
    # Literal hand-computed systems: do not call/import the producer to make
    # these fixtures. Each damaged artifact goes through the real auditor.
    def fixture(ambiguous=False):
        raw = {'A': [0, 0], 'B': [2, 2] if ambiguous else [1, 1]}
        plain = {'A': [0, 0], 'B': [1, 1]}
        free = [3, 4, 6] if ambiguous else [2, 3, 4]
        vectors = [[int(col == f or (ambiguous and f == 6 and col == 2)) for col in range(7)] for f in free]
        x = [0, 1, 0, 0, 0, 0, 0 if ambiguous else 1]
        forced = [all(v[col] == 0 for v in vectors) for col in range(7)]
        payload = {'n': 5, 'alphabet': 2, 'cap': 2, 'anchor_letter': 0,
                   'ciphertext_sha256': digest(raw), 'hypothesis_sha256': digest(plain), 'cells': 4, 'equations': 5,
                   'phase_references': [['A', 0], ['A', 1]], 'observed_raw': [0, 2] if ambiguous else [0, 1],
                   'observed_letters': [0, 1], 'phase_values': [0, 0],
                   'linear': {'status': 'LINEAR_AFFINE_SPACE', 'variables': 7, 'modulus': 5, 'input_rows': 5,
                              'processed_rows': 5, 'rank': 4, 'pivots': [0, 1, 2, 5] if ambiguous else [0, 1, 5, 6],
                              'free_variables': free, 'particular': x, 'nullspace': vectors, 'forced': forced},
                   'status': 'UNKNOWN_LINEAR_AMBIGUITY' if ambiguous else 'COMPATIBLE_FIXED_CORE_WITH_MARKED_FILLERS',
                   'gauge_pairs': None if ambiguous else [[1, 0], [4, 1]],
                   'witness': None if ambiguous else {'scale': 1, 'offset': 0, 'q': [0, 1, 2, 3, 4], 's': [0, 1],
                                                    'K': [0, 0], 'unidentified_q_fillers': [2, 3, 4], 'unidentified_s_fillers': []}}
        validate(raw, plain, payload, 5, 2, 2)
        return raw, plain, payload
    def damaged(field, value):
        raw, plain, payload = fixture()
        if field == 'particular':
            payload['linear'][field] = value
        else:
            payload['witness'][field] = value
        validate(raw, plain, payload, 5, 2, 2)
    reject('wrong_affine_gauge', lambda: damaged('particular', [0, 2, 0, 0, 0, 0, 1]))
    reject('Q_collision_as_key', lambda: damaged('q', [0, 1, 1, 3, 4]))
    reject('S_collision_as_key', lambda: damaged('s', [0, 0]))
    reject('bad_cap_witness', lambda: damaged('s', [0, 2]))
    reject('bad_phase_witness', lambda: damaged('K', [1, 0]))
    def filler_prediction():
        _, _, payload = fixture()
        raw = {'A': [0, 0, 2], 'B': [1, 1, 1]}
        reported = predictions(raw, payload)
        assert reported[0]['prediction'] is None
        reported[0]['prediction'] = 0
        reported[0]['reason'] = 'KNOWN_FORCED_LETTER'
        validate_predictions(raw, payload, reported)
    reject('ambiguous_fill_as_prediction', filler_prediction)
    def unknown_exclusion():
        raw, plain, payload = fixture(True)
        payload['status'] = 'EXCLUDED_FIXED_TEXT_LINEAR_CONTRADICTION'
        validate(raw, plain, payload, 5, 2, 2)
    reject('UNKNOWN_as_exclusion', unknown_exclusion)
    return output


def frozen_cases():
    path = ROOT / 'results/column_language.json'
    assert sha(path) == 'e2022b27a2643312c03e9784085cb5d480cca08583a80335bc94369e89f1671b'
    assert sha(ROOT / 'results/column_language_audit.json') == '2e7090d6d0ddac1b9f6ac59bd1bd3c13c4c7ae79ffa6ee0c62832f3befed7b4c'
    source = json.loads(path.read_text())
    fixtures, fits = [], []
    for entry in source['tests']:
        assert sha(ROOT / entry['fixture']) == entry['fixture_sha256']
        assert sha(ROOT / entry['fit']) == entry['fit_sha256']
        fixtures.append(json.loads(gzip.decompress((ROOT / entry['fixture']).read_bytes())))
        fits.append(json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes())))
    records = []
    for dataset in range(8):
        f = fixtures[dataset]
        records.append({'case': len(records), 'dataset': dataset, 'kind': 'given_true', 'restart': None,
                        'state': 'given_plaintext', 'raw': f['raw'], 'plain': f['plain'],
                        'given_key': {k: f[k] for k in ('q', 's', 'K')}})
    for dataset in range(8):
        for restart in fits[dataset]['restarts']:
            for state in ('initial', 'best', 'final'):
                grid = restart[state]
                assert len(grid) == 9 and all(len(row) == 137 for row in grid)
                assert all(x == -1 for row, length in zip(grid, LENGTHS) for x in row[length:])
                records.append({'case': len(records), 'dataset': dataset, 'kind': 'frozen_candidate', 'restart': restart['restart'],
                                'state': state, 'raw': fixtures[dataset]['raw'],
                                'plain': {name: grid[r][:length] for r, (name, length) in enumerate(zip(NAMES, LENGTHS))}, 'given_key': None})
    return records


def summary(predictions, plain):
    reasons = Counter(x['reason'] for x in predictions)
    known = [x for x in predictions if x['prediction'] is not None]
    correct = sum(x['prediction'] == plain[x['panel']][x['position']] for x in known)
    return {'reason_counts': dict(reasons), 'known_correct_against_hypothesis': correct,
            'known_incorrect_against_hypothesis': len(known) - correct}


def validate_predictions(raw, payload, reported):
    assert reported == predictions(raw, payload)


def main():
    path = ROOT / 'results/clock_linear_coupling.json'
    result = json.loads(path.read_text())
    for name, h in result['hashes'].items():
        assert sha(ROOT / name) == h
    assert result['status'] == 'FINISHED_FIXED_CANDIDATE_COUPLING_AUDIT_PENDING'
    pre = json.loads((ROOT / 'results/clock_linear_coupling_preflight.json').read_text())
    for name, h in pre['hashes'].items():
        assert sha(ROOT / name) == h
    assert pre['negative_fixtures'] == negatives()
    assert len(pre['linear_fixtures']) == 128 and len(pre['clock_fixtures']) == 64
    for i, case in enumerate(pre['linear_fixtures']):
        variables, rows = linear_fixture(i)
        assert case['index'] == i and case['variables'] == variables
        solutions = [list(x) for x in itertools.product(range(5), repeat=variables)
                     if all(sum(value * x[c] for c, value in row['coeff'].items()) % 5 == row['rhs'] for row in rows)]
        assert case['oracle_count'] == len(solutions) and case['oracle_sha256'] == digest(solutions)
        validate_linear(rows, case['result'], variables, 5)
        if solutions:
            affine = case['result']
            generated = sorted({tuple((affine['particular'][c] + sum(t * v[c] for t, v in zip(parameters, affine['nullspace']))) % 5
                                      for c in range(variables)) for parameters in itertools.product(range(5), repeat=len(affine['nullspace']))})
            assert generated == list(map(tuple, solutions))
    for i, case in enumerate(pre['clock_fixtures']):
        raw, plain, cap = clock_fixture(i)
        assert case['index'] == i and case['raw'] == raw and case['plain'] == plain and case['cap'] == cap
        keys = clock_oracle(raw, plain, cap)
        assert case['oracle_keys'] == len(keys) and case['oracle_sha256'] == digest(keys)
        validate(raw, plain, case['assessment'], 5, 2, cap)
        if keys:
            assert not case['assessment']['status'].startswith('EXCLUDED_')
            for key in keys:
                verify_true(case['assessment'], key, raw, plain)
        if case['assessment']['status'].startswith('COMPATIBLE_'):
            assert keys
    records = frozen_cases()
    assert len(records) == len(result['cases']) == 200 and [x['case'] for x in result['cases']] == list(range(200))
    prefix_statuses, extension_statuses, total_systems, known_true, unknown_true = Counter(), Counter(), 0, 0, 0
    for record, entry in zip(records, result['cases']):
        for field in ('case', 'dataset', 'kind', 'restart', 'state'):
            assert record[field] == entry[field]
        location = ROOT / entry['artifact']
        assert sha(location) == entry['sha256']
        payload = json.loads(gzip.decompress(location.read_bytes()))
        raw, plain = record['raw'], record['plain']
        assert payload['ciphertext_sha256'] == digest(raw) and payload['hypothesis_sha256'] == digest(plain)
        assert payload['supplied_key_sha256'] == (digest(record['given_key']) if record['given_key'] else None)
        pre_raw, pre_plain = prefix(raw), prefix(plain)
        validate(pre_raw, pre_plain, payload['prefix'], 83, 26, 30)
        assert payload['prefix']['cells'] == 688
        predicted = predictions(raw, payload['prefix'])
        validate_predictions(raw, payload['prefix'], payload['suffix_predictions'])
        assert len(predicted) == 348
        assert payload['prediction_summary'] == summary(predicted, plain)
        excluded = payload['prefix']['status'].startswith('EXCLUDED_')
        total_systems += 1
        if excluded:
            assert payload['extension'] is None
        else:
            assert payload['extension'] is not None
            validate(raw, plain, payload['extension'], 83, 26, 30)
            assert payload['extension']['cells'] == 1036
            total_systems += 1
            extension_statuses[payload['extension']['status']] += 1
        assert entry['prefix_status'] == payload['prefix']['status']
        assert entry['extension_status'] == (payload['extension']['status'] if payload['extension'] else None)
        prefix_statuses[payload['prefix']['status']] += 1
        if record['given_key']:
            verify_true(payload['prefix'], record['given_key'], pre_raw, pre_plain)
            verify_true(payload['extension'], record['given_key'], raw, plain)
            assert payload['prediction_summary']['known_incorrect_against_hypothesis'] == 0
            known_true += sum(x['prediction'] is not None for x in predicted)
            unknown_true += sum(x['prediction'] is None for x in predicted)
        print('Audited coupling', record['case'], record['kind'], payload['prefix']['status'], flush=True)
    assert total_systems == result['systems'] <= 400
    assert len(result['renamings']) == 16
    first = records[0]
    for i, case in enumerate(result['renamings']):
        permutation = random.Random(number('rename', i)).sample(range(83), 83)
        assert case['index'] == i and case['permutation'] == permutation
        raw = {name: [permutation[c] for c in row] for name, row in first['raw'].items()}
        q = [0] * 83
        for c in range(83):
            q[permutation[c]] = first['given_key']['q'][c]
        plain = first['plain']
        _, rows, _, anchor, _ = systems(prefix(raw), prefix(plain), 83, 26)
        key = first['given_key'] | {'q': q}
        vector = normalized_truth(key, anchor, 83)
        assert all(sum(value * vector[c] for c, value in row['coeff'].items()) % 83 == row['rhs'] for row in rows)
        assert case['raw_sha256'] == digest(raw) and case['normalized_key_sha256'] == digest(vector)
        assert case['prefix_equations_sha256'] == digest(rows)
    assert result['actual_target_systems'] == result['new_language_fits'] == 0 and result['analysis_cells_loaded'] == 1036
    output = ROOT / 'results/clock_linear_coupling_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_FULL_CELL_REVERSE_PIVOT_CERTIFICATE_AND_KEY_BOUNDARY_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'prefix_cases': 200, 'systems': total_systems,
             'prefix_status_counts': dict(prefix_statuses), 'extension_status_counts': dict(extension_statuses),
             'true_known_suffix_correct': known_true, 'true_unknown_suffix': unknown_true,
             'negative_fixtures': negatives(),
             'scope': 'Exact fixed supplied-plaintext coupling, complete affine projected/full rank, expanded source certificates, physical gauges/witnesses and retrospective forced predictions. No plaintext refit, Noita systems, homophonic/general cipher exclusion or historical meaning.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N69 independent coupling audit', sha(output))


if __name__ == '__main__':
    main()
