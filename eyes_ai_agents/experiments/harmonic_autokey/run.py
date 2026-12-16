"""N66 capability-only run: complete finite spectral candidates, no target fit."""
import cmath
import gzip
import itertools
import json
import math
import random
import sys
import time
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import linear_sum_assignment, _lsap
from numpy.linalg import _umath_linalg

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.harmonic_autokey import engine as e, inputs as inp, check as c


def libraries():
    modules = (np, scipy, _umath_linalg, _lsap)
    return {'numpy_version': np.__version__, 'scipy_version': scipy.__version__, 'python_version': sys.version,
            'files': [{'module': m.__name__, 'path': str(Path(m.__file__).resolve()), 'sha256': inp.sha(m.__file__)} for m in modules]}


def integrity():
    path = ROOT / 'data/corpus.json'
    assert inp.sha(path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(path.read_text())['full']
    assert [len(corpus[name]) for name in inp.NAMES] == list(inp.LENGTHS)
    assert sum(len(row) for row in corpus.values()) == 1036


def preflight():
    output = ROOT / 'results/harmonic_autokey_preflight.json'
    assert not output.exists()
    integrity()
    assert inp.source() == c.source_values()
    result = {'ideal': [], 'assignment_fixtures': [], 'profile_fixtures': [], 'negative_fixtures': c.negative_tests()}
    for i in range(20):
        fixture = inp.ideal(i)
        fit = e.fit_counts(fixture['counts'])
        c.check_ideal(fixture, fit)
        result['ideal'].append({'fixture': fixture, 'fit': fit})
    for i in range(32):
        m, rng = 2 + i % 6, random.Random(inp.seed('assignment', i))
        points = [cmath.exp(1j * rng.uniform(-math.pi, math.pi)) for _ in range(m)]
        costs = e.cost_matrix(points, m, range(m))
        assert costs.tolist() == c.phase_costs(points, m, list(range(m)))
        rows, cols = linear_sum_assignment(costs)
        optimum = min(sum(int(costs[r, q[r]]) for r in range(m)) for q in itertools.permutations(range(m)))
        assert optimum == c.certify(costs, list(map(int, cols)))['primal']
        result['assignment_fixtures'].append({'index': i, 'costs': costs.tolist(), 'assignment': list(map(int, cols)), 'oracle_minimum': optimum})
    for i in range(16):
        rng, raw = random.Random(inp.seed('profile', i)), {}
        for name, length in (('A', 20), ('B', 21)):
            previous, row = 0, []
            for _ in range(length):
                current = rng.choice([x for x in range(5) if x != previous])
                row.append(current)
                previous = current
            raw[name] = row
        matrix = e.counts(raw, 5)
        assert matrix.tolist() == c.transition_counts(raw, 5)
        products = []
        for q in itertools.permutations(range(5)):
            p = e.profile(matrix, q)
            assert p == c.profile(matrix.tolist(), q)
            assert e.canon(q, 5) == c.normalized(q)
            assert e.profile(matrix, e.canon(q, 5))['product'] == p['product']
            products.append(p['product'])
        changed = {name: row[:2 * len(row) // 3] + [0] * (len(row) - 2 * len(row) // 3) for name, row in raw.items()}
        assert c.transition_counts(c.prefix(raw), 5) == c.transition_counts(c.prefix(changed), 5)
        result['profile_fixtures'].append({'index': i, 'raw': raw, 'oracle_products': products})
    files = [HERE / name for name in ('PROTOCOL.md', 'ENVIRONMENT.md', 'engine.py', 'inputs.py', 'check.py', 'run.py')]
    files += [ROOT / 'data/corpus.json', ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt']
    result['hashes'] = {p.relative_to(ROOT).as_posix(): inp.sha(p) for p in files}
    result['libraries'] = libraries()
    assert result['libraries']['numpy_version'] == '2.5.4' and result['libraries']['scipy_version'] == '1.18.1'
    result['status'] = 'PASS_POPULATION_OPERATOR_ASSIGNMENT_PROFILE_PREFLIGHT_NOT_FINITE_KEY_RECOVERY'
    output.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N66 preflight', inp.sha(output), flush=True)


def main():
    path = ROOT / 'results/harmonic_autokey.json'
    pre_path = ROOT / 'results/harmonic_autokey_preflight.json'
    assert not path.exists()
    pre = json.loads(pre_path.read_text())
    for name, h in pre['hashes'].items():
        assert inp.sha(ROOT / name) == h
    assert libraries() == pre['libraries']
    integrity()
    values = inp.source()
    result = {'status': 'RUNNING_SYNTHETIC_ONLY', 'hashes': pre['hashes'] | {'results/harmonic_autokey_preflight.json': inp.sha(pre_path)},
              'libraries': libraries(), 'analysis_cells_loaded': 1036, 'target_fits': 0, 'language_fits': 0,
              'target_transition_cells': 0, 'tests': [], 'assignment_calls': 0}
    directory = ROOT / 'results/harmonic_autokey'
    directory.mkdir(exist_ok=True)
    def save():
        path.write_text(json.dumps(result, indent=2) + '\n')
    save()
    keys = []
    for control in (False, True):
        for i in range(8):
            fixture = inp.generate(i, values, control)
            assert fixture == c.fixture(i, values, control)
            if not control:
                keys.append(fixture['key_sha256'])
            start = time.monotonic()
            fit = e.fit(fixture['raw'])
            if fit['status'] != 'UNKNOWN_COVERAGE':
                c.validate_fit(c.transition_counts(c.prefix(fixture['raw']), 83), fit)
            diagnostic = c.diagnose(fixture['raw'], fit, fixture['normalized_q'])
            payload = {'fixture': fixture, 'fit': fit, 'diagnostic': diagnostic}
            location = directory / (fixture['kind'] + '_' + str(i) + '.json.gz')
            assert not location.exists()
            location.write_bytes(gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0))
            entry = {'kind': fixture['kind'], 'index': i, 'plain_kind': fixture['plain_kind'],
                     'artifact': location.relative_to(ROOT).as_posix(), 'sha256': inp.sha(location),
                     'status': fit['status'], 'gate': diagnostic['gate'], 'q_matches': diagnostic['q_matches'],
                     'training_support': diagnostic['training_support'], 'suffix_membership': diagnostic['suffix_membership'],
                     'assignment_calls': fit['assignment_calls'], 'producer_and_literal_audit_seconds': time.monotonic() - start}
            result['tests'].append(entry)
            result['assignment_calls'] += fit['assignment_calls']
            save()
            print('Harmonic', fixture['kind'], i, fixture['plain_kind'], fit['status'],
                  'q', diagnostic['q_matches'], 'support', diagnostic['training_support'], 'suffix', diagnostic['suffix_membership'], flush=True)
    assert len(set(keys)) == 8 and result['assignment_calls'] <= 1312
    result['recovery_gate'] = ('PASS_STRUCTURAL_Q_ONLY' if all(x['gate'] for x in result['tests'] if x['kind'] == 'positive') else 'FAILED_RECOVERY_GATE')
    result['status'] = 'FINISHED_SYNTHETIC_SPECTRAL_RECOVERY_AUDIT_PENDING'
    save()
    print('N66 result', result['recovery_gate'], inp.sha(path), flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
