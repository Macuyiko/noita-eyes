"""N54 source/method calibration BEFORE any canonical source inference."""
import json
import random
from pathlib import Path

import numba
import numpy as np

import check
import engine as e

HERE = Path(__file__).resolve().parent


def main():
    output = e.ROOT / 'results/kalevala_source_preflight.json'
    assert not output.exists(), 'Preserve original preflight'
    assert (np.__version__, numba.__version__) == ('2.5.4', '0.68.1')
    bindings = {
        'results/source_linear_preflight.json': 'b11ac5fc435c4c03f7b749b958a539423ec2a6b838b202c905fddcfe7e3ce8b4',
        'results/source_linear_audit.json': 'e46ff8ffe791ae46a83e507c9553dec3b8e6c90281ee276d21f80c458f6f3d02'
    }
    # Bind the original engine by the already audited N53result, never by a guessed digest.
    original = json.loads((e.ROOT / 'results/source_linear.json').read_text(encoding='utf-8'))
    bindings['experiments/source_linear/engine.py'] = original['hashes']['experiments/source_linear/engine.py']
    bindings['results/source_linear.json'] = '4545a3695d82844bb11a50d8e2471a28be6d012457dcb8575216a6b89842d0f7'
    for path, value in bindings.items():
        assert e.sha(e.ROOT / path) == value
    values, manifest = e.source()
    check.source_check()
    tiny = []
    for i in range(64):
        rng = random.Random(e.seed('tiny', i))
        raw = {'A': [rng.randrange(2) for _ in range(4)], 'B': [rng.randrange(2) for _ in range(4)]}
        text = np.array([rng.randrange(2) for _ in range(12)], dtype=np.int64)
        records = e.constraints(raw)
        positions = np.array([r['source_positions'] for r in records], dtype=np.int64).reshape((-1, 2))
        witness, complete = e.prefilter(text, positions, 8, 2000000)
        assert complete
        altered = text.copy()
        for t in (2, 3, 6, 7):
            altered[t] ^= 1
        assert np.array_equal(e.prefilter(text, positions, 8, 1)[0], e.prefilter(altered, positions, 8, 1)[0])
        tiny.append({'index': i, 'raw': raw, 'source': text.tolist(), 'constraints': records, 'witnesses': witness.tolist()})
    budgets = {}
    for limit in (0, 1, 5):
        result, complete = e.prefilter(text, positions, 8, limit)
        budgets[str(limit)] = [len(result), bool(complete)]
    counts = e.linear.table(values)
    plants = [e.plant(i, values) for i in range(4)]
    assert len({p['key_sha256'] for p in plants}) == 4
    prior = {p['key_sha256'] for p in original['plant_inputs']}
    assert not any(p['key_sha256'] in prior for p in plants)
    directory = e.ROOT / 'results/kalevala_source'
    directory.mkdir(exist_ok=True)
    sources = [HERE / 'PROTOCOL.md', HERE / 'source_manifest.json', HERE / 'discovery.json',
               HERE / 'acquire.py', HERE / 'engine.py', HERE / 'check.py', Path(__file__),
               e.ROOT / 'experiments/overlap_blocks/engine.py',
               e.ROOT / 'experiments/overlap_blocks/check.py',
               e.ROOT / 'experiments/source_linear/audit.py', e.ROOT / 'experiments/source_linear/check.py']
    report = {'schema': 'eyes-kalevala-preflight-v1', 'hashes': {**bindings, **{p.relative_to(e.ROOT).as_posix(): e.sha(p) for p in sources}},
              'tiny': tiny, 'budgets': budgets, 'negative_fixtures': check.fixture_negatives(),
              'source_manifest_sha256': e.sha(HERE / 'source_manifest.json'),
              'calibration': [], 'calibration_gate_passed': None, 'target_fits': 0, 'run_status': 'RUNNING_CALIBRATION'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    for i, p in enumerate(plants):
        labels = sorted({c for row in p['raw'].values() for c in row[:2 * len(row) // 3]})
        entry = {'plant': p, 'prefix_labels': labels, 'fit': None, 'evaluation': None}
        if labels != list(range(83)):
            entry['status'] = 'UNKNOWN_COVERAGE'
        else:
            entry['fit'] = e.fit(p['raw'], values, counts, directory, f'plant_{i}')
            entry['evaluation'] = e.linear.evaluate(p, entry['fit']['selected_offset'], entry['fit']['recovered'])
            entry['status'] = 'FINISHED' if entry['fit']['complete'] else 'UNKNOWN_BUDGET'
        report['calibration'].append(entry)
        save()
        print('Plant', i, entry['status'], 'survivors', None if entry['fit'] is None else entry['fit']['survivors'],
              'true', p['offset'], 'gate', None if entry['evaluation'] is None else entry['evaluation']['gate_passed'], flush=True)
    report['calibration_gate_passed'] = all(e['status'] == 'FINISHED' and e['evaluation']['gate_passed'] for e in report['calibration'])
    report['run_status'] = 'FINISHED_ORIGINAL_CALIBRATION_AUDIT_PENDING'
    save()
    print('Original calibration gate:', report['calibration_gate_passed'])
    print('Independent pre-target verification:', check.preflight_check(report))
    print('Preflight SHA256:', e.sha(output))


if __name__ == '__main__':
    main()
