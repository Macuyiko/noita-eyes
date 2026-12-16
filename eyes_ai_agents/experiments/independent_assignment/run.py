"""N38 frozen synthetic-only recovery capability. No Noita optimization."""
import hashlib
import json
import math
import random
import time
from collections import Counter
from pathlib import Path

import engine
from inputs import ROOT, SEED, NAMES, LENGTHS, CORPUS_HASH, source, plant, prefix, canonical, coverage, digest, sha

HERE = Path(__file__).resolve().parent


def invariances(p):
    raw, q, increments = p['raw'], p['q'], p['increments']
    hist = engine.histogram(engine.edges_from(raw), q)
    records = []
    for j in range(16):
        rng = random.Random(SEED + 30000 + 100 * p['index'] + j)
        rename = [0] + rng.sample(range(1, 83), 82)
        renamed = {name: [rename[c] for c in row] for name, row in raw.items()}
        renamed_q = [0] * 83
        for c in range(83):
            renamed_q[rename[c]] = q[c]
        cq = canonical(renamed_q)
        factor = pow(renamed_q[1], -1, 83)
        transformed = [d * factor % 83 for d in increments]
        decoded = {}
        for name, row in renamed.items():
            previous, letters = 0, []
            for c in row:
                letters.append(transformed.index((cq[c] - cq[previous]) % 83))
                previous = c
            decoded[name] = letters
        assert decoded == p['plain']
        new_hist = engine.histogram(engine.edges_from(renamed), cq)
        assert all(new_hist[d * factor % 83] == hist[d] for d in range(83))
        assert engine.product(hist) == engine.product(new_hist)
        assert {name: [rename.index(c) for c in row] for name, row in renamed.items()} == raw
        records.append({'index': j, 'raw_sha256': digest(renamed), 'q_sha256': digest(cq),
                        'increments_sha256': digest(transformed), 'histogram': new_hist})
    return {'count': 16, 'records_sha256': digest(records)}


def diagnose(p, selected):
    cq = canonical(p['q'])
    training = prefix(p['raw'])
    train_edges = engine.edges_from(training)
    suffix = Counter()
    for name, row in p['raw'].items():
        for i in range(len(training[name]), len(row)):
            suffix[row[i - 1], row[i]] += 1
    suffix_edges = [(x, y, w) for (x, y), w in sorted(suffix.items())]
    result = {'exact_q': selected == cq, 'q_agreement': sum(a == b for a, b in zip(selected, cq)),
              'selected_q_sha256': digest(selected), 'true_q_sha256': digest(cq)}
    for label, key in (('selected', selected), ('truth', cq)):
        train_hist = engine.histogram(train_edges, key)
        suffix_hist = engine.histogram(suffix_edges, key)
        hits = sum(c for d, c in enumerate(suffix_hist) if train_hist[d])
        result[label] = {'training_histogram': train_hist, 'suffix_histogram': suffix_hist,
                         'training_support': sum(c > 0 for c in train_hist),
                         'suffix_support': sum(c > 0 for c in suffix_hist),
                         'training_product': str(engine.product(train_hist)),
                         'suffix_product': str(engine.product(suffix_hist)),
                         'suffix_hits': hits, 'suffix_total': sum(suffix_hist),
                         'suffix_membership': hits / sum(suffix_hist)}
    for which in ('training', 'suffix'):
        result['truth_minus_selected_' + which + '_nats'] = math.log(int(result['truth'][which + '_product'])) - math.log(int(result['selected'][which + '_product']))
    result['recovery_gate_passed'] = result['exact_q'] and result['selected']['training_support'] <= 26 and 10 * result['selected']['suffix_hits'] >= 9 * result['selected']['suffix_total']
    return result


def main():
    output = ROOT / 'results/independent_assignment.json'
    assert not output.exists(), 'Preserve original N38 result'
    preflight_path = ROOT / 'results/independent_assignment_preflight.json'
    preflight = json.loads(preflight_path.read_text())
    for relative, expected in preflight['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == CORPUS_HASH
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    values = source()
    plants = [plant(i, values) for i in range(8)]
    paths = [corpus_path, preflight_path, ROOT / 'experiments/homophonic_language/resources/en.txt']
    paths += list(HERE.glob('*.py')) + [HERE / 'PROTOCOL.md', HERE / 'FIXTURES.md']
    paths += [ROOT / 'results' / name for name in ('increment_entropy.json', 'increment_entropy_audit.json', 'entropy_neighborhood.json', 'entropy_neighborhood_audit.json')]
    report = {'schema': 'eyes-independent-assignment-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'Noita_fits': 0, 'translation_fits': 0, 'language_fits': 0, 'control_fits': 0,
              'normalized_source_length': len(values), 'plants': [],
              'input_availability': [{k: p[k] for k in ('index', 'offset', 'status')} for p in plants],
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'run_status': 'running', 'capability_gate_passed': None}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    begun = time.monotonic()
    for p in plants:
        i = p['index']
        if p['status'] != 'AVAILABLE':
            report['plants'].append(p)
            save()
            continue
        raw = p['raw']
        training = prefix(raw)
        entry = {'index': i, 'offset': p['offset'], 'raw_sha256': digest(raw),
                 'plain_sha256': digest(p['plain']), 'prefix_sha256': digest(training),
                 'planted_key_sha256': digest({'q': p['q'], 'increments': p['increments']}),
                 'canonical_q': canonical(p['q']),
                 'prefix_coverage': sorted({c for row in training.values() for c in row}),
                 'unidentified_prefix_labels': sorted(set(range(83)) - {0} - {c for row in training.values() for c in row}),
                 'invariances': invariances(p)}
        if not coverage(raw, 83):
            entry['status'] = 'UNKNOWN_COVERAGE'
            entry['full_coverage'] = sorted({c for row in raw.values() for c in row})
        else:
            fit = engine.fit(training, SEED + 500 + i)
            entry['status'], entry['fit'] = fit['status'], fit
            if fit['q'] is not None:
                entry['diagnosis'] = diagnose(p, fit['q'])
            print('Plant', i, entry['status'], 'q agreement', entry.get('diagnosis', {}).get('q_agreement'),
                  'support', entry.get('diagnosis', {}).get('selected', {}).get('training_support'),
                  'proposals', fit['proposals'], flush=True)
        report['plants'].append(entry)
        save()
    for field in ('proposals', 'dp_states', 'dp_transitions'):
        report[field] = sum(p.get('fit', {}).get(field, 0) for p in report['plants'])
    assert report['proposals'] <= 64000 and report['dp_states'] <= 16384000 and report['dp_transitions'] <= 65536000
    report['capability_gate_passed'] = all(p['status'] == 'FINISHED' and p.get('diagnosis', {}).get('recovery_gate_passed', False) for p in report['plants'])
    report['wall_seconds'] = time.monotonic() - begun
    report['run_status'] = 'finished;independent audit pending;synthetic only'
    save()
    print('Recovery gate:', report['capability_gate_passed'], flush=True)
    print('Result SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
