"""N41 partial-key-supplied synthetic capability ONLY. No Noita fitting."""
import json
import random
import time
from pathlib import Path

import numpy as np
import scipy
import scipy.optimize._lsap as lsap
import numpy._core._multiarray_umath as multiarray

import engine
from inputs import ROOT, SEED, NAMES, LENGTHS, digest, sha, source, plant, prefix

HERE = Path(__file__).resolve().parent


def decode(raw, initial):
    deck, selectors = list(initial), []
    for c in raw:
        h = deck.index(c)
        selectors.append(h)
        deck[0], deck[h] = deck[h], deck[0]
        deck = deck[:1] + deck[-1:] + deck[1:-1]
    return selectors


def invariances(p):
    records = []
    for i in range(16):
        rng = random.Random(SEED + 30000 + 100 * p['index'] + i)
        rename = rng.sample(range(83), 83)
        raw = {name: [rename[c] for c in row] for name, row in p['raw'].items()}
        initial = [rename[c] for c in p['initial']]
        coded = {name: decode(row, initial) for name, row in raw.items()}
        assert coded == {name: [p['selectors'][c] for c in row] for name, row in p['plain'].items()}
        assert {name: [rename.index(c) for c in row] for name, row in raw.items()} == p['raw']
        records.append([i, digest(raw), digest(initial), digest(coded)])
    return {'count': 16, 'records_sha256': digest(records)}


def diagnose(p, fit):
    H, initial = p['initial'][0], p['initial']
    labels, _, train_counts, anchor, _ = engine.table(prefix(p['raw']), H, 83)
    _, _, full_counts, _, _ = engine.table(p['raw'], H, 83)
    suffix_counts = full_counts - train_counts
    assert np.all(suffix_counts >= 0)
    origin = initial.index(labels[anchor]) - 1
    true_q = [(initial.index(c) - 1 - origin) % 82 for c in labels]
    true_mask = sorted((h - 1 - origin) % 82 for h in p['selectors'])
    chosen = fit['best']
    result = {'given_top_card': H, 'exact_q_conditional_on_top': chosen['q'] == true_q,
              'q_agreement_of82': sum(a == b for a, b in zip(chosen['q'], true_q)),
              'true_q_sha256': digest(true_q), 'selected_q_sha256': digest(chosen['q']),
              'true_mask': true_mask}
    for label, q, mask in (('selected', chosen['q'], chosen['mask']), ('truth', true_q, true_mask)):
        train, suffix = engine.histogram(train_counts, q), engine.histogram(suffix_counts, q)
        hits = int(suffix[mask].sum())
        result[label] = {'training_histogram': train.tolist(), 'suffix_histogram': suffix.tolist(),
                         'training_support': int(np.count_nonzero(train)),
                         'training_errors': int(train.sum() - train[mask].sum()),
                         'suffix_hits': hits, 'suffix_total': int(suffix.sum()),
                         'suffix_membership': hits / int(suffix.sum())}
    assert result['selected']['training_errors'] == chosen['error']
    result['conditional_recovery_gate_passed'] = fit['status'] == 'FINISHED' and chosen['error'] == 0 and result['exact_q_conditional_on_top'] and 10 * result['selected']['suffix_hits'] >= 9 * result['selected']['suffix_total']
    return result


def main():
    path = ROOT / 'results/reserve_assignment.json'
    assert not path.exists(), 'Preserve original N41 outcome'
    preflight_path = ROOT / 'results/reserve_assignment_preflight.json'
    preflight = json.loads(preflight_path.read_text())
    for relative, expected in preflight['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads(corpus_path.read_text())['full']
    assert tuple(len(raw[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    values = source()
    plants = [plant(i, values) for i in range(8)]
    paths = [corpus_path, preflight_path, ROOT / 'experiments/homophonic_language/resources/en.txt']
    paths += list(HERE.glob('*.py')) + [HERE / 'PROTOCOL.md']
    paths += [ROOT / 'results' / name for name in ('base_cycle.json', 'base_cycle_audit.json', 'independent_assignment.json', 'independent_assignment_audit.json')]
    report = {'schema': 'eyes-reserve-assignment-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'conditional_true_initial_top_supplied': True,
              'Noita_fits': 0, 'unknown_top_fits': 0, 'translation_fits': 0, 'language_fits': 0, 'control_fits': 0,
              'input_availability': [{k: p[k] for k in ('index', 'offset', 'status')} for p in plants],
              'normalized_source_length': len(values), 'plants': [],
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'dependencies': {'numpy': {'version': np.__version__, 'binary_path': multiarray.__file__, 'binary_sha256': sha(multiarray.__file__)},
                               'scipy': {'version': scipy.__version__, 'binary_path': lsap.__file__, 'binary_sha256': sha(lsap.__file__)}},
              'run_status': 'running', 'conditional_capability_gate_passed': None}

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
        training, H = prefix(raw), p['initial'][0]
        labels, _, counts, _, _ = engine.table(training, H, 83)
        entry = {'index': i, 'offset': p['offset'], 'given_initial_top': H,
                 'raw_sha256': digest(raw), 'prefix_sha256': digest(training), 'plain_sha256': digest(p['plain']),
                 'planted_key_sha256': digest({'initial': p['initial'], 'selectors': p['selectors']}),
                 'prefix_raw_coverage': sorted({c for row in training.values() for c in row}),
                 'unobserved_training_tokens': [labels[b] for b in range(82) if not counts[b].sum()],
                 'invariances': invariances(p)}
        seen = sorted({c for row in raw.values() for c in row})
        if seen != list(range(83)):
            entry['status'], entry['full_raw_coverage'] = 'UNKNOWN_COVERAGE', seen
        else:
            fit = engine.fit(training, H, SEED + 500 + i)
            entry['fit'], entry['status'] = fit, fit['status']
            if fit.get('best') is not None:
                entry['diagnosis'] = diagnose(p, fit)
            print('Plant', i, entry['status'], 'errors', fit.get('best', {}).get('error') if fit.get('best') else None,
                  'conditional q/82', entry.get('diagnosis', {}).get('q_agreement_of82'), 'assignments', fit['assignments'], flush=True)
        report['plants'].append(entry)
        save()
    report['global_assignments'] = sum(p.get('fit', {}).get('assignments', 0) for p in report['plants'])
    report['restarts'] = sum(len(p.get('fit', {}).get('restarts', [])) for p in report['plants'])
    assert report['global_assignments'] <= 3200 and report['restarts'] <= 64
    report['conditional_capability_gate_passed'] = all(p['status'] == 'FINISHED' and p.get('diagnosis', {}).get('conditional_recovery_gate_passed', False) for p in report['plants'])
    report['wall_seconds'] = time.monotonic() - begun
    report['run_status'] = 'finished;independent audit pending;known-top synthetic only'
    save()
    print('Conditional recovery gate:', report['conditional_capability_gate_passed'])
    print('Result SHA256:', sha(path))


if __name__ == '__main__':
    main()
