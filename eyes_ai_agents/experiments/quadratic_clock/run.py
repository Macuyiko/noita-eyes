"""N63 finite complete quadratic-clock decisions, with proof gates first."""
import gzip
import itertools
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.quadratic_clock import engine as e
from experiments.quadratic_clock import check as c

DIRECTORY = ROOT / 'results/quadratic_clock'


def tiny(i):
    if i == 0:
        return 1, {'A': [0, 1, 2, 3, 4, 0], 'B': [0, 1, 2, 3, 4, 0]}
    rng, cap = random.Random(e.seed('tiny', i)), 1 + i % 2
    if i < 32:
        return cap, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    a, b = rng.choice(e.coefficients(5))
    q = rng.sample(range(5), 5)
    wheel = [q.index(p) for p in range(5)]
    return cap, {name: [wheel[(rng.randrange(cap) - a * t * t - b * t) % 5] for t in range(7)] for name in ('A', 'B')}


def positive(i):
    rng = random.Random(e.seed('positive', i))
    a, b = [(0, 0), (0, 1), (0, 41), (1, 0)][i] if i < 4 else rng.choice(e.coefficients(83))
    q = rng.sample(range(83), 83)
    wheel = [q.index(p) for p in range(83)]
    raw, plain = {}, {}
    for name, length in zip(c.NAMES, c.LENGTHS):
        row, slots = [], []
        for t in range(length):
            phase = (a * t * t + b * t) % 83
            possible = [p for p in range(30) if not row or wheel[(p - phase) % 83] != row[-1]]
            slot = rng.choice(possible)
            row.append(wheel[(slot - phase) % 83])
            slots.append(slot)
        raw[name], plain[name] = row, slots
    return {'index': i, 'a': a, 'b': b, 'q': q, 'raw': raw, 'plain': plain,
            'key_sha256': e.digest({'a': a, 'b': b, 'q': q}),
            'raw_sha256': e.digest(raw), 'plain_sha256': e.digest(plain)}


def preflight():
    path = ROOT / 'results/quadratic_clock_preflight.json'
    assert not path.exists()
    c.coefficient_scope(e.coefficients(5), 5)
    c.coefficient_scope(e.coefficients(83), 83)
    result = {'tiny': [], 'matching_support_fixtures': [], 'negative_fixtures': c.negatives()}
    for i in range(64):
        cap, raw = tiny(i)
        assert (cap, raw) == c.tiny(i)
        records = e.scan(raw, 5, cap)
        exact = []
        for record in records:
            answer = c.oracle(raw, 5, cap, record['a'], record['b'])
            c.validate_decision(raw, 5, cap, record)
            assert (record['status'] == 'COMPATIBLE_MECHANICAL_KEY') == (answer['key_count'] > 0)
            if answer['key_count']:
                assert record['supported_positions'] == answer['supported_positions']
            exact.append(answer)
        result['tiny'].append({'index': i, 'cap': cap, 'raw': raw, 'results': records, 'oracle': exact})
    old_path = ROOT / 'results/clock_hall_preflight.json'
    old = json.loads(old_path.read_text())['matching_fixtures']
    assert len(old) == 128
    permutations_checked = 0
    for i, fixture in enumerate(old):
        domain = fixture['domains']
        keys = []
        for q in itertools.permutations(range(len(domain))):
            permutations_checked += 1
            if all(q[x] in domain[x] for x in range(len(domain))):
                keys.append(q)
        assert len(keys) == fixture['oracle_matchings']
        c.matching_check.verify_matching([set(s) for s in domain], fixture['result'])
        support = None
        if keys:
            masks = [sum(1 << p for p in choices) for choices in domain]
            support = e.supports(masks, fixture['result']['assignment'])
            expected = [sum(1 << p for p in {q[x] for q in keys}) for x in range(len(domain))]
            assert support == expected
            c.verify_support([set(s) for s in domain], fixture['result']['assignment'], support)
        else:
            assert fixture['result']['status'] == 'HALL_REJECT'
        result['matching_support_fixtures'].append({'index': i, 'supported_positions': support, 'oracle_matchings': len(keys)})
    assert permutations_checked == 124160
    files = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'check.py', 'run.py')]
    files += [ROOT / name for name in ('data/corpus.json', 'experiments/clock_hall/engine.py',
              'experiments/clock_hall/check.py', 'results/clock_hall_preflight.json',
              'results/conditional_gap.json', 'results/token_dictionary_preflight.json')]
    result['hashes'] = {p.relative_to(ROOT).as_posix(): c.sha(p) for p in files}
    assert result['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    result['matching_full_assignments_checked'] = permutations_checked
    result['tiny_coefficient_q_combinations'] = 64 * 13 * 120
    result['status'] = 'PASS_SMALL_EXACT_DECISION_AND_SUPPORT_GATES_FULL_POSITIVES_PENDING'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N63 small preflight', c.sha(path), flush=True)


def artifact(name, payload):
    path = DIRECTORY / (name + '.json.gz')
    assert not path.exists()
    path.write_bytes(gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0))
    return {'artifact': path.relative_to(ROOT).as_posix(), 'sha256': c.sha(path)}


def main():
    path = ROOT / 'results/quadratic_clock.json'
    assert not path.exists()
    pre_path = ROOT / 'results/quadratic_clock_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_SMALL_EXACT_DECISION_AND_SUPPORT_GATES_FULL_POSITIVES_PENDING'
    for p, h in pre['hashes'].items():
        assert c.sha(ROOT / p) == h
    r = {'schema': 'eyes-quadratic-clock-v1', 'coordinates': 'zero-based/header-inclusive/half-open original positions',
         'hashes': pre['hashes'] | {pre_path.relative_to(ROOT).as_posix(): c.sha(pre_path)},
         'analysis_cells_loaded': 1036, 'prefix_cells': 688, 'suffix_cells': 348,
         'language_fits': 0, 'native_solver_calls': 0, 'positives': [], 'conjugations': [], 'tests': [],
         'status': 'RUNNING_FULL_SUPPLIED_KEY_GATES_NO_ACTUAL_FITS'}
    DIRECTORY.mkdir(exist_ok=True)
    def save():
        path.write_text(json.dumps(r, indent=2) + '\n')
    save()
    positive3 = None
    for i in range(32):
        fixture = positive(i)
        assert fixture == c.positive(i)
        assert all(a != b for row in fixture['raw'].values() for a, b in zip(row, row[1:]))
        assert all((fixture['q'][x] + fixture['a'] * t * t + fixture['b'] * t) % 83 == fixture['plain'][name][t]
                   for name, row in fixture['raw'].items() for t, x in enumerate(row))
        start = time.monotonic()
        payload = e.dataset(fixture['raw'], 83, 30)
        c.validate_dataset(fixture['raw'], payload, fixture['q'], fixture['a'], fixture['b'])
        entry = artifact(f'positive_{i}', {'fixture': fixture, 'result': payload})
        entry.update({'index': i, 'a': fixture['a'], 'b': fixture['b'],
                      'prefix_compatible_coefficients': payload['prefix_compatible_coefficients'],
                      'full_compatible_coefficients': payload['full_compatible_coefficients'],
                      'producer_and_literal_check_seconds': time.monotonic() - start})
        r['positives'].append(entry)
        if i == 3:
            positive3 = (fixture, payload)
        save()
        print('Positive', i, (fixture['a'], fixture['b']), 'prefix/full coefficients',
              payload['prefix_compatible_coefficients'], payload['full_compatible_coefficients'], flush=True)
    fixture, base = positive3
    truth = next(x for x in base['prefix'] if (x['a'], x['b']) == (fixture['a'], fixture['b']))
    for i in range(16):
        p = random.Random(e.seed('rename', i)).sample(range(83), 83)
        raw = {name: [p[x] for x in row] for name, row in fixture['raw'].items()}
        record = e.decide(c.matching_check.prefix(raw), 83, 30, fixture['a'], fixture['b'])
        c.validate_decision(c.matching_check.prefix(raw), 83, 30, record)
        expected = [0] * 83
        for x in range(83):
            expected[p[x]] = truth['supported_positions'][x]
        assert record['status'] == 'COMPATIBLE_MECHANICAL_KEY' and record['supported_positions'] == expected
        r['conjugations'].append({'index': i, 'permutation': p, 'record': record, 'raw_sha256': e.digest(raw)})
    r['status'] = 'ALL_PROOF_GATES_PASSED_RUNNING_ACTUAL_AND_CONTROLS'
    save()
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    corpus = {name: corpus[name] for name in c.NAMES}
    assert tuple(map(len, corpus.values())) == c.LENGTHS
    controls = c.matching_check.controls(corpus)
    for kind, i, raw in [('target', 0, corpus)] + [('control', j, control) for j, control in enumerate(controls)]:
        start = time.monotonic()
        payload = e.dataset(raw, 83, 30)
        c.validate_dataset(raw, payload)
        entry = artifact(f'{kind}_{i}', payload)
        entry.update({'kind': kind, 'index': i, 'raw_sha256': e.digest(raw), 'status': payload['status'],
                      'prefix_compatible_coefficients': payload['prefix_compatible_coefficients'],
                      'full_compatible_coefficients': payload['full_compatible_coefficients'],
                      'producer_and_literal_check_seconds': time.monotonic() - start})
        r['tests'].append(entry)
        save()
        print(kind, i, payload['status'], payload['prefix_compatible_coefficients'], payload['full_compatible_coefficients'], flush=True)
    r['status'] = 'FINISHED_COMPLETE_QUADRATIC_CLOCK_DECISIONS_AUDIT_PENDING'
    save()
    print('N63 result', c.sha(path), flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
