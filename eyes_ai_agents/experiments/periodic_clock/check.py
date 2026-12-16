"""N62 original-coordinate residue/phase audit; reuses independent N61 proofs."""
import copy
import gzip
import hashlib
import itertools
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.clock_hall import check as hall

NAMES, LENGTHS = hall.NAMES, hall.LENGTHS
PERIODS = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
           59, 61, 67, 71, 73, 79, 81, 82, 83, 1, 4, 8, 16, 32, 64, 80]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i):
    return int.from_bytes(hashlib.sha256(f'N62|2026102962|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def check_layout(raw, period, virtual, layout):
    assert len(virtual) == len(layout) and len(set(x['virtual_row'] for x in layout)) == len(layout)
    seen = set()
    for item in layout:
        key, name, start, stop = item['virtual_row'], item['panel'], item['begin'], item['end']
        assert name in raw and start % period == 0 and 0 <= start < stop <= len(raw[name])
        assert stop == min(start + period, len(raw[name]))
        assert virtual[key] == raw[name][start:stop]
        for offset, value in enumerate(virtual[key]):
            coordinate = (name, start + offset)
            assert coordinate not in seen and (start + offset) % period == offset
            assert value == raw[name][start + offset]
            seen.add(coordinate)
    assert seen == {(name, t) for name, row in raw.items() for t in range(len(row))}


def direct_columns(raw, period):
    columns = [dict() for _ in range(period)]
    for name in sorted(raw):
        for t, value in enumerate(raw[name]):
            columns[t % period].setdefault(value, [name, t])
    return columns


def check_degree_certificate(raw, period, cap, certificate):
    center = certificate['center']
    neighbors = certificate['neighbors']
    assert len(neighbors) == 2 * (cap - 1) + 1 and len(set(neighbors)) == len(neighbors)
    assert center not in neighbors and len(certificate['witnesses']) == len(neighbors)
    for neighbor, witness in zip(neighbors, certificate['witnesses']):
        a, t = witness['left']
        b, u = witness['right']
        assert a in raw and b in raw and 0 <= t < len(raw[a]) and 0 <= u < len(raw[b])
        assert raw[a][t] == center and raw[b][u] == neighbor and t % period == u % period


def validate(raw, payload, supplied_q=None):
    period = payload['period']
    virtual, layout, assessment = payload['virtual_rows'], payload['layout'], payload['assessment']
    check_layout(raw, period, virtual, layout)
    columns = direct_columns(raw, period)
    closed = [{v} for v in range(assessment['n'])]
    for col in columns:
        for v in col:
            closed[v] |= set(col)
    assert digest([sorted(s) for s in closed]) == assessment['graph_sha256']
    if assessment['status'] == 'EXCLUDED_DEGREE':
        degrees = [len(s) - 1 for s in closed]
        assert assessment['degrees'] == degrees
        assert assessment['root'] == min(range(len(closed)), key=lambda x: (-degrees[x], x))
        assert assessment['degree_vertex'] == next(x for x, s in enumerate(closed) if len(s) > 2 * assessment['cap'] - 1)
        assert assessment['matching_calls'] == assessment['edge_visits'] == 0 and assessment['anchors'] == []
        assert supplied_q is None and assessment['prefix_sha256'] == digest(virtual)
        counts = {'matching': 0, 'hall': 0, 'static': 0, 'assignments': 0}
        cert = payload['original_coordinate_certificate']
        assert cert['center'] == assessment['degree_vertex']
        check_degree_certificate(raw, period, assessment['cap'], cert)
        assert set(cert['neighbors']) <= closed[cert['center']]
    else:
        counts = hall.validate(virtual, assessment, supplied_q)
        assert payload['original_coordinate_certificate'] is None
    return counts


def oracle(raw, n, cap, period):
    accepted, table_count, first = 0, 0, None
    # Count key tables by exact factorization over independent residues, not an
    # explicit loop over all n^period phase vectors.
    for q in itertools.permutations(range(n)):
        options = []
        for residue in range(period):
            phase = [k for k in range(n) if all((q[value] + k) % n < cap
                     for row in raw.values() for t, value in enumerate(row) if t % period == residue)]
            if not phase:
                break
            options.append(phase)
        else:
            accepted += 1
            table_count += math.prod(map(len, options))
            if first is None:
                first = {'q': list(q), 'K': [possible[0] for possible in options]}
    return {'compatible_q': accepted, 'compatible_q_phase_tables': table_count, 'first_witness': first}


def tiny(i):
    if i == 0:
        return 2, 1, {'A': [0, 1, 2], 'B': [0, 1, 2]}
    rng, cap, period = random.Random(number('tiny', i)), 1 + i % 2, 1 + i % 5
    if i < 32:
        return cap, period, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    q = rng.sample(range(5), 5)
    keys = [rng.randrange(5) for _ in range(period)]
    inverse = {pos: raw for raw, pos in enumerate(q)}
    rows = {name: [inverse[(rng.randrange(cap) - keys[t % period]) % 5] for t in range(7)] for name in ('A', 'B')}
    return cap, period, rows


def positive(i):
    period, rng = PERIODS[i], random.Random(number('positive', i))
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83) for _ in range(period)]
    inverse = {pos: raw for raw, pos in enumerate(q)}
    plain, raw = {}, {}
    for name, length in zip(NAMES, LENGTHS):
        text, row = [], []
        for t in range(length):
            forbidden = ((q[row[-1]] + keys[t % period]) % 83) if row else None
            choices = [slot for slot in range(30) if slot != forbidden]
            slot = rng.choice(choices)
            text.append(slot)
            row.append(inverse[(slot - keys[t % period]) % 83])
        plain[name], raw[name] = text, row
    return {'index': i, 'period': period, 'q': q, 'K': keys, 'plain': plain, 'raw': raw,
            'key_sha256': digest({'period': period, 'q': q, 'K': keys}),
            'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}


def verify_key(fixture):
    q, keys, period = fixture['q'], fixture['K'], fixture['period']
    assert sorted(q) == list(range(83)) and len(keys) == period
    for name in NAMES:
        raw, plain = fixture['raw'][name], fixture['plain'][name]
        assert len(raw) == len(plain) == LENGTHS[NAMES.index(name)]
        assert [(q[c] + keys[t % period]) % 83 for t, c in enumerate(raw)] == plain
        assert all(slot in range(30) for slot in plain) and all(a != b for a, b in zip(raw, raw[1:]))


def union_status(entries, claimed):
    assert [e['period'] for e in entries] == list(range(1, 84))
    excluded = all(e['status'].startswith('EXCLUDED') for e in entries)
    assert claimed == ('ALL_PERIODS_EXCLUDED' if excluded else 'UNKNOWN_PERIODS_REMAIN')


def negatives():
    output = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            output.append(name)
            return
        raise AssertionError(name + ' accepted')
    raw = {'A': [0, 1, 2]}
    virtual = {'A:0': [0, 1], 'A:2': [2]}
    layout = [{'virtual_row': 'A:0', 'panel': 'A', 'begin': 0, 'end': 2},
              {'virtual_row': 'A:2', 'panel': 'A', 'begin': 2, 'end': 3}]
    bad = copy.deepcopy(layout)
    bad[0]['begin'] = 1
    reject('wrong_residue_origin', lambda: check_layout(raw, 2, virtual, bad))
    reject('missing_source_cell', lambda: check_layout(raw, 2, {'A:0': [0, 1]}, layout[:1]))
    duplicate = virtual | {'duplicate': [0, 1]}
    dl = layout + [{'virtual_row': 'duplicate', 'panel': 'A', 'begin': 0, 'end': 2}]
    reject('duplicated_source_cell', lambda: check_layout(raw, 2, duplicate, dl))
    def false_phase():
        q, keys = list(range(5)), [0]
        assert all((q[c] + keys[t % 1]) % 5 < 2 for t, c in enumerate([0, 1, 2]))
    reject('wrong_phase_reuse', false_phase)
    reject('invalid_original_coordinate_edge', lambda: check_degree_certificate(raw, 1, 1,
           {'center': 0, 'neighbors': [1], 'witnesses': [{'left': ['A', 0], 'right': ['A', 2]}]}))
    reject('missing_period_union', lambda: union_status([{'period': p, 'status': 'EXCLUDED_DEGREE'} for p in range(1, 83)], 'ALL_PERIODS_EXCLUDED'))
    reject('UNKNOWN_as_exclusion', lambda: union_status([{'period': p, 'status': 'UNKNOWN_SURVIVES_HALL'} for p in range(1, 84)], 'ALL_PERIODS_EXCLUDED'))
    return output


def main():
    path = ROOT / 'results/periodic_clock.json'
    r = json.loads(path.read_text())
    for p, h in r['hashes'].items():
        assert sha(ROOT / p) == h
    pre = json.loads((ROOT / 'results/periodic_clock_preflight.json').read_text())
    assert pre['negative_fixtures'] == negatives()
    assert len(pre['tiny']) == 64
    for i, fixture in enumerate(pre['tiny']):
        cap, period, raw = tiny(i)
        assert fixture['cap'] == cap and fixture['period'] == period and fixture['raw'] == raw
        exact = oracle(raw, 5, cap, period)
        assert exact == fixture['oracle']
        q = exact['first_witness']['q'] if exact['first_witness'] else None
        validate(raw, fixture['payload'], q)
        if fixture['payload']['assessment']['status'].startswith('EXCLUDED'):
            assert exact['compatible_q'] == 0
    assert pre['free_phase_boundary']['compatible_permutations'] == 120
    assert pre['tiny'][0]['oracle']['compatible_q'] == 0
    totals = {'matching': 0, 'hall': 0, 'static': 0, 'assignments': 0}
    positive_cells = 0
    assert len(r['positives']) == 32
    for i, item in enumerate(r['positives']):
        location = ROOT / item['artifact']
        assert sha(location) == item['sha256']
        payload = json.loads(gzip.decompress(location.read_bytes()))
        fixture = positive(i)
        assert payload['fixture'] == fixture
        verify_key(fixture)
        assert payload['test']['period'] == PERIODS[i]
        assert payload['test']['assessment']['status'] == 'UNKNOWN_SURVIVES_HALL'
        validate(hall.prefix(fixture['raw']), payload['test'], fixture['q'])
        positive_cells += 1036
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    corpus = {name: corpus[name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS
    controls = hall.controls(corpus)
    assert [(x['kind'], x['index']) for x in r['scans']] == [('target', 0)] + [('control', i) for i in range(16)]
    period_counts = {}
    original_degree_edges = 0
    for scan in r['scans']:
        raw = corpus if scan['kind'] == 'target' else controls[scan['index']]
        assert scan['raw_sha256'] == digest(raw)
        union_status(scan['periods'], scan['status'])
        assert scan['matching_calls'] == sum(p['matching_calls'] for p in scan['periods']) <= 83 * 4000
        for entry in scan['periods']:
            location = ROOT / entry['artifact']
            assert sha(location) == entry['sha256']
            payload = json.loads(gzip.decompress(location.read_bytes()))
            assert entry['period'] == payload['period']
            result = payload['assessment']
            assert entry['status'] == result['status'] and result['matching_limit'] == 4000
            assert entry['matching_calls'] == result['matching_calls']
            verified = validate(hall.prefix(raw), payload)
            for key, value in verified.items():
                totals[key] += value
            period_counts[entry['status']] = period_counts.get(entry['status'], 0) + 1
            if payload['original_coordinate_certificate']:
                original_degree_edges += len(payload['original_coordinate_certificate']['neighbors'])
        print('Audited periodic scan', scan['kind'], scan['index'], scan['status'], scan['matching_calls'], flush=True)
    assert r['analysis_cells_loaded'] == 1036 and r['constraint_cells'] == 688 and r['suffix_cells_not_constrained'] == 348
    assert r['full_key_fits'] == r['language_fits'] == r['native_solver_calls'] == 0
    output = ROOT / 'results/periodic_clock_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_PERIOD_FOLD_AND_ORIGINAL_SOURCE_CERTIFICATE_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'tiny_oracles': 64,
             'tiny_q_permutations': 64 * 120, 'positive_cells': positive_cells,
             'period_tests': 17 * 83, 'period_status_counts': period_counts,
             'original_coordinate_degree_edges': original_degree_edges, 'verified_scan_case_counts': totals,
             'negative_fixtures': pre['negative_fixtures'],
             'scope': 'Exact p1..83 periodic-family constraints at L<=30 only. Original-coordinate folding, phase reuse, all certificates/witnesses and supplied positive keys; not a recovered mechanism/key/plaintext or arbitrary-clock exclusion.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N62 independent original-source audit', sha(output))


if __name__ == '__main__':
    main()
