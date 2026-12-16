"""N62 finite p1..83 phase-table test; immutable N61 necessary proof primitive."""
import gzip
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.clock_hall import engine as hall_engine
from experiments.periodic_clock import check as c

NAMES, LENGTHS, PERIODS = c.NAMES, c.LENGTHS, c.PERIODS
DIRECTORY = ROOT / 'results/periodic_clock'


def number(role, i):
    import hashlib
    return int.from_bytes(hashlib.sha256(f'N62|2026102962|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def fold(raw, period):
    virtual, layout = {}, []
    for name, row in raw.items():
        for begin in range(0, len(row), period):
            end = min(begin + period, len(row))
            key = f'{name}:{begin}'
            assert key not in virtual
            virtual[key] = row[begin:end]
            layout.append({'virtual_row': key, 'panel': name, 'begin': begin, 'end': end})
    return virtual, layout


def source_degree_certificate(raw, period, cap, center):
    residue = [{} for _ in range(period)]
    for name in sorted(raw):
        for t, value in enumerate(raw[name]):
            residue[t % period].setdefault(value, [name, t])
    edges = {}
    for column in residue:
        if center in column:
            for other, coordinate in column.items():
                if other != center:
                    candidate = {'left': column[center], 'right': coordinate}
                    if other not in edges or (candidate['left'], candidate['right']) < (edges[other]['left'], edges[other]['right']):
                        edges[other] = candidate
    neighbors = sorted(edges)[:2 * (cap - 1) + 1]
    assert len(neighbors) == 2 * (cap - 1) + 1
    return {'center': center, 'neighbors': neighbors, 'witnesses': [edges[v] for v in neighbors]}


def test_period(raw, n, cap, period, supplied_q=None):
    virtual, layout = fold(raw, period)
    # Exact N61 early-degree path without unnecessary distance-table allocation.
    columns = [set() for _ in range(period)]
    for row in virtual.values():
        for r, value in enumerate(row):
            columns[r].add(value)
    closed = [{x} for x in range(n)]
    for column in columns:
        for x in column:
            closed[x].update(column)
    degrees = [len(s) - 1 for s in closed]
    bad = next((x for x in range(n) if degrees[x] > 2 * (cap - 1)), None)
    if bad is not None:
        assert supplied_q is None, 'A periodic positive failed the degree bound'
        assessment = {'n': n, 'cap': cap, 'root': max(range(n), key=lambda x: (degrees[x], -x)),
                      'degrees': degrees, 'graph_sha256': c.digest([sorted(s) for s in closed]),
                      'prefix_sha256': c.digest(virtual), 'matching_limit': 4000, 'matching_calls': 0,
                      'edge_visits': 0, 'anchors': [], 'status': 'EXCLUDED_DEGREE', 'degree_vertex': bad}
        cert = source_degree_certificate(raw, period, cap, bad)
    else:
        assessment = hall_engine.assess(virtual, n, cap, 4000, supplied_q)
        cert = None
    return {'period': period, 'virtual_rows': virtual, 'layout': layout,
            'assessment': assessment, 'original_coordinate_certificate': cert}


def tiny(i):
    if i == 0:
        return 2, 1, {'A': [0, 1, 2], 'B': [0, 1, 2]}
    rng, cap, period = random.Random(number('tiny', i)), 1 + i % 2, 1 + i % 5
    if i < 32:
        return cap, period, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    q = rng.sample(range(5), 5)
    keys = [rng.randrange(5) for _ in range(period)]
    raw = {name: [q.index((rng.randrange(cap) - keys[t % period]) % 5) for t in range(7)] for name in ('A', 'B')}
    return cap, period, raw


def positive(i):
    period, rng = PERIODS[i], random.Random(number('positive', i))
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83) for _ in range(period)]
    wheel = [q.index(x) for x in range(83)]
    plain, raw = {}, {}
    for name, n in zip(NAMES, LENGTHS):
        text, row = [], []
        for t in range(n):
            choices = [slot for slot in range(30) if not row or wheel[(slot - keys[t % period]) % 83] != row[-1]]
            slot = rng.choice(choices)
            text.append(slot)
            row.append(wheel[(slot - keys[t % period]) % 83])
        plain[name], raw[name] = text, row
    return {'index': i, 'period': period, 'q': q, 'K': keys, 'plain': plain, 'raw': raw,
            'key_sha256': c.digest({'period': period, 'q': q, 'K': keys}),
            'raw_sha256': c.digest(raw), 'plain_sha256': c.digest(plain)}


def preflight():
    path = ROOT / 'results/periodic_clock_preflight.json'
    assert not path.exists()
    result = {'tiny': [], 'negative_fixtures': c.negatives()}
    for i in range(64):
        cap, period, raw = tiny(i)
        assert (cap, period, raw) == c.tiny(i)
        exact = c.oracle(raw, 5, cap, period)
        q = exact['first_witness']['q'] if exact['first_witness'] else None
        payload = test_period(raw, 5, cap, period, q)
        c.validate(raw, payload, q)
        unchanged = hall_engine.assess(payload['virtual_rows'], 5, cap, 4000, q)
        assert unchanged == payload['assessment'], 'Early degree path differs from immutable primitive'
        if payload['assessment']['status'].startswith('EXCLUDED'):
            assert exact['compatible_q'] == 0
        if i >= 32:
            assert exact['compatible_q'] > 0 and payload['assessment']['status'] == 'UNKNOWN_SURVIVES_HALL'
        result['tiny'].append({'index': i, 'cap': cap, 'period': period, 'raw': raw, 'oracle': exact, 'payload': payload})
    result['free_phase_boundary'] = c.hall.full_oracle({'A': [0, 1, 2], 'B': [0, 1, 2]}, 5, 2)
    assert result['free_phase_boundary']['compatible_permutations'] == 120
    assert result['tiny'][0]['oracle']['compatible_q'] == 0
    prior_path = ROOT / 'results/clock_hall_audit.json'
    prior = json.loads(prior_path.read_text())
    assert prior['status'] == 'PASS_LITERAL_CERTIFICATE_AND_RELAXATION_AUDIT_NOT_SOLUTION'
    files = [Path(__file__), HERE / 'check.py', HERE / 'PROTOCOL.md',
             ROOT / 'experiments/clock_hall/engine.py', ROOT / 'experiments/clock_hall/check.py',
             ROOT / 'data/corpus.json', ROOT / 'results/conditional_gap.json',
             ROOT / 'results/token_dictionary_preflight.json', prior_path]
    result['hashes'] = {p.relative_to(ROOT).as_posix(): c.sha(p) for p in files}
    assert result['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    result['status'] = 'PASS_PERIODIC_FOLD_PREFLIGHT'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N62 preflight', c.sha(path), flush=True)


def save_artifact(name, payload):
    path = DIRECTORY / (name + '.json.gz')
    assert not path.exists()
    path.write_bytes(gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0))
    return path.relative_to(ROOT).as_posix(), c.sha(path)


def main():
    path = ROOT / 'results/periodic_clock.json'
    assert not path.exists()
    pre_path = ROOT / 'results/periodic_clock_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_PERIODIC_FOLD_PREFLIGHT'
    for p, h in pre['hashes'].items():
        assert c.sha(ROOT / p) == h
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    corpus = {name: corpus[name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS
    r = {'schema': 'eyes-periodic-clock-v1', 'coordinates': 'zero-based/header-inclusive/half-open original positions',
         'hashes': pre['hashes'] | {pre_path.relative_to(ROOT).as_posix(): c.sha(pre_path)},
         'positives': [], 'scans': [], 'analysis_cells_loaded': 1036, 'constraint_cells': 688,
         'suffix_cells_not_constrained': 348, 'full_key_fits': 0, 'language_fits': 0, 'native_solver_calls': 0,
         'status': 'RUNNING_PERIODIC_POSITIVE_PROOF_GATES'}
    DIRECTORY.mkdir(exist_ok=True)
    def save():
        path.write_text(json.dumps(r, indent=2) + '\n')
    save()
    for i in range(32):
        fixture = positive(i)
        assert fixture == c.positive(i)
        c.verify_key(fixture)
        start = time.monotonic()
        payload = test_period(c.hall.prefix(fixture['raw']), 83, 30, fixture['period'], fixture['q'])
        assert payload['assessment']['status'] == 'UNKNOWN_SURVIVES_HALL'
        c.validate(c.hall.prefix(fixture['raw']), payload, fixture['q'])
        location, h = save_artifact(f'positive_{i}', {'fixture': fixture, 'test': payload})
        r['positives'].append({'index': i, 'period': fixture['period'], 'artifact': location, 'sha256': h,
                               'matching_calls': payload['assessment']['matching_calls'],
                               'producer_and_literal_check_seconds': time.monotonic() - start})
        save()
        print('Positive', i, 'period', fixture['period'], payload['assessment']['status'], flush=True)
    raw_controls = c.hall.controls(corpus)
    r['status'] = 'RUNNING_ALL83_PERIODS_TARGET_AND_CONTROLS'
    for kind, index, raw in [('target', 0, corpus)] + [('control', j, row) for j, row in enumerate(raw_controls)]:
        scan = {'kind': kind, 'index': index, 'raw_sha256': c.digest(raw), 'periods': [], 'matching_calls': 0, 'status': 'RUNNING'}
        r['scans'].append(scan)
        start = time.monotonic()
        for period in range(1, 84):
            payload = test_period(c.hall.prefix(raw), 83, 30, period)
            c.validate(c.hall.prefix(raw), payload)
            location, h = save_artifact(f'{kind}_{index}_p{period}', payload)
            result = payload['assessment']
            scan['periods'].append({'period': period, 'status': result['status'], 'artifact': location,
                                    'sha256': h, 'matching_calls': result['matching_calls']})
            scan['matching_calls'] += result['matching_calls']
            save()
        scan['status'] = ('ALL_PERIODS_EXCLUDED' if all(p['status'].startswith('EXCLUDED') for p in scan['periods'])
                          else 'UNKNOWN_PERIODS_REMAIN')
        scan['producer_and_literal_check_seconds'] = time.monotonic() - start
        c.union_status(scan['periods'], scan['status'])
        save()
        print(kind, index, scan['status'], 'calls', scan['matching_calls'], flush=True)
    r['status'] = 'FINISHED_PERIODIC_CLOCK_NECESSARY_TEST_AUDIT_PENDING'
    save()
    print('N62 result', c.sha(path), flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
