"""N47 separately registered richer necessary condition; never rewrites N46."""
import json

import engine
import check
from engine import ROOT, digest, sha, prefix


def main():
    output = ROOT / 'results/orbit_completion.json'
    assert not output.exists(), 'Preserve original N47 outcome'
    pp = ROOT / 'results/orbit_completion_preflight.json'
    preflight = json.loads(pp.read_text())
    for relative, value in preflight['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in engine.source.NAMES) == engine.source.LENGTHS and sum(engine.source.LENGTHS) == 1036
    report = {'schema': 'eyes-orbit-completion-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'training_cells': 688, 'suffix_constraint_calculations': 0,
              'language_fits': 0, 'plaintext_equalities_used': 0, 'target_key': None, 'target_key_sha256': None,
              'hashes': {**check.code_hashes(), str(pp.relative_to(ROOT)).replace('\\', '/'): sha(pp)},
              'dependency': preflight['dependency'], 'capability_gate_passed': preflight['gates']['capability_gate_passed'],
              'target': None, 'controls': [], 'new_tests': 0, 'target_searches': 0,
              'combined_fixed_stride_family_status': 'UNKNOWN', 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    if not report['capability_gate_passed']:
        report['run_status'] = 'finished;failed preflight;no target/control search;independent audit pending'
        save()
        print('N47 preflight failed: no target/control search')
        return
    dep = check.dependency_replay()
    assert dep == report['dependency']
    controls = engine.source.raw_controls(corpus)
    assert [digest(raw) for raw in controls] == preflight['gates']['control_hashes']
    original = json.loads((ROOT / 'results/reserve_stride_classes.json').read_text())
    previous = [original['target']] + original['controls']
    for i, (raw, before) in enumerate(zip([corpus] + controls, previous)):
        screen = engine.screen(prefix(raw))
        for entry, old in zip(screen['entries'], before['stride2']['entries']):
            if 'selected' in entry:
                assert entry['selected'] == old['selected'] and entry['all_patterns_sha256'] == old['all_patterns_sha256']
        combined = 'EXCLUDED_FIXED_STRIDE_FAMILY' if screen['status'] == 'EXCLUDED_CLASS2_PREFIX_MODEL' and dep['other_classes_excluded'] else 'UNKNOWN'
        entry = {'raw_sha256': digest(raw), 'prefix_sha256': digest(prefix(raw)), 'screen': screen,
                 'combined_fixed_stride_family_status': combined}
        if i == 0:
            report['target'] = entry
            report['target_searches'] = 1
            report['combined_fixed_stride_family_status'] = combined
        else:
            report['controls'].append({'index': i - 1, **entry})
        report['new_tests'] += screen['tests']
        save()
        print('Target' if i == 0 else f'Control {i - 1}', screen['status'], 'combined', combined, 'tests', screen['tests'], flush=True)
    assert report['new_tests'] <= 705500000
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
