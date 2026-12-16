"""N55 original eight full capability fits; absolutely no Noita inference."""
import json
import random
import sys
import time
from pathlib import Path

import numba
import numba._dispatcher as dispatcher
import numpy as np
import numpy._core._multiarray_umath as multiarray

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.linear_language_beam import engine as e
from experiments.linear_language_beam import check
from experiments.homophonic_language import language
from experiments.source_linear import engine as source_resource

HERE = Path(__file__).resolve().parent


def plant(i, values):
    rng = random.Random(e.seed('plant', i))
    q = [0, 1] + rng.sample(range(2, 83), 81)
    increments = rng.sample(range(1, 83), 26)
    offset = rng.randrange(len(values) - 1036 + 1)
    text = values[offset:offset + 1036].tolist()
    raw, plain, at = {}, {}, 0
    inverse = {v: c for c, v in enumerate(q)}
    for name, n in zip(e.NAMES, e.LENGTHS):
        plain[name] = text[at:at + n]
        coordinate, row = 0, []
        for c in plain[name]:
            coordinate = (coordinate + increments[c]) % 83
            row.append(inverse[coordinate])
        raw[name] = row
        at += n
    return {'index': i, 'q': q, 's': increments, 'offset': offset, 'raw': raw, 'plain': plain,
            'key_sha256': e.digest({'q': q, 's': increments}), 'raw_sha256': e.digest(raw), 'plain_sha256': e.digest(plain)}


def diagnostic(p, events, result, unigram, quad):
    depth, parents, letters, widths = int(result[1]), result[6], result[7], result[9]
    truth = [p['plain'][e.NAMES[int(event[0])]][int(event[1])] for event in events]
    index, first_drop = 0, None
    for d in range(depth):
        matches = [rank for rank in range(int(widths[d + 1])) if parents[d, rank] == index and letters[d, rank] == truth[d]]
        if not matches:
            first_drop = d + 1
            break
        assert len(matches) == 1
        index = matches[0]
    # A genuine true-key prefix must not be killed by a sound necessary filter.
    assert result[0] != 1 or first_drop is not None, 'True prefix retained immediately before impossible empty beam'
    return {'post_selection_only': True, 'first_true_prefix_drop_depth': first_drop,
            'true_prefix_score_at_reached_depth': check.scalar_score(events[:depth], truth[:depth], unigram, quad),
            'no_refit_or_truth_branch_rescue': True}


def evaluate(p, key, guessed):
    q, s = key['q'], key['s']
    reverse = {value: c for c, value in enumerate(s) if value is not None}
    decoded, training_correct, suffix_correct, training_unknown, suffix_unknown, mechanical_errors = {}, 0, 0, 0, 0, 0
    at = 0
    for name, row in p['raw'].items():
        previous, output = 0, []
        cut = len(row) * 2 // 3
        for t, current in enumerate(row):
            letter = None if q[current] is None or q[previous] is None else reverse.get((q[current] - q[previous]) % 83)
            output.append(letter)
            if t < cut:
                training_correct += letter == p['plain'][name][t]
                training_unknown += letter is None
                mechanical_errors += letter != guessed[at + t]
            else:
                suffix_correct += letter == p['plain'][name][t]
                suffix_unknown += letter is None
            previous = current
        at += cut
        decoded[name] = output
    used = {c for row in p['plain'].values() for c in row[:len(row) * 2 // 3]}
    q_exact = q == p['q']
    s_exact = all(s[c] == p['s'][c] for c in used)
    gate = q_exact and s_exact and mechanical_errors == 0 and training_correct >= 0.9 * 688 and suffix_correct >= 0.9 * 348
    return {'q_exact': q_exact, 'prefix_s_exact': s_exact, 'training_correct': training_correct, 'training_total': 688,
            'suffix_correct': suffix_correct, 'suffix_total': 348, 'training_unknown': training_unknown,
            'suffix_unknown': suffix_unknown, 'mechanical_training_errors': mechanical_errors,
            'decoded': decoded, 'gate_passed': gate}


def main():
    output = ROOT / 'results/linear_language_beam.json'
    assert not output.exists(), 'Preserve original capability outcome'
    assert (np.__version__, numba.__version__) == ('2.5.4', '0.68.1')
    pp = ROOT / 'results/linear_language_beam_preflight.json'
    ap = ROOT / 'results/linear_language_beam_preflight_audit.json'
    assert e.sha(pp) == '3c8c128f6b87e43396c03419e8df4687499b329d639d1758caf826e89de1d3d7'
    assert e.sha(ap) == 'cd07e764ea2a6b0101b4f41ac1ebb2dfd852f399b2777f97bf1544ca6627b3a0'
    preflight = json.loads(pp.read_text(encoding='utf-8'))
    admission = check.verify_preflight(preflight)
    model = language.build_model('en_letters')
    assert language.file_hash(language.HERE / 'resources/en.txt') == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    assert model['normalized_sha256'] == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    unigram, quad = np.log(model['unigrams']), model['quad_scores']
    values, source = source_resource.source('frankenstein')
    corpus_path = ROOT / 'data/corpus.json'
    assert e.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']
    assert tuple(len(corpus[n]) for n in e.NAMES) == e.LENGTHS and sum(map(len, corpus.values())) == 1036
    plants = [plant(i, values) for i in range(8)]
    previous = json.loads((ROOT / 'results/source_linear.json').read_text(encoding='utf-8'))['plant_inputs']
    previous += [e['plant'] for e in json.loads((ROOT / 'results/kalevala_source_preflight.json').read_text(encoding='utf-8'))['calibration']]
    exposed = {p['key_sha256'] for p in previous}
    assert len({p['key_sha256'] for p in plants}) == 8 and not any(p['key_sha256'] in exposed for p in plants)
    directory = ROOT / 'results/linear_language_beam'
    directory.mkdir(exist_ok=True)
    model_path = directory / 'language.npz'
    assert not model_path.exists()
    np.savez_compressed(model_path, log_unigram=unigram, quad=quad)
    source_files = [HERE / 'PROTOCOL.md', HERE / 'engine.py', HERE / 'check.py', Path(__file__), pp, ap, corpus_path,
                    ROOT / 'experiments/homophonic_language/language.py', ROOT / source['path'],
                    ROOT / 'experiments/homophonic_language/resources/en.txt', ROOT / 'experiments/source_linear/engine.py',
                    ROOT / 'experiments/source_linear/check.py', ROOT / 'results/source_linear.json', ROOT / 'results/kalevala_source_preflight.json']
    report = {'schema': 'eyes-linear-language-beam-v1', 'hashes': {p.relative_to(ROOT).as_posix(): e.sha(p) for p in source_files},
              'preflight_admission': admission, 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded_for_integrity_only': 1036, 'training_cells': 688, 'suffix_cells': 348,
              'language_model_sha256': model['model_sha256'], 'language_train_chars': model['train_chars'],
              'language_arrays_path': model_path.relative_to(ROOT).as_posix(), 'language_arrays_sha256': e.sha(model_path),
              'source': source, 'plant_inputs': plants, 'calibration': [], 'full_gate_passed': None,
              'beam_width': 256, 'extension_budget_per_plant': 4600000,
              'target_fits': 0, 'real_control_fits': 0, 'finite_source_candidates_searched': 0,
              'dependencies': {'python': {'version': sys.version, 'path': sys.executable, 'sha256': e.sha(sys.executable)},
                               'numpy': {'version': np.__version__, 'binary': multiarray.__file__, 'sha256': e.sha(multiarray.__file__)},
                               'numba': {'version': numba.__version__, 'binary': dispatcher.__file__, 'sha256': e.sha(dispatcher.__file__)}},
              'run_status': 'RUNNING_CAPABILITY_ONLY'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    # Full-kernel compile warmup on ONE synthetic tiny call, no full plant/source input.
    e.beam(np.array([[0, 0, 0, 1]], dtype=np.int64), 1, 5, np.log(np.array([0.4, 0.6])), np.log(np.array([0.3, 0.7] * 8)), 2, 0)
    for i, p in enumerate(plants):
        labels = sorted({c for row in p['raw'].values() for c in row[:len(row) * 2 // 3]})
        entry = {'index': i, 'prefix_labels': labels, 'fit': None}
        if labels != list(range(83)):
            entry['status'] = 'UNKNOWN_COVERAGE'
            report['calibration'].append(entry)
            save()
            print('Plant', i, 'UNKNOWN_COVERAGE', len(labels), flush=True)
            continue
        events = e.schedule(p['raw'])
        assert len(events) == 688
        # IMPORTANT: no true q/s/plaintext/source array/offset is passed to this kernel.
        started = time.monotonic()
        result = e.beam(events, 9, 83, unigram, quad, 256, 4600000)
        elapsed = time.monotonic() - started
        status, depth, tested, forms, known, score, parents, letters, scores, widths, reasons = result
        path = directory / f'plant_{i}_trace.npz'
        assert not path.exists()
        np.savez_compressed(path, events=events, parents=parents, letters=letters, scores=scores,
                            widths=widths, reasons=reasons, final_forms=forms, final_known=known)
        guessed = e.path(parents, letters, int(depth))
        projection = e.project_key(forms, known, 83)
        evaluation = evaluate(p, projection, guessed) if status == 0 and depth == 688 else None
        entry['status'] = {0: 'FINISHED_FULL_BEAM', 1: 'UNKNOWN_BEAM_EMPTY', 2: 'UNKNOWN_BUDGET'}[int(status)]
        entry['fit'] = {'status_code': int(status), 'depth_completed': int(depth), 'extensions_tested': int(tested),
                        'state_reconstructions': int(widths[1:].sum()), 'elapsed_seconds': elapsed,
                        'selected_or_diagnostic_score': float(score), 'guessed_prefix': guessed,
                        'diagnostic_projection': projection, 'full_candidate': int(status) == 0 and int(depth) == 688,
                        'trace_path': path.relative_to(ROOT).as_posix(), 'trace_sha256': e.sha(path),
                        'evaluation': evaluation, 'post_run_diagnosis': diagnostic(p, events, result, unigram, quad)}
        report['calibration'].append(entry)
        save()
        print('Plant', i, entry['status'], 'depth', depth, 'tested', tested,
              'true prefix dropped', entry['fit']['post_run_diagnosis']['first_true_prefix_drop_depth'],
              'seconds', round(elapsed, 3), flush=True)
    report['full_gate_passed'] = all(e['status'] == 'FINISHED_FULL_BEAM' and e['fit']['evaluation']['gate_passed'] for e in report['calibration'])
    report['actual_extensions_tested'] = sum(e['fit']['extensions_tested'] for e in report['calibration'] if e['fit'])
    report['run_status'] = 'FINISHED_CAPABILITY_ONLY_FULL_AUDIT_PENDING'
    save()
    print('Full capability gate:', report['full_gate_passed'], '; ZERO target/real-control fits authorized/performed')
    print('Result SHA256:', e.sha(output))


if __name__ == '__main__':
    main()
