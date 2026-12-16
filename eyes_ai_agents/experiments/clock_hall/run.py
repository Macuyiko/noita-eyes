"""Frozen N61 proof-producing relaxation; every witness checked before target."""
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
from experiments.clock_hall import check as c, engine as e

NAMES, LENGTHS = c.NAMES, c.LENGTHS
DIRECTORY = ROOT / 'results/clock_hall'


def tiny(i):
    rng, cap = random.Random(e.seed('tiny', i)), 1 + i % 2
    if i == 0:
        return 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
    if i < 32:
        return cap, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    q = rng.sample(range(5), 5)
    keys = [rng.randrange(5) for _ in range(7)]
    return cap, {name: [q.index((rng.randrange(cap) - k) % 5) for k in keys] for name in ('A', 'B')}


def positive(i):
    rng = random.Random(e.seed('positive', i))
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83)]
    for _ in range(max(LENGTHS) - 1):
        keys.append((keys[-1] + rng.randrange(30, 54)) % 83)
    plain = {name: [rng.randrange(30) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
    wheel = [q.index(pos) for pos in range(83)]
    raw = {name: [wheel[(l - keys[t]) % 83] for t, l in enumerate(row)] for name, row in plain.items()}
    return {'index': i, 'q': q, 'K': keys, 'plain': plain, 'raw': raw,
            'key_sha256': e.digest({'q': q, 'K': keys}), 'plain_sha256': e.digest(plain), 'raw_sha256': e.digest(raw)}


def preflight():
    path = ROOT / 'results/clock_hall_preflight.json'
    assert not path.exists()
    result = {'status': 'RUNNING', 'tiny': [], 'matching_fixtures': [], 'budget_fixtures': [], 'negative_fixtures': []}
    for i in range(64):
        cap, raw = tiny(i)
        assert (cap, raw) == c.tiny(i)
        oracle = c.full_oracle(raw, 5, cap)
        witness = oracle['first_witness']
        assessment = e.assess(raw, 5, cap, supplied_q=witness['q'] if witness else None)
        c.validate(raw, assessment, witness['q'] if witness else None)
        if assessment['status'].startswith('EXCLUDED'):
            assert oracle['compatible_permutations'] == 0
        if i >= 32:
            assert witness is not None and assessment['status'] == 'UNKNOWN_SURVIVES_HALL'
        if i == 0:
            assert assessment['status'].startswith('EXCLUDED') and oracle['compatible_permutations'] == 0
        result['tiny'].append({'index': i, 'cap': cap, 'raw': raw, 'oracle': oracle, 'assessment': assessment})
    for i in range(128):
        n, rng = 2 + i % 6, random.Random(e.seed('matching', i))
        domain = [sum(1 << j for j in range(n) if rng.random() < .5) for _ in range(n)]
        record = e.matching(domain)
        sets = [set(e.bits(mask)) for mask in domain]
        count = sum(all((domain[x] >> q[x]) & 1 for x in range(n)) for q in itertools.permutations(range(n)))
        c.verify_matching(sets, record)
        assert (record['status'] == 'RELAXATION_MATCH') == (count > 0)
        result['matching_fixtures'].append({'index': i, 'domains': [sorted(s) for s in sets], 'oracle_matchings': count, 'result': record})
    raw = {'A': [0], 'B': [0]}
    for limit in (0, 1, 7, 8):
        record = e.assess(raw, 5, 2, limit)
        c.validate(raw, record)
        expected = 'UNKNOWN_SURVIVES_HALL' if limit == 8 else 'UNKNOWN_BUDGET'
        assert record['status'] == expected
        result['budget_fixtures'].append({'limit': limit, 'assessment': record})
    def reject(name, call):
        try:
            call()
        except AssertionError:
            result['negative_fixtures'].append(name)
            return
        raise AssertionError(name + ' unexpectedly accepted')
    def equal(a, b):
        assert a == b
    reject('bad_Hall_union', lambda: c.verify_matching([{0}, {0}], {'status': 'HALL_REJECT', 'variables': [0, 1], 'position_mask': 2, 'edge_visits': 1}))
    reject('bad_matching', lambda: c.verify_matching([{0}, {1}], {'status': 'RELAXATION_MATCH', 'assignment': [0, 0], 'edge_visits': 2}))
    reject('omitted_variable', lambda: c.verify_matching([{0}, {1}], {'status': 'RELAXATION_MATCH', 'assignment': [0], 'edge_visits': 1}))
    reject('wrong_reflection', lambda: equal([0, 4, 1, 2, 3][1], e.true_gauge([0, 4, 1, 2, 3], 0, 1, 5)[0]))
    reject('false_full_key_claim', lambda: equal('RELAXATION_MATCH', 'RECOVERED_FULL_CIPHER_KEY'))
    corpus_path = ROOT / 'data/corpus.json'
    assert c.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    reject('wrong_input_hash', lambda: equal(c.sha(corpus_path), '0' * 64))
    result['hashes'] = {p.relative_to(ROOT).as_posix(): c.sha(p) for p in (
        Path(__file__), HERE / 'engine.py', HERE / 'check.py', HERE / 'PROTOCOL.md', corpus_path,
        ROOT / 'results/conditional_gap.json', ROOT / 'results/token_dictionary_preflight.json')}
    result['status'] = 'PASS_PREFLIGHT'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N61 preflight', c.sha(path), flush=True)


def artifact(kind, index, payload):
    location = DIRECTORY / f'{kind}_{index}.json.gz'
    assert not location.exists()
    body = json.dumps(payload, separators=(',', ':')).encode('utf-8')
    location.write_bytes(gzip.compress(body, mtime=0))
    return location.relative_to(ROOT).as_posix(), c.sha(location)


def controls(corpus):
    # Fixed previously audited N44 sampler; all metadata hashes checked before use.
    from experiments.public_automaton.check import raw_controls
    return raw_controls(corpus)


def main():
    path = ROOT / 'results/clock_hall.json'
    assert not path.exists()
    pre_path = ROOT / 'results/clock_hall_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_PREFLIGHT'
    for p, h in pre['hashes'].items():
        assert c.sha(ROOT / p) == h
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    corpus = {name: corpus[name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS
    r = {'schema': 'eyes-clock-hall-v1', 'coordinates': 'zero-based/header-inclusive/half-open',
         'hashes': {**pre['hashes'], pre_path.relative_to(ROOT).as_posix(): c.sha(pre_path),
                    'experiments/public_automaton/check.py': c.sha(ROOT / 'experiments/public_automaton/check.py')},
         'tiny': pre['tiny'], 'matching_fixtures': pre['matching_fixtures'],
         'budget_fixtures': pre['budget_fixtures'], 'negative_fixtures': pre['negative_fixtures'],
         'datasets': [], 'global_invariances': [], 'analysis_symbols_loaded': 1036,
         'training_cells': 688, 'suffix_cells_unused': 348,
         'full_key_fits': 0, 'language_fits': 0, 'native_solver_calls': 0, 'status': 'RUNNING_POSITIVE_CERTIFICATE_GATES'}
    DIRECTORY.mkdir(exist_ok=True)
    def save():
        path.write_text(json.dumps(r, indent=2) + '\n')
    save()
    positives = []
    for i in range(32):
        fixture = positive(i)
        assert fixture == c.positive(i)
        assert all(a != b for row in fixture['raw'].values() for a, b in zip(row, row[1:]))
        start = time.monotonic()
        assessment = e.assess(c.prefix(fixture['raw']), 83, 30, supplied_q=fixture['q'])
        assert assessment['status'] == 'UNKNOWN_SURVIVES_HALL'
        c.validate(c.prefix(fixture['raw']), assessment, fixture['q'])
        payload = {'fixture': fixture, 'assessment': assessment}
        location, h = artifact('positive', i, payload)
        r['datasets'].append({'kind': 'positive', 'index': i, 'raw_sha256': fixture['raw_sha256'],
                              'status': assessment['status'], 'artifact': location, 'sha256': h,
                              'producer_and_witness_check_seconds': time.monotonic() - start})
        positives.append(fixture)
        save()
        print('Positive', i, assessment['status'], assessment['matching_calls'], flush=True)
    first = positives[0]
    for i in range(16):
        p = random.Random(e.seed('rename', i)).sample(range(83), 83)
        raw = {name: [p[x] for x in row] for name, row in first['raw'].items()}
        q = [0] * 83
        for x in range(83):
            q[p[x]] = first['q'][x]
        prep = e.prepare(c.prefix(raw), 83, 30)
        for v in range(83):
            if v == prep['root']:
                continue
            distance, gauge = e.true_gauge(q, prep['root'], v, 83)
            domain = e.domains(prep, v, distance)
            assert all((domain[x] >> gauge[x]) & 1 for x in range(83))
        r['global_invariances'].append({'index': i, 'permutation': p, 'raw_sha256': e.digest(raw), 'q_sha256': e.digest(q)})
    raw_controls = controls(corpus)
    assert raw_controls == c.controls(corpus)
    r['status'] = 'RUNNING_TARGET_AND_MATCHED_CONTROL_CERTIFICATES'
    save()
    for kind, i, raw in [('target', 0, corpus)] + [('control', i, row) for i, row in enumerate(raw_controls)]:
        start = time.monotonic()
        assessment = e.assess(c.prefix(raw), 83, 30)
        c.validate(c.prefix(raw), assessment)
        location, h = artifact(kind, i, {'assessment': assessment})
        r['datasets'].append({'kind': kind, 'index': i, 'raw_sha256': e.digest(raw),
                              'status': assessment['status'], 'artifact': location, 'sha256': h,
                              'producer_and_witness_check_seconds': time.monotonic() - start})
        save()
        print(kind, i, assessment['status'], assessment['matching_calls'], flush=True)
    r['status'] = 'FINISHED_EXACT_NECESSARY_TEST_INDEPENDENT_AUDIT_PENDING'
    save()
    print('N61 result', c.sha(path), flush=True)


if __name__ == '__main__':
    if '--preflight' in sys.argv:
        preflight()
    else:
        main()
