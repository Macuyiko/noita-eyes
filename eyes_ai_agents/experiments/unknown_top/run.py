"""N42 full unknown-top/key synthetic calibration. No Noita optimization."""
import json
import random
import time
import zlib
from pathlib import Path

import numpy as np
import scipy
import scipy.optimize._lsap as lsap
import numpy._core._multiarray_umath as multiarray

import engine
from inputs import ROOT, SEED, NAMES, LENGTHS, source, plant, prefix, sha, digest

HERE = Path(__file__).resolve().parent


def decode(raw, initial):
    deck, coded = list(initial), []
    for c in raw:
        h = deck.index(c)
        coded.append(h)
        deck[0], deck[h] = deck[h], deck[0]
        deck = deck[:1] + deck[-1:] + deck[1:-1]
    return coded


def invariances(p):
    records = []
    for i in range(16):
        rename = random.Random(SEED + 30000 + 100 * p['index'] + i).sample(range(83), 83)
        initial = [rename[c] for c in p['initial']]
        raw = {name: [rename[c] for c in row] for name, row in p['raw'].items()}
        coded = {name: decode(row, initial) for name, row in raw.items()}
        assert coded == {name: [p['selectors'][c] for c in row] for name, row in p['plain'].items()}
        assert {name: [rename.index(c) for c in row] for name, row in raw.items()} == p['raw']
        records.append([i, digest(raw), digest(initial), digest(coded)])
    return {'count': 16, 'records_sha256': digest(records)}


def diagnose(p, wrapper):
    initial, selected = p['initial'], wrapper['selected']
    trueH, selectedH = initial[0], selected['top']
    labels, _, _, anchor, _ = engine.branch_engine.table(prefix(p['raw']), trueH, 83)
    origin = initial.index(labels[anchor]) - 1
    true_q = [(initial.index(c) - 1 - origin) % 82 for c in labels]
    true_mask = sorted((h - 1 - origin) % 82 for h in p['selectors'])
    correct_top = trueH == selectedH
    result = {'true_top': trueH, 'selected_top': selectedH, 'correct_top': correct_top,
              'q_agreement_of82_if_correct_top': sum(a == b for a, b in zip(selected['q'], true_q)) if correct_top else None,
              'exact_full_key': correct_top and selected['q'] == true_q,
              'true_q_sha256': digest(true_q), 'selected_q_sha256': digest(selected['q']), 'true_mask': true_mask,
              'zero_error_tops': wrapper['zero_error_tops'],
              'true_branch_best_error': next((error for H, error in wrapper['branch_best_errors'] if H == trueH), None)}
    for tag, H, q, U in (('selected', selectedH, selected['q'], selected['mask']), ('truth', trueH, true_q, true_mask)):
        _, _, full_counts, _, _ = engine.branch_engine.table(p['raw'], H, 83)
        _, _, train_counts, _, _ = engine.branch_engine.table(prefix(p['raw']), H, 83)
        train = engine.branch_engine.histogram(train_counts, q)
        suffix = engine.branch_engine.histogram(full_counts - train_counts, q)
        hits = int(suffix[U].sum())
        unobserved = [residue for residue in U if not train[residue]]
        result[tag] = {'training_histogram': train.tolist(), 'suffix_histogram': suffix.tolist(),
                       'training_support': int(np.count_nonzero(train)), 'training_errors': int(train.sum() - train[U].sum()),
                       'suffix_hits': hits, 'suffix_total': int(suffix.sum()), 'suffix_membership': hits / int(suffix.sum()),
                       'mask_residues_unobserved_in_training': unobserved,
                       'suffix_hits_in_unobserved_mask_residues': int(suffix[unobserved].sum())}
    assert result['selected']['training_errors'] == selected['error']
    result['full_recovery_gate_passed'] = wrapper['status'] == 'FINISHED' and result['exact_full_key'] and selected['error'] == 0 and 10 * result['selected']['suffix_hits'] >= 9 * result['selected']['suffix_total']
    return result


def main():
    path = ROOT / 'results/unknown_top.json'
    assert not path.exists(), 'Preserve original N42 outcome'
    preflight_path = ROOT / 'results/unknown_top_preflight.json'
    preflight = json.loads(preflight_path.read_text())
    for relative, expected in preflight['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert preflight['gates']['capability_gate_passed'] is True, 'Failed gate forbids full fits'
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    values = source()
    plants = [plant(i, values) for i in range(8)]
    paths = list(HERE.glob('*.py')) + [HERE / 'PROTOCOL.md', corpus_path, preflight_path,
             ROOT / 'experiments/homophonic_language/resources/en.txt']
    paths += [ROOT / 'experiments/reserve_assignment' / name for name in ('engine.py', 'inputs.py', 'check.py')]
    paths += [ROOT / 'results' / name for name in ('reserve_assignment.json', 'reserve_assignment_audit.json', 'reserve_assignment_preflight.json')]
    report = {'schema': 'eyes-unknown-top-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'initial_top_supplied_to_fitter': False, 'Noita_fits': 0, 'language_fits': 0,
              'translation_fits': 0, 'control_fits': 0, 'plants': [],
              'normalized_source_length': len(values),
              'input_availability': [{k: p[k] for k in ('index', 'offset', 'status')} for p in plants],
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'dependencies': {'numpy': {'version': np.__version__, 'binary_path': multiarray.__file__, 'binary_sha256': sha(multiarray.__file__)},
                               'scipy': {'version': scipy.__version__, 'binary_path': lsap.__file__, 'binary_sha256': sha(lsap.__file__)},
                               'zlib_runtime': zlib.ZLIB_RUNTIME_VERSION},
              'run_status': 'running', 'full_capability_gate_passed': None}

    def save():
        path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    begun = time.monotonic()
    for p in plants:
        if p['status'] != 'AVAILABLE':
            report['plants'].append(p)
            save()
            continue
        i, raw = p['index'], p['raw']
        training = prefix(raw)
        entry = {'index': i, 'offset': p['offset'], 'raw_sha256': digest(raw), 'prefix_sha256': digest(training),
                 'plain_sha256': digest(p['plain']), 'planted_key_sha256': digest({'initial': p['initial'], 'selectors': p['selectors']}),
                 'prefix_raw_coverage': sorted({c for row in training.values() for c in row}), 'invariances': invariances(p)}
        seen = sorted({c for row in raw.values() for c in row})
        if seen != list(range(83)):
            entry['status'], entry['full_raw_coverage'] = 'UNKNOWN_COVERAGE', seen
        else:
            fitted = engine.fit(training, SEED + 500 + i)
            entry['fit'], entry['status'] = fitted, fitted['status']
            if fitted['selected'] is not None:
                entry['diagnosis'] = diagnose(p, fitted)
            print('Plant', i, entry['status'], 'selected top', fitted['selected']['top'] if fitted['selected'] else None,
                  'true top', p['initial'][0], 'full key', entry.get('diagnosis', {}).get('exact_full_key'),
                  'assignments', fitted['global_assignments'], flush=True)
        report['plants'].append(entry)
        save()
    for field in ('visited_tops', 'restarts', 'global_assignments'):
        report[field] = sum(p.get('fit', {}).get(field, 0) for p in report['plants'])
    assert report['visited_tops'] <= 664 and report['restarts'] <= 5312 and report['global_assignments'] <= 265600
    report['full_capability_gate_passed'] = all(p['status'] == 'FINISHED' and p.get('diagnosis', {}).get('full_recovery_gate_passed', False) for p in report['plants'])
    report['wall_seconds'] = time.monotonic() - begun
    report['run_status'] = 'finished;independent audit pending;synthetic only'
    save()
    print('Full unknown-top recovery gate:', report['full_capability_gate_passed'])
    print('Result SHA256:', sha(path))


if __name__ == '__main__':
    main()
