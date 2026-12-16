"""N50 frozen exact-key calibration, then target only if ALL original gates pass."""
import json

import encoding as enc
import inputs
import process
import check
from encoding import ROOT, digest, sha, prefix


def evaluate(raw, key):
    frozen = digest(key)
    can = enc.base.canonical(key)
    support, codes = enc.base.physical_support(raw, can['initial'], can['R'])
    errors, hits, total = 0, 0, 0
    for row in codes.values():
        cut = 2 * len(row) // 3
        errors += sum(h not in can['selectors'] for h in row[:cut])
        hits += sum(h in can['selectors'] for h in row[cut:])
        total += len(row) - cut
    return {'frozen_before_suffix_key_sha256': frozen, 'prefix_errors': errors, 'suffix_hits': hits,
            'suffix_total': total, 'suffix_membership': hits / total, 'full_selector_sequence': codes,
            'full_used_selector_support': support, 'active_selector_support': can['selectors']}


def fit(raw, name):
    r = process.run({'kind': 'joint', 'raw': prefix(raw), 'n': 83, 'cap': 26}, name, 120)
    result = {'raw_sha256': digest(raw), 'prefix_sha256': digest(prefix(raw)), 'worker': r,
              'status': r['status'], 'key': None, 'key_sha256': None, 'evaluation': None}
    if r['status'] == 'SAT':
        ctx = enc.build(prefix(raw), 83, 26)
        key, value = enc.extract(ctx, r['worker']['model'])
        assert enc.stream(ctx, value)['violated_clauses'] == 0
        assert key == check.validate_model(prefix(raw), 83, 26, r['worker']['model'], r['worker']['cnf'])
        result.update({'key': key, 'key_sha256': digest(key), 'evaluation': evaluate(raw, key)})
    return result


def main():
    output = ROOT / 'results/reserve_permutation_search.json'
    assert not output.exists(), 'Preserve original N50 outcome'
    pp = ROOT / 'results/reserve_permutation_search_preflight.json'
    preflight = json.loads(pp.read_text())
    for relative, value in preflight['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[n]) for n in inputs.NAMES) == inputs.LENGTHS and sum(inputs.LENGTHS) == 1036
    assert sum(map(len, prefix(corpus).values())) == 688
    report = {'schema': 'eyes-reserve-permutation-search-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'training_cells': 688, 'suffix_cells': 348, 'letter_fits': 0,
              'prerequisite': check.prerequisite(), 'hashes': {**check.code_hashes(),
              str(pp.relative_to(ROOT)).replace('\\', '/'): sha(pp)}, 'preflight_gate_passed': preflight['preflight_gate_passed'],
              'key_exposure': [], 'plant_inputs': [], 'calibration': [], 'calibration_gate_passed': None,
              'calibration_verified_before_target': False, 'target': None, 'controls': [], 'target_fits': 0,
              'full_worker_jobs': 0, 'requested_worker_seconds': 0, 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    if not report['preflight_gate_passed']:
        report['run_status'] = 'finished;preflight failed;no full calibration/target/control fits;independent audit pending'
        save()
        return
    plants = [inputs.plant(i) for i in range(8)]
    assert plants == [check.plant(i) for i in range(8)]
    report['key_exposure'] = check.exposure_records(plants)
    save()
    # Every key is generated/exposure-checked and all true formulas validated
    # BEFORE the first native full-size solve. Truth is never in worker jobs.
    for i, p in enumerate(plants):
        meta = {'index': i, 'plant_sha256': digest(p)}
        if p['status'] == 'AVAILABLE':
            true = enc.base.conjugate(p['initial'], p['R'], p['selectors'])
            ctx = enc.build(prefix(p['raw']), 83, 26)
            profile = enc.stream(ctx, enc.assignment(ctx, true))
            assert profile['violated_clauses'] == 0
            assert profile == check.cnf_summary(check.context(prefix(p['raw']), 83, 26), check.assignment(check.context(prefix(p['raw']), 83, 26), true))
            meta.update({'true_key_sha256': digest(true), 'true_assignment_cnf': profile,
                         'prefix_raw_coverage': len({c for row in prefix(p['raw']).values() for c in row})})
        report['plant_inputs'].append(meta)
        save()
    for i, (p, exposure, meta) in enumerate(zip(plants, report['key_exposure'], report['plant_inputs'])):
        entry = {'index': i, 'fit': None}
        if p['status'] != 'AVAILABLE':
            entry['status'] = p['status']
        elif exposure['status'] != 'UNEXPOSED_CHECKED_FORMATS':
            entry['status'] = exposure['status']
        elif meta['prefix_raw_coverage'] != 83:
            entry['status'] = 'UNKNOWN_COVERAGE'
        else:
            fitted = fit(p['raw'], f'plant_{i}')
            report['full_worker_jobs'] += 1
            report['requested_worker_seconds'] += 120
            diagnosis = check.diagnose(p, fitted['key'], fitted['evaluation']) if fitted['key'] is not None else {'full_recovery_gate_passed': False}
            entry.update({'fit': fitted, 'status': fitted['status'], 'diagnosis': diagnosis})
        report['calibration'].append(entry)
        save()
        print('N50 plant', i, entry['status'], 'gate', entry.get('diagnosis', {}).get('full_recovery_gate_passed', False), flush=True)
    report['calibration_gate_passed'] = all(e.get('diagnosis', {}).get('full_recovery_gate_passed', False) for e in report['calibration'])
    save()
    if not report['calibration_gate_passed']:
        report['run_status'] = 'finished;calibration failed;no target/control fits;independent audit pending'
        save()
        print('N50 recovery gate FAILED: no target/control fits', flush=True)
        return
    assert check.verify_calibration(report)
    report['calibration_verified_before_target'] = True
    save()
    controls = enc.base.raw_controls(corpus)
    assert [digest(raw) for raw in controls] == preflight['control_hashes']
    for i, raw in enumerate([corpus] + controls):
        fitted = fit(raw, 'target' if i == 0 else f'control_{i - 1}')
        report['full_worker_jobs'] += 1
        report['requested_worker_seconds'] += 120
        if i == 0:
            report['target'], report['target_fits'] = fitted, 1
        else:
            report['controls'].append({'index': i - 1, 'fit': fitted})
        save()
    assert report['full_worker_jobs'] <= 25 and report['requested_worker_seconds'] <= 3000
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
