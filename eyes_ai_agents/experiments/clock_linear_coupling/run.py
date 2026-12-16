"""N69 fixed-candidate exact coupling; no N68 refit or actual target equations."""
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
from experiments.clock_linear_coupling import engine as e, inputs as inp, check as c


def integrity():
    corpus = ROOT / 'data/corpus.json'
    assert inp.sha(corpus) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads(corpus.read_text())['full']
    assert tuple(len(raw[name]) for name in inp.NAMES) == inp.LENGTHS


def preflight():
    path = ROOT / 'results/clock_linear_coupling_preflight.json'
    assert not path.exists()
    integrity()
    result = {'linear_fixtures': [], 'clock_fixtures': [], 'negative_fixtures': c.negatives()}
    for i in range(128):
        variables, rows = inp.linear_fixture(i)
        assert (variables, rows) == c.linear_fixture(i)
        answer = e.solve(rows, variables, 5)
        c.validate_linear(rows, answer, variables, 5)
        solutions = [list(x) for x in itertools.product(range(5), repeat=variables)
                     if all(sum(value * x[col] for col, value in row['coeff'].items()) % 5 == row['rhs'] for row in rows)]
        assert (answer['status'] == 'LINEAR_UNSAT') == (not solutions)
        if solutions:
            expanded = sorted({tuple((answer['particular'][col] + sum(t * vector[col] for t, vector in zip(parameters, answer['nullspace']))) % 5
                                      for col in range(variables)) for parameters in itertools.product(range(5), repeat=len(answer['nullspace']))})
            assert expanded == list(map(tuple, solutions))
        result['linear_fixtures'].append({'index': i, 'variables': variables, 'result': answer,
                                           'oracle_count': len(solutions), 'oracle_sha256': e.digest(solutions)})
    for i in range(64):
        raw, plain, cap = inp.clock_fixture(i)
        assert (raw, plain, cap) == c.clock_fixture(i)
        keys = c.clock_oracle(raw, plain, cap)
        assessment = e.analyze(raw, plain, 5, 2, cap)
        c.validate(raw, plain, assessment, 5, 2, cap)
        if keys:
            assert not assessment['status'].startswith('EXCLUDED_')
            for key in keys:
                c.verify_true(assessment, key, raw, plain)
        if assessment['status'].startswith('COMPATIBLE_'):
            assert keys
        result['clock_fixtures'].append({'index': i, 'raw': raw, 'plain': plain, 'cap': cap,
                                          'assessment': assessment, 'oracle_keys': len(keys), 'oracle_sha256': e.digest(keys)})
    _, bindings = inp.cases()
    files = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'check.py', 'run.py')]
    files.append(ROOT / 'data/corpus.json')
    result['hashes'] = bindings | {p.relative_to(ROOT).as_posix(): inp.sha(p) for p in files}
    result['status'] = 'PASS_EXACT_LINEAR_AFFINE_CLOCK_ORACLES_AND_SCOPE_PREFLIGHT'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N69 preflight', inp.sha(path), flush=True)


def main():
    path = ROOT / 'results/clock_linear_coupling.json'
    pre_path = ROOT / 'results/clock_linear_coupling_preflight.json'
    assert not path.exists()
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_EXACT_LINEAR_AFFINE_CLOCK_ORACLES_AND_SCOPE_PREFLIGHT'
    for name, h in pre['hashes'].items():
        assert inp.sha(ROOT / name) == h
    records, _ = inp.cases()
    assert records == c.frozen_cases()
    integrity()
    directory = ROOT / 'results/clock_linear_coupling'
    directory.mkdir(exist_ok=True)
    r = {'schema': 'eyes-fixed-text-clock-coupling-v1', 'status': 'RUNNING_FIXED_CANDIDATE_SYSTEMS',
         'hashes': pre['hashes'] | {'results/clock_linear_coupling_preflight.json': inp.sha(pre_path)},
         'analysis_cells_loaded': 1036, 'actual_target_systems': 0, 'new_language_fits': 0, 'cases': [], 'renamings': [], 'systems': 0}
    def save():
        path.write_text(json.dumps(r, indent=2) + '\n')
    save()
    for record in records:
        start = time.monotonic()
        raw, plain = record['raw'], record['plain']
        pre_raw, pre_plain = inp.prefix(raw), inp.prefix(plain)
        prefix = e.analyze(pre_raw, pre_plain)
        c.validate(pre_raw, pre_plain, prefix, 83, 26, 30)
        predictions = e.predictions(raw, prefix)
        assert predictions == c.predictions(raw, prefix)
        summary = c.summary(predictions, plain)
        extension = None if prefix['status'].startswith('EXCLUDED_') else e.analyze(raw, plain)
        if extension:
            c.validate(raw, plain, extension, 83, 26, 30)
        if record['given_key']:
            c.verify_true(prefix, record['given_key'], pre_raw, pre_plain)
            c.verify_true(extension, record['given_key'], raw, plain)
            assert summary['known_incorrect_against_hypothesis'] == 0
        payload = {'ciphertext_sha256': e.digest(raw), 'hypothesis_sha256': e.digest(plain),
                   'supplied_key_sha256': e.digest(record['given_key']) if record['given_key'] else None,
                   'prefix': prefix, 'suffix_predictions': predictions, 'prediction_summary': summary, 'extension': extension}
        location = directory / f"case_{record['case']}.json.gz"
        assert not location.exists()
        location.write_bytes(gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0))
        entry = {k: record[k] for k in ('case', 'dataset', 'kind', 'restart', 'state')}
        entry.update({'artifact': location.relative_to(ROOT).as_posix(), 'sha256': inp.sha(location),
                      'prefix_status': prefix['status'], 'extension_status': extension['status'] if extension else None,
                      'prediction_summary': summary, 'producer_and_independent_cell_check_seconds': time.monotonic() - start})
        r['cases'].append(entry)
        r['systems'] += 1 + bool(extension)
        save()
        print('Coupling', record['case'], record['kind'], prefix['status'], flush=True)
    first = records[0]
    for i in range(16):
        permutation = random.Random(inp.seed('rename', i)).sample(range(83), 83)
        raw = {name: [permutation[x] for x in row] for name, row in first['raw'].items()}
        q = [0] * 83
        for x in range(83):
            q[permutation[x]] = first['given_key']['q'][x]
        _, rows, _, anchor, _ = c.systems(inp.prefix(raw), inp.prefix(first['plain']), 83, 26)
        vector = c.normalized_truth(first['given_key'] | {'q': q}, anchor, 83)
        assert all(sum(value * vector[col] for col, value in row['coeff'].items()) % 83 == row['rhs'] for row in rows)
        r['renamings'].append({'index': i, 'permutation': permutation, 'raw_sha256': e.digest(raw),
                               'normalized_key_sha256': e.digest(vector), 'prefix_equations_sha256': e.digest(rows)})
    assert r['systems'] <= 400
    r['status'] = 'FINISHED_FIXED_CANDIDATE_COUPLING_AUDIT_PENDING'
    save()
    print('N69 result', inp.sha(path), flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
