"""N50 post-run audit with explicit hash-identical missing-path resolution.

Never changes frozen source/results or invokes a solver. Original audit failed
on a cleaned uv launcher path; semantic/process checks remain the original ones.
"""
import json
import sys
from pathlib import Path

import pysat
import pysolvers

import check as frozen

ROOT = Path(__file__).resolve().parents[2]


def main():
    path = ROOT / 'results/reserve_permutation_search.json'
    output = ROOT / 'results/reserve_permutation_search_portable_audit.json'
    assert not output.exists(), 'Preserve original portable audit'
    assert pysat.__version__ == '1.9.dev17'
    assert frozen.sha(path) == '291863716af43edeb064a28ff03e2d9875cd0aa67f509f6557584df04feec29e'
    pp = ROOT / 'results/reserve_permutation_search_preflight.json'
    assert frozen.sha(pp) == 'dc0b44f14ac9381a977a04016b635cc8e39e9b506e7e9d90eabf3e7235d52369'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-reserve-permutation-search-v1' and report['run_status'].startswith('finished;')
    for relative, value in report['hashes'].items():
        assert frozen.sha(ROOT / relative) == value, relative
    original_checker = ROOT / 'experiments/reserve_permutation_search/check.py'
    assert frozen.sha(original_checker) == report['hashes']['experiments/reserve_permutation_search/check.py']
    original_dependencies = frozen.dependencies
    replacements = {}

    def dependencies(info):
        adjusted = dict(info)
        options = (
            ('executable', 'executable_sha256', [sys.executable, getattr(sys, '_base_executable', sys.executable)]),
            ('pysat_path', 'pysat_sha256', [pysat.__file__]),
            ('native_path', 'native_sha256', [pysolvers.__file__]),
        )
        for field, hash_field, candidates in options:
            original, expected = Path(info[field]), info[hash_field]
            if original.exists():
                assert frozen.sha(original) == expected, str(original)
                continue
            replacement = next((Path(p) for p in candidates if p and Path(p).is_file() and frozen.sha(p) == expected), None)
            assert replacement is not None, f'No byte-identical replacement for missing {original} ({expected})'
            adjusted[field] = str(replacement)
            replacements[(str(original), expected)] = {
                'field': field, 'original_path': str(original), 'original_path_missing': True,
                'recorded_original_sha256': expected, 'replacement_path': str(replacement),
                'replacement_sha256': frozen.sha(replacement), 'resolution': 'EXACT_BYTE_HASH_MATCH_ONLY',
            }
        original_dependencies(adjusted)

    frozen.dependencies = dependencies
    assert report['prerequisite'] == frozen.prerequisite()
    preflight = json.loads(pp.read_text())
    gates = frozen.audit_preflight(preflight)
    assert report['preflight_gate_passed'] == preflight['preflight_gate_passed']
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_cells'] == 688 and report['suffix_cells'] == 348
    assert report['letter_fits'] == 0 and report['preflight_gate_passed'] is True
    calibrated = frozen.verify_calibration(report)
    assert calibrated is False and report['calibration_gate_passed'] is False
    assert report['target'] is None and report['controls'] == [] and report['target_fits'] == 0
    assert not report['calibration_verified_before_target']
    jobs = [e['fit']['worker'] for e in report['calibration'] if e.get('fit') is not None]
    assert report['full_worker_jobs'] == len(jobs) == 7
    assert report['requested_worker_seconds'] == 120 * len(jobs) == 840
    assert all(r['status'] == 'UNKNOWN_TIMEOUT' for r in jobs)
    assert report['calibration'][2]['status'] == 'UNKNOWN_COVERAGE'
    assert report['plant_inputs'][2]['prefix_raw_coverage'] == 82
    audit = {
        'schema': 'eyes-reserve-permutation-search-portable-audit-v1',
        'report_sha256': frozen.sha(path), 'preflight_sha256': frozen.sha(pp),
        'portable_checker_sha256': frozen.sha(Path(__file__)), 'frozen_checker_sha256': frozen.sha(original_checker),
        'portability_note_sha256': frozen.sha(Path(__file__).with_name('AUDIT_PORTABILITY.md')),
        'original_audit_status': 'EXIT1_MISSING_TEMPORARY_UV_INTERPRETER_PATH',
        'original_audit_report_created': (ROOT / 'results/reserve_permutation_search_audit.json').exists(),
        'dependency_path_replacements': list(replacements.values()), 'preflight': gates,
        'calibration_gate_passed': calibrated, 'calibration_statuses': [e['status'] for e in report['calibration']],
        'full_worker_jobs': len(jobs), 'requested_worker_seconds': 840,
        'target_fits': 0, 'control_fits': 0, 'native_solve_calls_by_this_audit': 0,
        'scope': 'Original semantic/process checks with explicit byte-identical missing-file resolution; no recovery/Noita exclusion/plaintext.',
        'limitation': 'Original ephemeral interpreter paths remain missing; exact matching content is rechecked at replacement paths, not historical execution authentication.',
    }
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N50 portable independent semantic/process/admission audit; original missing paths retained explicitly')
    print('Exact-hash dependency replacements:', len(replacements))
    print('Audit SHA256:', frozen.sha(output))


if __name__ == '__main__':
    main()
