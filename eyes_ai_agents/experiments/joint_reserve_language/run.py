"""N44 new joint selection/calibration, then target only after every gate."""
import json
import sys
from pathlib import Path

import numpy as np
import scipy
import numba
import llvmlite
import scipy.optimize._lsap as lsap
import numpy._core._multiarray_umath as multiarray

import pipeline
import controls
import check
from inputs import ROOT, NAMES, LENGTHS, source, plant, overlap_check, digest, sha

HERE = Path(__file__).resolve().parent


def main():
    output = ROOT / 'results/joint_reserve_language.json'
    assert not output.exists(), 'Preserve original N44 outcome'
    preflight_path = ROOT / 'results/joint_reserve_language_preflight.json'
    preflight = json.loads(preflight_path.read_text())
    for relative, expected in preflight['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert sha(ROOT / 'results/unknown_top_audit.json') == '30888358cfbdbe67d3596f0d69588b975fd91b5c74bc9acaad87bf4d8add0285'
    assert preflight['gates']['capability_gate_passed'], 'Source/exposure gate forbids full fitting'
    assert (np.__version__, scipy.__version__, numba.__version__) == ('2.5.4', '1.18.1', '0.68.1')
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    language = pipeline.language_model()
    values = source()
    plants = [plant(i, values) for i in range(8)]
    overlaps = overlap_check(plants)
    assert overlaps == preflight['gates']['overlap_check']
    report = {'schema': 'eyes-joint-reserve-language-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'model_sha256': language['model_sha256'],
              'new_key_exposure_check': overlaps, 'hashes': {**check.code_hashes(),
                                                          str(preflight_path.relative_to(ROOT)).replace('\\', '/'): sha(preflight_path)},
              'dependencies': {'numpy': {'version': np.__version__, 'path': multiarray.__file__, 'sha256': sha(multiarray.__file__)},
                               'scipy': {'version': scipy.__version__, 'path': lsap.__file__, 'sha256': sha(lsap.__file__)},
                               'numba': {'version': numba.__version__, 'path': numba.__file__, 'sha256': sha(numba.__file__)},
                               'llvmlite': {'version': llvmlite.__version__, 'path': llvmlite.__file__, 'sha256': sha(llvmlite.__file__)},
                               'python': sys.version},
              'plant_inputs': preflight['gates']['plants'], 'calibration': [], 'calibration_gate_passed': None,
              'raw_control_metadata': preflight['gates']['raw_controls'], 'target': None,
              'calibration_verified_before_target': False, 'calibration_pre_target_audit': None,
              'raw_controls': [], 'conditional_controls': [], 'target_fits': 0,
              'run_status': 'running', 'stats': {'mechanical_fits': 0, 'global_assignments': 0,
                                               'mechanical_restarts': 0, 'tops_visited': 0,
                                               'letter_fits': 0, 'letter_restarts': 0, 'letter_proposals': 0}}
    directory = ROOT / 'results/joint_reserve_language'
    directory.mkdir(exist_ok=True)

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    def artifact(name, payload):
        path = directory / f'{name}.json'
        assert not path.exists(), 'Preserve original per-case artifact'
        path.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
        return {'path': str(path.relative_to(ROOT)).replace('\\', '/'), 'sha256': sha(path)}

    def add_letters(pool_result):
        if pool_result:
            report['stats']['letter_fits'] += pool_result['letter_fits']
            report['stats']['letter_restarts'] += pool_result['restarts']
            report['stats']['letter_proposals'] += pool_result['proposals']

    def add_case(case):
        fit = case['mechanical']
        report['stats']['mechanical_fits'] += 1
        report['stats']['global_assignments'] += fit['global_assignments']
        report['stats']['mechanical_restarts'] += fit['restarts']
        report['stats']['tops_visited'] += fit['visited_tops']
        add_letters(case['letter_pool'])

    save()
    for i, p in enumerate(plants):
        entry = {'index': i, 'status': p['status']}
        seen = sorted({c for row in p.get('raw', {}).values() for c in row})
        if p['status'] != 'AVAILABLE':
            entry.update(p)
        elif seen != list(range(83)):
            entry.update({'status': 'UNKNOWN_COVERAGE', 'full_raw_coverage': seen})
        else:
            case = pipeline.fit_case(p['raw'], language, i)
            diagnosis = pipeline.diagnose(p, case)
            add_case(case)
            payload = {'index': i, 'offset': p['offset'], 'raw_sha256': digest(p['raw']),
                       'plain_sha256': digest(p['plain']), 'key_sha256': digest({'initial': p['initial'], 'selectors': p['selectors']}),
                       'case': case, 'diagnosis': diagnosis}
            entry = {'index': i, 'status': case['status'], 'artifact': artifact(f'plant_{i}', payload), 'diagnosis': diagnosis}
            print('Plant', i, case['status'], 'selected', case['evaluation']['selected_top'] if case['evaluation'] else None,
                  'true', p['initial'][0], 'accuracy', diagnosis.get('training_accuracy'), diagnosis.get('suffix_accuracy'),
                  'gate', diagnosis['full_recovery_gate_passed'], flush=True)
        report['calibration'].append(entry)
        save()
    report['calibration_gate_passed'] = all(e.get('diagnosis', {}).get('full_recovery_gate_passed', False) for e in report['calibration'])
    if not report['calibration_gate_passed']:
        report['run_status'] = 'finished;calibration failed;no target/control fits;independent audit pending'
        save()
        print('Calibration FAILED: no target/control fits', flush=True)
        return
    if not preflight['gates']['raw_control_gate_passed']:
        report['run_status'] = 'finished;UNKNOWN_CONTROL_DEGENERACY;no target/control fits;independent audit pending'
        save()
        return
    # A separate algorithmic implementation audits ALL new full calibrations
    # before any Noita optimization. This is replay, not extra selected fits.
    verified = check.verify_calibration(report, check.letters.rebuild_language())
    assert verified['gate_passed']
    report['calibration_pre_target_audit'] = verified
    report['calibration_verified_before_target'] = True
    save()
    pinned = controls.fixed_mask(corpus)
    raw_controls = [controls.raw_control(corpus, pinned, j)[0] for j in range(16)]
    prepared = pipeline.prepare_case(corpus, 8)
    planned = [controls.conditional_pool(prepared['pool'], j) for j in range(16)] if prepared['pool'] else []
    report['conditional_control_gate_passed'] = bool(planned) and all(info['nondegenerate'] for _, info in planned)
    target = pipeline.finish_case(prepared, language)
    add_case(target)
    report['target'] = {'status': target['status'], 'artifact': artifact('target', {'raw_sha256': digest(corpus), 'case': target})}
    report['target_fits'] = 1
    save()
    print('Target', target['status'], 'candidates', [v['top'] for v in target['pool']], flush=True)
    for j, raw in enumerate(raw_controls):
        case = pipeline.fit_case(raw, language, 9 + j)
        add_case(case)
        report['raw_controls'].append({'index': j, 'status': case['status'],
                                       'artifact': artifact(f'raw_control_{j}', {'raw_sha256': digest(raw), 'case': case})})
        save()
        print('Raw control', j, case['status'], flush=True)
    if report['conditional_control_gate_passed']:
        for j, (pool, info) in enumerate(planned):
            assert pipeline.common_mask(pool) == target['common_supported']
            fitted = pipeline.fit_pool(pool, language, 25 + j)
            evaluated = pipeline.evaluate_pool(pool, fitted, language, target['common_supported'])
            add_letters(fitted)
            payload = {'pool': pool, 'metadata': info, 'letter_pool': fitted, 'evaluation': evaluated,
                       'common_supported': target['common_supported'], 'target_pool_sha256': digest(target['pool'])}
            report['conditional_controls'].append({'index': j, 'status': fitted['status'],
                                               'artifact': artifact(f'conditional_control_{j}', payload)})
            save()
            print('Conditional language control', j, fitted['status'], flush=True)
    stats = report['stats']
    assert stats['mechanical_fits'] <= 25 and stats['global_assignments'] <= 830000
    assert stats['mechanical_restarts'] <= 16600 and stats['tops_visited'] <= 2075
    assert stats['letter_fits'] <= 3403 and stats['letter_restarts'] <= 27224 and stats['letter_proposals'] <= 6806000000
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
