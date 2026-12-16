"""N46 whole four-class policy, guarded by frozen recovery/preflight gates."""
import json

import engine
import check
from engine import ROOT, digest, sha, prefix


def main():
    output = ROOT / 'results/reserve_stride_classes.json'
    assert not output.exists(), 'Preserve original N46 outcome'
    preflight_path = ROOT / 'results/reserve_stride_classes_preflight.json'
    preflight = json.loads(preflight_path.read_text())
    for relative, value in preflight['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[name]) for name in engine.NAMES) == engine.LENGTHS and sum(engine.LENGTHS) == 1036
    report = {'schema': 'eyes-reserve-stride-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'training_cells': 688, 'suffix_constraint_calculations': 0,
              'language_fits': 0, 'plaintext_equalities_used': 0, 'target_key': None, 'target_key_sha256': None,
              'classes': engine.classes(), 'hashes': {**check.code_hashes(),
              str(preflight_path.relative_to(ROOT)).replace('\\', '/'): sha(preflight_path)},
              'capability_gate_passed': preflight['gates']['capability_gate_passed'], 'dependency': None,
              'target': None, 'controls': [], 'new_tests': 0, 'target_searches': 0, 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    if not report['capability_gate_passed']:
        report['run_status'] = 'finished;failed preflight;no target/control search;independent audit pending'
        save()
        print('N46 failed preflight: no target/control search')
        return
    report['dependency'] = check.dependency_replay()
    save()
    controls = engine.raw_controls(corpus)
    assert [digest(raw) for raw in controls] == preflight['gates']['raw_control_hashes']
    for i, raw in enumerate([corpus] + controls):
        train = prefix(raw)
        certs = [engine.coverage(train, s) for s in (0, 41)]
        screen = engine.screen(train)
        statuses = {'0': certs[0]['status'], '1': report['dependency']['statuses'][i],
                    '2': screen['status'], '41': certs[1]['status']}
        unknown = [int(k) for k, v in statuses.items() if not v.startswith('EXCLUDED_')]
        entry = {'raw_sha256': digest(raw), 'prefix_sha256': digest(train), 'coverage': certs,
                 'stride2': screen, 'class_statuses': statuses, 'unknown_classes': unknown,
                 'status': 'UNKNOWN_FIXED_STRIDE_FAMILY' if unknown else 'EXCLUDED_FIXED_STRIDE_FAMILY'}
        if i == 0:
            report['target'] = entry
            report['target_searches'] = 1
        else:
            report['controls'].append({'index': i - 1, **entry})
        report['new_tests'] += screen['tests']
        save()
        print('Target' if i == 0 else f'Control {i - 1}', entry['status'], 'unknown classes', unknown,
              'new tests', screen['tests'], flush=True)
    assert report['new_tests'] <= 705500000
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
