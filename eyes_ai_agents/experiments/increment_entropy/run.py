"""N36 synthetic-only capability test. Never fits canonical Noita data."""
import hashlib
import itertools
import json
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import numba

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.increment_entropy import model, check

SEED = 2026102836
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SOURCE = ROOT / 'experiments/homophonic_language/resources/en.txt'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resource():
    assert sha(SOURCE) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text = SOURCE.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    body = unicodedata.normalize('NFC', text[start.end():end.start()]).lower()
    body = ''.join(c for c in body if 'a' <= c <= 'z')
    assert hashlib.sha256(body.encode()).hexdigest() == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    values = [ord(c) - 97 for c in body]
    for i in range(8):
        offset = 302023 + 75000 + 5000 * i
        assert len(values[offset:offset + 1036]) == 1036, 'UNEVALUATED_FIXED_RESOURCE_LENGTH'
    return values


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def plant(i, values):
    offset = 302023 + 75000 + 5000 * i
    passage = values[offset:offset + 1036]
    plain, at = {}, 0
    for name, size in zip(NAMES, LENGTHS):
        plain[name], at = passage[at:at + size], at + size
    rng = random.Random(SEED + 100 + i)
    q = [0] + rng.sample(range(1, 83), 82)
    increments = rng.sample(range(1, 83), 26)
    inverse = [q.index(p) for p in range(83)]
    raw = {}
    for name in NAMES:
        position, row = 0, []
        for letter in plain[name]:
            position = (position + increments[letter]) % 83
            row.append(inverse[position])
        raw[name] = row
    return offset, plain, q, increments, raw


def tiny(i):
    rng = random.Random(SEED + 10000 + i)
    cap = i % 4 + 1
    if i == 0:
        return 2, {'A': [0]}
    if i == 1:
        return 2, {'A': [1, 2, 3, 4, 0, 2, 4, 1, 3, 0, 3, 1, 4, 2, 0, 4, 3, 2, 1, 0]}
    if i < 32:
        raw = {}
        for name in ('A', 'B'):
            previous, row = 0, []
            for _ in range(12):
                c = rng.choice([x for x in range(5) if x != previous])
                row.append(c)
                previous = c
            raw[name] = row
        return cap, raw
    q = [0] + rng.sample(range(1, 5), 4)
    increments = rng.sample(range(1, 5), cap)
    inverse = [q.index(p) for p in range(5)]
    raw = {}
    for name in ('A', 'B'):
        position, row = 0, []
        for _ in range(12):
            position = (position + rng.choice(increments)) % 5
            row.append(inverse[position])
        raw[name] = row
    return cap, raw


def fixture(seed, n=83):
    rng = random.Random(seed)
    raw = {}
    for j, name in enumerate(('A', 'B', 'C')):
        previous, row = 0, []
        for _ in range(18 + j):
            c = rng.choice([x for x in range(n) if x != previous])
            row.append(c)
            previous = c
        raw[name] = row
    return raw, model.starting(n, seed)


def as_list(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, tuple):
        return [as_list(x) for x in value]
    return value


def preflight():
    values = resource()
    gates = {'tiny': [], 'short_replays': []}
    for i in range(64):
        cap, raw = tiny(i)
        oracle = check.oracle(raw, 5, cap)
        for rest in itertools.permutations(range(2, 5)):
            q = [0, 1] + list(rest)
            got = model.histogram(raw, q).tolist()
            expected = check.histogram(raw, q)
            assert got == expected
        entry = {'index': i, 'cap': cap, 'raw': raw, 'oracle': oracle}
        if i == 0:
            try:
                model.fit(raw, 5, SEED + 10000 + i, restarts=3, proposals=1000)
            except AssertionError as error:
                assert str(error) == 'INFEASIBLE_NONZERO_INCREMENT_SELF_LOOP'
            else:
                raise AssertionError('Self-loop negative accepted')
            entry['fit_status'] = 'INFEASIBLE_NONZERO_INCREMENT_SELF_LOOP'
        else:
            fit = model.fit(raw, 5, SEED + 10000 + i, restarts=3, proposals=1000)
            assert fit['status'] == 'HEURISTIC_CANDIDATE'
            assert math.isclose(fit['score'], oracle['maximum_score'], abs_tol=1e-9), 'UNKNOWN_TINY_OPTIMIZER_MISS'
            check.audit_fit(fit, raw, 5, SEED + 10000 + i, restarts=3, proposals=1000)
            entry['fit'] = fit
        gates['tiny'].append(entry)
    raw, q = fixture(SEED + 20000)
    a, b, u = model.schedule(83, 1000, SEED + 20000)
    result = model.kernel(np.array(q), *model.layout(raw, 83), a, b, u, True)
    expected, trace = check.replay(raw, q, a, b, u, with_trace=True)
    assert result[0].tolist() == expected[0] and result[4].tolist() == expected[4]
    assert result[2:4] == tuple(expected[2:4])
    assert result[6].tolist() == trace['q'] and result[7].tolist() == trace['histograms']
    assert result[9].tolist() == trace['accepted']
    assert np.allclose(result[8], trace['scores'], atol=1e-8, rtol=0)
    gates['cache_trace'] = {'raw_sha256': digest(raw), 'start_q': q,
                            'trace_sha256': digest({k: trace[k] for k in ('q', 'histograms', 'accepted')}),
                            'proposals': 1000, 'accepted': expected[2], 'rejected': 1000 - expected[2]}
    assert 0 < expected[2] < 1000
    for i in range(32):
        n = (5, 7, 83)[i % 3]
        seed = SEED + 30000 + i
        raw, q = fixture(seed, n)
        a, b, u = model.schedule(n, 37, seed)
        result = model.kernel(np.array(q), *model.layout(raw, n), a, b, u)
        expected = check.replay(raw, q, a, b, u)
        assert result[0].tolist() == expected[0] and result[4].tolist() == expected[4]
        assert result[2:4] == tuple(expected[2:4])
        assert math.isclose(result[1], expected[1], abs_tol=1e-8) and math.isclose(result[5], expected[5], abs_tol=1e-8)
        gates['short_replays'].append({'index': i, 'n': n, 'raw_sha256': digest(raw), 'start_q': q,
                                      'result': [result[0].tolist(), result[1], result[2], result[3], result[4].tolist(), result[5]]})
    raw, _ = fixture(SEED + 20000)
    fitted = model.fit(raw, 83, SEED + 20000, restarts=3, proposals=37)
    assert fitted['status'] == 'HEURISTIC_CANDIDATE' and fitted['proposals'] == 111
    check.audit_fit(fitted, raw, 83, SEED + 20000, restarts=3, proposals=37)
    gates['budget_fixture'] = fitted
    gates['counts'] = {'tiny_graphs': 64, 'exhaustive_normalized_q': 64 * 6,
                       'swap_cache_states': 1000, 'short_independent_replays': 32, 'budget_fixtures': 1}
    check.audit_gates(json.loads(json.dumps(gates)))
    return values, gates


def split_stats(raw, q):
    codes = model.decode(raw, q)
    training = {name: row[:2 * len(row) // 3] for name, row in codes.items()}
    suffix = {name: row[2 * len(row) // 3:] for name, row in codes.items()}
    def stats(rows):
        counts = np.bincount(sum(rows.values(), []), minlength=len(q)).tolist()
        return {'histogram': counts, 'support': [d for d, count in enumerate(counts) if count],
                'score': check.score(counts), 'cells': sum(counts)}
    first, second = stats(training), stats(suffix)
    support = set(first['support'])
    supported = sum(d in support for row in suffix.values() for d in row)
    return {'training': first, 'suffix': second, 'suffix_supported': supported,
            'suffix_membership': supported / second['cells'], 'codes_sha256': digest(codes)}


def invariances(i, q, increments, raw, plain):
    records = []
    original_codes = model.decode(raw, q)
    for j in range(16):
        permutation = [0] + random.Random(SEED + 40000 + 100 * i + j).sample(range(1, 83), 82)
        changed = {name: [permutation[c] for c in row] for name, row in raw.items()}
        rq = [q[permutation.index(x)] for x in range(83)]
        scale = pow(rq[1], -1, 83)
        rq = [x * scale % 83 for x in rq]
        new_codes = model.decode(changed, rq)
        assert new_codes == {name: [d * scale % 83 for d in row] for name, row in original_codes.items()}
        ri = [d * scale % 83 for d in increments]
        check.mechanical(changed, rq, ri, plain)
        original_stats, new_stats = split_stats(raw, q), split_stats(changed, rq)
        for part in ('training', 'suffix'):
            assert math.isclose(original_stats[part]['score'], new_stats[part]['score'], abs_tol=1e-7)
        records.append({'index': j, 'permutation_sha256': digest(permutation), 'raw_sha256': digest(changed),
                        'q_sha256': digest(rq), 'increment_sha256': digest(ri), 'scale': scale,
                        'codes_sha256': digest(new_codes), 'entropy_invariant': True})
    return records


def main():
    output = ROOT / 'results/increment_entropy.json'
    assert not output.exists(), 'Preserve original N36 result'
    values, gates = preflight()
    print('Preflight passed:', gates['counts'], flush=True)
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    paths = (ROOT / 'data/corpus.json', SOURCE, Path(__file__), HERE / 'model.py', HERE / 'check.py',
             HERE / 'test_engine.py', HERE / 'PROTOCOL.md')
    report = {'schema': 'eyes-increment-entropy-v1', 'seed': SEED, 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'training_symbols': 688, 'suffix_symbols': 348,
              'versions': {'python': sys.version, 'numpy': np.__version__, 'numba': numba.__version__},
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'gates': gates, 'full_plants': [], 'target_key_fits': 0, 'language_fits': 0, 'control_fits': 0,
              'run_status': 'running', 'translation_authorized': False,
              'boundary': 'Synthetic structural q-only capability. Oracle truth never supplied to search. No Noita fit.'}
    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    save()
    for i in range(8):
        offset, plain, q, increments, raw = plant(i, values)
        cq = model.normalize(q)
        scale = pow(q[1], -1, 83)
        ci = [d * scale % 83 for d in increments]
        check.mechanical(raw, cq, ci, plain)
        entry = {'index': i, 'offset': offset, 'planted_q': q, 'planted_increments': increments,
                 'planted_key_sha256': digest({'q': q, 'increments': increments}), 'canonical_q': cq,
                 'plain_sha256': digest(plain), 'raw_sha256': digest(raw),
                 'unobserved_raw_labels': sorted(set(range(83)) - set(sum(raw.values(), []))),
                 'unobserved_prefix_labels': sorted(set(range(83)) - set(sum(prefix(raw).values(), []))),
                 'true_key_statistics': split_stats(raw, cq), 'invariances': invariances(i, cq, ci, raw, plain)}
        if entry['unobserved_raw_labels']:
            entry.update(status='UNKNOWN_COVERAGE', passed=False, fit=None)
        else:
            fitted = model.fit(prefix(raw), 83, SEED + 500 + i)
            entry['fit'] = fitted
            entry['status'] = fitted['status']
            entry['passed'] = False
            if fitted['status'] == 'HEURISTIC_CANDIDATE':
                entry['fitted_key_statistics'] = split_stats(raw, fitted['q'])
                entry['q_positions_matching'] = sum(a == b for a, b in zip(cq, fitted['q']))
                entry['exact_normalized_q'] = cq == fitted['q']
                entry['passed'] = entry['exact_normalized_q'] and len(entry['fitted_key_statistics']['training']['support']) <= 26 and entry['fitted_key_statistics']['suffix_membership'] >= .9
                entry['oracle_true_minus_selected'] = {part: entry['true_key_statistics'][part]['score'] - entry['fitted_key_statistics'][part]['score'] for part in ('training', 'suffix')}
        report['full_plants'].append(entry)
        save()
        print('Plant', i, entry['status'], 'qmatch', entry.get('q_positions_matching'), '/83',
              'support', len(entry.get('fitted_key_statistics', {}).get('training', {}).get('support', [])),
              'suffix', entry.get('fitted_key_statistics', {}).get('suffix_membership'), 'passed', entry['passed'], flush=True)
    report['capability_gate_passed'] = all(e['passed'] for e in report['full_plants'])
    report['run_status'] = 'finished;synthetic-only;independent audit pending'
    save()
    print('All-eight capability gate:', report['capability_gate_passed'], '; no Noita/translation/control fits')
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
