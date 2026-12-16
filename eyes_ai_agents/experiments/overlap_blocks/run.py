"""N52 finite structural calibration followed by separately gated inference."""
import itertools
import json
import random
from pathlib import Path

import engine as e
import check

HERE = Path(__file__).resolve().parent


def write(path, report):
    assert not path.exists(), 'Preserve original outcomes'
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')


def preflight():
    output = e.ROOT / 'results/overlap_blocks_preflight.json'
    assert not output.exists()
    tiny, assignments = [], 0
    for sequence in itertools.product(range(2), repeat=8):
        raw = {'A': list(sequence[:4]), 'B': list(sequence[4:])}
        for k in (2, 3):
            model = e.infer(raw, k)
            seen = model['labels']
            feasible, constant, injective = 0, 0, 0
            for bits in itertools.product(range(2), repeat=2 * k):
                assignments += 1
                dictionary = {c: bits[c * k:(c + 1) * k] for c in range(2)}
                valid = all(dictionary[x][1:] == dictionary[y][:-1] for row in raw.values() for x, y in zip(row, row[1:]))
                if valid:
                    feasible += 1
                    constant += len({v for c in seen for v in dictionary[c]}) == 1
                    injective += len({dictionary[c] for c in seen}) == len(seen)
            assert (constant == feasible) == model['constant_only']
            assert bool(injective) == model['injective_possible']
            tiny.append({'raw': raw, 'k': k, 'model': model, 'feasible_assignments': feasible,
                         'constant_assignments': constant, 'injective_assignments': injective})
    plants = []
    for i in range(12):
        p = e.plant(i)
        model = e.infer(e.prefix(p['raw']), p['k'])
        evaluation = e.evaluate(p, model)
        plants.append({'plant': p, 'model': model, 'evaluation': evaluation})
        print('Plant', i, 'k', p['k'], 'components', model['components'], evaluation, flush=True)
    p = plants[0]['plant']
    invariances = []
    for i in range(16):
        rng = random.Random(e.seed('plant-rename', i))
        perm = rng.sample(range(81), 81)
        raw = {name: [perm[c] for c in row] for name, row in p['raw'].items()}
        invariances.append({'index': i, 'permutation': perm, 'model': e.infer(e.prefix(raw), p['k'])})
    lifts = []
    for i in range(64):
        rng = random.Random(e.seed('theorem', i))
        raw = {'A': [rng.randrange(2) for _ in range(8)], 'B': [rng.randrange(2) for _ in range(9)]}
        models = [e.infer(raw, k) for k in range(2, 7)]
        if models[0]['constant_only']:
            assert all(m['constant_only'] for m in models)
        lifts.append({'index': i, 'raw': raw, 'models': models})
    gate = all(v['evaluation']['gate_passed'] for v in plants)
    report = {'schema': 'eyes-overlap-blocks-preflight-v1',
              'hashes': {p.relative_to(e.ROOT).as_posix(): e.sha(p) for p in (HERE / 'PROTOCOL.md', HERE / 'engine.py', Path(__file__), HERE / 'check.py')},
              'tiny': tiny, 'literal_dictionary_assignments': assignments, 'plants': plants,
              'plant_invariances': invariances, 'all_k_lifts': lifts, 'recovery_gate_passed': gate,
              'negative_fixtures': check.negatives(), 'target_inferences': 0}
    write(output, report)
    print('Preflight gate:', gate, 'assignments:', assignments, flush=True)
    print('Independent pre-target audit:', check.verify_preflight(report), flush=True)


def target():
    output = e.ROOT / 'results/overlap_blocks.json'
    assert not output.exists()
    path = e.ROOT / 'results/overlap_blocks_preflight.json'
    preflight_report = json.loads(path.read_text(encoding='utf-8'))
    audit = check.verify_preflight(preflight_report)
    assert audit['recovery_gate_passed'], 'No target/controls after failed recovery gate'
    corpus_path = e.ROOT / 'data/corpus.json'
    assert e.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads(corpus_path.read_text(encoding='utf-8'))
    raw = {name: data['full'][name] for name in e.NAMES}
    assert tuple(map(len, raw.values())) == e.LENGTHS and sum(map(len, raw.values())) == 1036
    generated = e.controls(raw)
    controls = [{'index': c['index'], 'raw_sha256': c['raw_sha256'], 'permutations_sha256': c['permutations_sha256'],
                 'case': e.target_case(c['raw'])} for c in generated]
    renamings = []
    for i in range(16):
        rng = random.Random(e.seed('target-rename', i))
        perm = rng.sample(range(83), 83)
        changed = {name: [perm[c] for c in row] for name, row in raw.items()}
        renamings.append({'index': i, 'permutation': perm, 'case': e.target_case(changed)})
    report = {'schema': 'eyes-overlap-blocks-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'hashes': {**preflight_report['hashes'],
                  path.relative_to(e.ROOT).as_posix(): e.sha(path), 'data/corpus.json': e.sha(corpus_path),
                  'results/conditional_gap.json': e.sha(e.ROOT / 'results/conditional_gap.json'),
                  'results/joint_reserve_language_preflight.json': e.sha(e.ROOT / 'results/joint_reserve_language_preflight.json')},
              'pre_target_audit': audit, 'target': e.target_case(raw), 'controls': controls,
              'global_invariances': renamings, 'target_key': None, 'language_fits': 0,
              'native_search_calls': 0, 'run_status': 'finished; exact equality implications only; not a solution'}
    write(output, report)
    print('Target:', report['target']['status'], 'components', report['target']['model']['components'], flush=True)
    print('Controls:', [c['case']['status'] for c in controls], flush=True)


if __name__ == '__main__':
    import sys
    assert len(sys.argv) == 2 and sys.argv[1] in {'preflight', 'target'}
    {'preflight': preflight, 'target': target}[sys.argv[1]]()
