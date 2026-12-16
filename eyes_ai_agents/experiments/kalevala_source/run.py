"""N54 first canonical source search, only after separately verified admission."""
import json
import random
from pathlib import Path

import numba
import numpy as np

import engine as e

HERE = Path(__file__).resolve().parent


def evaluate(raw, fit, values):
    if fit['selected_offset'] is None:
        return None
    key = fit['recovered']
    q, s = key['q'], key['s']
    inverse = {value: c for c, value in enumerate(s) if value is not None}
    at, decoded, source_text = 0, {}, {}
    correct, unknown, total = 0, 0, 0
    for name, row in raw.items():
        text = values[fit['selected_offset'] + at:fit['selected_offset'] + at + len(row)].tolist()
        source_text[name] = text
        previous, output = 0, []
        for t, current in enumerate(row):
            char = None if q[current] is None or q[previous] is None else inverse.get((q[current] - q[previous]) % 83)
            output.append(char)
            if t >= len(row) * 2 // 3:
                total += 1
                correct += char == text[t]
                unknown += char is None
            previous = current
        decoded[name] = output
        at += len(row)
    return {'decoded': decoded, 'candidate_source_letters': source_text,
            'suffix_correct': correct, 'suffix_total': total, 'suffix_unknown': unknown,
            'meaning_established': False, 'historical_key_established': False}


def main():
    output = e.ROOT / 'results/kalevala_source.json'
    assert not output.exists(), 'Preserve original target/control outcomes'
    assert (np.__version__, numba.__version__) == ('2.5.4', '0.68.1')
    pp = e.ROOT / 'results/kalevala_source_preflight.json'
    ap = e.ROOT / 'results/kalevala_source_preflight_audit.json'
    rp = e.ROOT / 'results/kalevala_source_namespace_resolution.json'
    assert e.sha(ap) == 'b74e69c5719a8e6d391cd349019be56164ad976a2fc860094b783179c4389521'
    assert e.sha(rp) == '1ce24fcef5cdfee6e95b99b754929f6f7dc6e2e11ccfb02f90a2d810525f91c7'
    audit = json.loads(ap.read_text(encoding='utf-8'))
    preflight = json.loads(pp.read_text(encoding='utf-8'))
    assert e.sha(pp) == audit['preflight_sha256']
    assert audit['checks']['calibration_gate_passed'] and preflight['calibration_gate_passed']
    for p, value in preflight['hashes'].items():
        assert e.sha(e.ROOT / p) == value
    values, manifest = e.source()
    counts = e.linear.table(values)
    corpus_path = e.ROOT / 'data/corpus.json'
    assert e.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']
    raw = {name: corpus[name] for name in e.NAMES}
    assert tuple(map(len, raw.values())) == e.LENGTHS and sum(map(len, raw.values())) == 1036
    controls = e.raw_controls(raw)
    directory = e.ROOT / 'results/kalevala_source'
    hashes = {**preflight['hashes'], **{p.relative_to(e.ROOT).as_posix(): e.sha(p) for p in (
        pp, ap, rp, HERE / 'audit.py', HERE / 'audit_resolved.py', HERE / 'AUDIT_NAMESPACE.md', Path(__file__), corpus_path,
        e.ROOT / 'results/conditional_gap.json', e.ROOT / 'results/joint_reserve_language_preflight.json')}}
    report = {'schema': 'eyes-kalevala-source-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'hashes': hashes, 'source_manifest_sha256': e.sha(HERE / 'source_manifest.json'),
              'analysis_symbols_loaded': 1036, 'training_cells': 688, 'suffix_cells': 348,
              'candidate_offsets_per_dataset': len(values) - 1036 + 1, 'budget_per_dataset': 2000000,
              'admission_audit_sha256': e.sha(ap), 'original_audit_failures_preserved': True,
              'cases': [], 'invariances': [], 'target_key': None, 'run_status': 'RUNNING'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    for i, candidate in enumerate([{'raw': raw}] + controls):
        data = candidate['raw']
        label = 'target' if i == 0 else f'control_{i - 1}'
        fit = e.fit(data, values, counts, directory, label)
        evaluation = evaluate(data, fit, values)
        status = 'EXACT_NO_SOURCE_OFFSET' if fit['complete'] and not fit['survivors'] else 'UNKNOWN_OR_CANDIDATE'
        entry = {'label': label, 'status': status, 'fit': fit, 'evaluation': evaluation}
        if i > 0:
            entry['permutations_sha256'] = candidate['permutations_sha256']
        report['cases'].append(entry)
        if i == 0 and fit['recovered'] is not None:
            report['target_key'] = fit['recovered']
        save()
        print(label, status, 'counts', fit['status_counts'], 'linear calls', fit['linear_calls'], flush=True)
    target_positions = [r['source_positions'] for r in report['cases'][0]['fit']['constraints']]
    for i in range(8):
        rng = random.Random(e.seed('rename', i))
        permutation = [0] + rng.sample(range(1, 83), 82)
        renamed = {name: [permutation[c] for c in row] for name, row in raw.items()}
        records = e.constraints(renamed)
        assert [r['source_positions'] for r in records] == target_positions
        positions = np.array(target_positions, dtype=np.int64).reshape((-1, 2))
        witnesses, complete = e.prefilter(values, positions, 1036, 2000000)
        path = directory / f'rename_{i}_witnesses.bin'
        assert not path.exists()
        path.write_bytes(witnesses.astype('<u2').tobytes())
        info = {'index': i, 'permutation': permutation, 'complete': bool(complete), 'offsets_checked': len(witnesses),
                'witnesses_path': path.relative_to(e.ROOT).as_posix(), 'witnesses_sha256': e.sha(path)}
        assert info['witnesses_sha256'] == report['cases'][0]['fit']['witnesses_sha256']
        report['invariances'].append(info)
        save()
    report['dataset_candidate_tests'] = sum(c['fit']['candidates_tested'] for c in report['cases'])
    report['prefilter_invariance_tests'] = sum(c['offsets_checked'] for c in report['invariances'])
    report['target_linear_calls'] = report['cases'][0]['fit']['linear_calls']
    report['control_linear_calls'] = sum(c['fit']['linear_calls'] for c in report['cases'][1:])
    report['run_status'] = 'FINISHED_INDEPENDENT_FULL_AUDIT_PENDING'
    save()
    print('Result SHA256:', e.sha(output))


if __name__ == '__main__':
    main()
