"""N66 supplemental binary/input/summary scope binding, no fitting or eigensolver."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def main():
    path = ROOT / 'results/harmonic_autokey.json'
    r = json.loads(path.read_text())
    assert r['status'] == 'FINISHED_SYNTHETIC_SPECTRAL_RECOVERY_AUDIT_PENDING'
    pre = json.loads((ROOT / 'results/harmonic_autokey_preflight.json').read_text())
    assert pre['status'] == 'PASS_POPULATION_OPERATOR_ASSIGNMENT_PROFILE_PREFLIGHT_NOT_FINITE_KEY_RECOVERY'
    for name, h in r['hashes'].items():
        assert sha(ROOT / name) == h
    assert r['libraries'] == pre['libraries']
    assert r['libraries']['numpy_version'] == '2.5.4' and r['libraries']['scipy_version'] == '1.18.1'
    for binary in r['libraries']['files']:
        assert sha(binary['path']) == binary['sha256']
    assert len(r['tests']) == 16
    prefix_hashes, calls = [], 0
    for item in r['tests']:
        artifact = ROOT / item['artifact']
        assert sha(artifact) == item['sha256']
        payload = json.loads(gzip.decompress(artifact.read_bytes()))
        fixture, fit, diagnostic = payload['fixture'], payload['fit'], payload['diagnostic']
        assert (item['kind'], item['index'], item['plain_kind']) == (fixture['kind'], fixture['index'], fixture['plain_kind'])
        assert item['status'] == fit['status'] and item['assignment_calls'] == fit['assignment_calls']
        for key in ('gate', 'q_matches', 'training_support', 'suffix_membership'):
            assert item[key] == diagnostic[key]
        raw = fixture['raw']
        prefix = {name: row[:2 * len(row) // 3] for name, row in raw.items()}
        assert sum(map(len, prefix.values())) == 688 and sum(map(len, raw.values())) == 1036
        counts_hash = digest(fit['counts']) if 'counts' in fit else None
        if 'counts' in fit:
            assert fit['n'] == 83 and len(fit['records']) == 83
            assert sum(map(sum, fit['counts'])) == 688
            assert fit['eigensystem_calls'] == 1 and fit['assignment_calls'] <= 82
        prefix_hashes.append({'kind': item['kind'], 'index': item['index'],
                              'raw_prefix_sha256': digest(prefix), 'fitter_count_matrix_sha256': counts_hash})
        calls += fit['assignment_calls']
    assert calls == r['assignment_calls'] <= 1312
    assert r['analysis_cells_loaded'] == 1036 and r['target_transition_cells'] == r['target_fits'] == r['language_fits'] == 0
    output = ROOT / 'results/harmonic_autokey_runtime_audit.json'
    assert not output.exists()
    value = {'status': 'PASS_BINARY_PREFIX_INPUT_AND_SUMMARY_SCOPE_GUARD', 'result_sha256': sha(path),
             'checker_sha256': sha(__file__), 'binary_files': r['libraries']['files'], 'prefix_input_hashes': prefix_hashes,
             'assignment_calls': calls, 'scope': 'Supplemental library/input/entry-summary binding, not a replacement for eigenpair, integer-dual, key and source replay checks or proof of no possible side channel.'}
    output.write_text(json.dumps(value, indent=2) + '\n')
    print('PASS N66 runtime/input scope guard', sha(output))


if __name__ == '__main__':
    main()
