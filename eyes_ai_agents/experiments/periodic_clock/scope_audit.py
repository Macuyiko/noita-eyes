"""N62 fixed-model scope guard, separate from the parameterized proof checker.

Added by pre-outcome code review: literal certificate validity relative to a
payload's n/L must ALSO bind those values to the preregistered n83/L30 family.
No original producer/checker or result is edited by this additional audit.
"""
import copy
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PERIODS = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
           59, 61, 67, 71, 73, 79, 81, 82, 83, 1, 4, 8, 16, 32, 64, 80]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bound(assessment, n, cap):
    assert assessment['n'] == n and assessment['cap'] == cap
    assert assessment['matching_limit'] == 4000 and assessment['matching_calls'] <= 4000


def main():
    path = ROOT / 'results/periodic_clock.json'
    result = json.loads(path.read_text())
    for p, h in result['hashes'].items():
        assert sha(ROOT / p) == h
    assert result['status'] == 'FINISHED_PERIODIC_CLOCK_NECESSARY_TEST_AUDIT_PENDING'
    pre = json.loads((ROOT / 'results/periodic_clock_preflight.json').read_text())
    for i, fixture in enumerate(pre['tiny']):
        expected_cap, expected_period = (2, 1) if i == 0 else (1 + i % 2, 1 + i % 5)
        assert fixture['cap'] == expected_cap and fixture['period'] == expected_period
        assert fixture['payload']['period'] == expected_period
        bound(fixture['payload']['assessment'], 5, expected_cap)
    assert len(result['positives']) == 32 and [x['period'] for x in result['positives']] == PERIODS
    files = 0
    for i, item in enumerate(result['positives']):
        artifact = ROOT / item['artifact']
        assert sha(artifact) == item['sha256']
        payload = json.loads(gzip.decompress(artifact.read_bytes()))
        assert payload['fixture']['index'] == i and payload['fixture']['period'] == PERIODS[i]
        assert payload['test']['period'] == PERIODS[i]
        bound(payload['test']['assessment'], 83, 30)
        files += 1
    assert [(x['kind'], x['index']) for x in result['scans']] == [('target', 0)] + [('control', i) for i in range(16)]
    for scan in result['scans']:
        assert [x['period'] for x in scan['periods']] == list(range(1, 84))
        for item in scan['periods']:
            artifact = ROOT / item['artifact']
            assert sha(artifact) == item['sha256']
            payload = json.loads(gzip.decompress(artifact.read_bytes()))
            assert payload['period'] == item['period']
            bound(payload['assessment'], 83, 30)
            files += 1
    assert result['analysis_cells_loaded'] == 1036 and result['constraint_cells'] == 688
    assert result['suffix_cells_not_constrained'] == 348
    negatives = []
    for name, field, value in (('wrong_fixed_cap', 'cap', 29), ('wrong_wheel_size', 'n', 82),
                               ('wrong_call_budget', 'matching_limit', 4001)):
        bad = {'n': 83, 'cap': 30, 'matching_limit': 4000, 'matching_calls': 0}
        bad[field] = value
        try:
            bound(bad, 83, 30)
        except AssertionError:
            negatives.append(name)
        else:
            raise AssertionError(name + ' passed fixed-model scope')
    output = ROOT / 'results/periodic_clock_scope_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_FIXED_MODEL_SCOPE_GUARD', 'result_sha256': sha(path),
             'checker_sha256': sha(__file__), 'full_size_artifacts': files,
             'tiny_scopes': 64, 'fixed_n': 83, 'fixed_cap': 30, 'matching_limit_per_period': 4000,
             'negative_fixtures': negatives,
             'scope': 'Additional fixed-model binding, not a replacement for the parameterized original-coordinate certificate auditor and not a recovered solution.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS independent fixed-model scope guard', sha(output))


if __name__ == '__main__':
    main()
