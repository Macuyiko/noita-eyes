"""N48 frozen H/f screen on canonical target and unchanged raw controls."""
import json

import engine
import check
from engine import ROOT, digest, sha, prefix


def main():
    output = ROOT / 'results/static_reserve_point.json'
    assert not output.exists(), 'Preserve original N48 outcome'
    pp = ROOT / 'results/static_reserve_point_preflight.json'
    preflight = json.loads(pp.read_text())
    for relative, value in preflight['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    dependencies = check.dependency_bindings()
    assert dependencies == preflight['dependencies']
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in engine.NAMES) == engine.LENGTHS and sum(engine.LENGTHS) == 1036
    report = {'schema': 'eyes-static-reserve-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'training_cells': 688, 'suffix_constraint_calculations': 0,
              'language_fits': 0, 'plaintext_equalities_used': 0, 'target_key': None, 'target_key_sha256': None,
              'hashes': {**check.code_hashes(), str(pp.relative_to(ROOT)).replace('\\', '/'): sha(pp)},
              'dependencies': dependencies, 'capability_gate_passed': preflight['gates']['capability_gate_passed'],
              'target': None, 'controls': [], 'target_searches': 0, 'run_status': 'running',
              'stats': {'tops': 0, 'groups': 0, 'tests': 0, 'sat_groups': 0, 'unsat_groups': 0,
                        'budget_unknown_groups': 0, 'direct_top_rejections': 0}}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    def artifact(name, payload):
        path = ROOT / f'results/static_reserve_point/{name}.json'
        assert not path.exists(), 'Preserve original N48 case'
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(payload, separators=(',', ':')) + '\n', encoding='utf-8')
        return {'path': str(path.relative_to(ROOT)).replace('\\', '/'), 'sha256': sha(path)}

    save()
    if not report['capability_gate_passed']:
        report['run_status'] = 'finished;failed preflight;no target/control search;independent audit pending'
        save()
        print('N48 preflight failed; no target/control searches')
        return
    controls = engine.raw_controls(corpus)
    assert [digest(raw) for raw in controls] == preflight['gates']['control_hashes']
    for i, raw in enumerate([corpus] + controls):
        train = prefix(raw)
        assert len({c for row in train.values() for c in row}) == 83
        screen = engine.screen(train)
        for e in screen['entries']:
            if 'groups' in e:
                assert e['all_tokens_observed'] and len(e['groups']) <= 9
                assert all(g['cyclic_cap'] == 25 for g in e['groups'])
        stats = check.case_stats(screen)
        for k, value in stats.items():
            report['stats'][k] += value
        payload = {'raw_sha256': digest(raw), 'prefix_sha256': digest(train), 'screen': screen}
        name = 'target' if i == 0 else f'control_{i - 1}'
        entry = {'artifact': artifact(name, payload), 'status': screen['status'], 'stats': stats}
        if i == 0:
            report['target'] = entry
            report['target_searches'] = 1
        else:
            report['controls'].append({'index': i - 1, **entry})
        save()
        print(name, screen['status'], stats, flush=True)
    assert report['stats']['tests'] <= 6349500000
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
