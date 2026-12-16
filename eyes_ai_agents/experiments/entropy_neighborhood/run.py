"""N37exhaustive frozen-neighborhood diagnostic. Zero key updates or refits."""
import hashlib
import itertools
import json
import math
import sys
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.entropy_neighborhood.inputs import load, source, plant, prefix, digest, sha, NAMES, LENGTHS
from experiments.entropy_neighborhood import check


def canonical(q):
    n = len(q)
    origin = q[0]
    factor = pow((q[1] - origin) % n, -1, n)
    return [(factor * (x - origin)) % n for x in q], factor


def histogram(raw, q):
    # Physical wheel, maintained at the previous card rather than q-differences.
    n = len(q)
    assert sorted(q) == list(range(n))
    order = sorted(range(n), key=q.__getitem__)
    counts = [0] * n
    for row in raw.values():
        wheel = deque(order)
        wheel.rotate(-order.index(0))
        for card in row:
            step = wheel.index(card)
            counts[step] += 1
            wheel.rotate(-step)
    return counts


def product(hist):
    assert hist[0] == 0
    return math.prod(count ** count for count in hist[1:] if count)


def state(raw, q):
    n = len(q)
    assert q[:2] == [0, 1] and sorted(q) == list(range(n))
    base_hist = histogram(raw, q)
    base_product = product(base_hist)
    classes = {}
    for name in ('fixed_anchor', 'anchor_touching'):
        classes[name] = {'examined': 0, 'better': 0, 'equal': 0, 'worse': 0,
                         'maximum_product': None, 'maximum_pairs': [],
                         'support_minimum': n, 'support_maximum': 0}
    key_sets = {name: set() for name in classes}
    ordered_digest = hashlib.sha256()
    for a, b in itertools.combinations(range(n), 2):
        candidate = q.copy()
        candidate[a], candidate[b] = candidate[b], candidate[a]
        counts = histogram(raw, candidate)
        cq, factor = canonical(candidate)
        normalized_counts = histogram(raw, cq)
        expected_counts = [0] * n
        for d, count in enumerate(counts):
            expected_counts[(factor * d) % n] = count
        assert normalized_counts == expected_counts
        value = product(counts)
        assert value == product(normalized_counts)
        category = 'fixed_anchor' if a >= 2 else 'anchor_touching'
        entry = classes[category]
        entry['examined'] += 1
        comparison = 'better' if value > base_product else 'equal' if value == base_product else 'worse'
        entry[comparison] += 1
        if entry['maximum_product'] is None or value > entry['maximum_product']:
            entry['maximum_product'], entry['maximum_pairs'] = value, [[a, b]]
        elif value == entry['maximum_product']:
            entry['maximum_pairs'].append([a, b])
        support = sum(c > 0 for c in counts[1:])
        entry['support_minimum'] = min(entry['support_minimum'], support)
        entry['support_maximum'] = max(entry['support_maximum'], support)
        key_sets[category].add(tuple(cq))
        row = [a, b, str(value), digest(cq), digest(counts), digest(normalized_counts), support]
        ordered_digest.update((json.dumps(row, separators=(',', ':')) + '\n').encode())
    union = key_sets['fixed_anchor'] | key_sets['anchor_touching']
    if n == 83:
        assert len(union) == 3403 and tuple(q) not in union
        assert len(key_sets['fixed_anchor']) == 3240 and len(key_sets['anchor_touching']) == 163
    for name, entry in classes.items():
        maximum = entry['maximum_product']
        text = str(maximum)
        entry['maximum_product'] = text
        entry['maximum_product_sha256'] = hashlib.sha256(text.encode()).hexdigest()
        entry['maximum_minus_base_nats'] = math.log(maximum) - math.log(base_product)
        entry['distinct_canonical_neighbors'] = len(key_sets[name])
        assert entry['better'] + entry['equal'] + entry['worse'] == entry['examined']
    better = sum(entry['better'] for entry in classes.values())
    equal = sum(entry['equal'] for entry in classes.values())
    return {'q_sha256': digest(q), 'base_histogram': base_hist, 'base_product': str(base_product),
            'classes': classes, 'distinct_canonical_neighbors': len(union),
            'base_is_neighbor': tuple(q) in union,
            'weak_single_transposition_local_maximum': better == 0,
            'strict_single_transposition_local_maximum': better == equal == 0,
            'ordered_neighbors_sha256': ordered_digest.hexdigest()}


def preflight():
    previous = load()
    records = []
    states = moves = duplicate_moves = 0
    for item in previous['gates']['tiny'][1:]:
        raw = item['raw']
        exact_keys = [[0, 1] + list(p) for p in itertools.permutations(range(2, 5))]
        all_values = {tuple(q): product(histogram(raw, q)) for q in exact_keys}
        for q in exact_keys:
            result = state(raw, q)
            checked = check.neighborhood(raw, q)
            check.equal_state(result, checked)
            neighbors = set()
            for a, b in itertools.combinations(range(5), 2):
                changed = q.copy()
                changed[a], changed[b] = changed[b], changed[a]
                cq, _ = canonical(changed)
                assert tuple(cq) in all_values
                assert product(histogram(raw, changed)) == all_values[tuple(cq)]
                neighbors.add(tuple(cq))
            duplicate_moves += 10 - len(neighbors)
            records.append({'tiny_index': item['index'], 'q_sha256': digest(q),
                            'state_sha256': digest(result)})
            states += 1
            moves += 10
    assert states == 378 and moves == 3780 and duplicate_moves > 0
    assert previous['gates']['tiny'][0]['fit_status'] == 'INFEASIBLE_NONZERO_INCREMENT_SELF_LOOP'
    return {'states': states, 'moves': moves, 'duplicate_canonical_moves_retained': duplicate_moves,
            'records_sha256': digest(records), 'self_loop_negative_retained': True}


def main():
    output = ROOT / 'results/entropy_neighborhood.json'
    assert not output.exists(), 'Preserve original post-evaluation diagnostic'
    gates = preflight()
    print('Preflight passed:', gates, flush=True)
    previous = load()
    values = source()
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    paths = (corpus_path, ROOT / 'results/increment_entropy.json', ROOT / 'results/increment_entropy_audit.json',
             ROOT / 'experiments/increment_entropy/check.py', HERE / 'inputs.py', Path(__file__),
             HERE / 'check.py', HERE / 'test_engine.py', HERE / 'PROTOCOL.md')
    report = {'schema': 'eyes-entropy-neighborhood-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'post_evaluation_diagnostic': True, 'analysis_symbols_loaded': 1036, 'key_updates': 0,
              'key_fits': 0, 'suffix_evaluations': 0, 'gates': gates, 'plants': [],
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'run_status': 'running', 'scope': 'Frozen synthetic unconstrained-entropy landscape; not compatible26letter keys, not Noita fit.'}
    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    save()
    started = time.monotonic()
    for i, original in enumerate(previous['full_plants']):
        offset, plain, q, increments, raw = plant(i, values)
        assert original['index'] == i and original['offset'] == offset
        assert original['raw_sha256'] == digest(raw) and original['plain_sha256'] == digest(plain)
        assert original['planted_key_sha256'] == digest({'q': q, 'increments': increments})
        true_q, _ = canonical(q)
        assert original['canonical_q'] == true_q and original['fit']['status'] == 'HEURISTIC_CANDIDATE'
        training = prefix(raw)
        entry = {'index': i, 'raw_sha256': digest(raw), 'prefix_sha256': digest(training),
                 'selected': state(training, original['fit']['q']), 'truth': state(training, true_q)}
        report['plants'].append(entry)
        save()
        print('Plant', i, 'selected better', [entry['selected']['classes'][c]['better'] for c in ('fixed_anchor', 'anchor_touching')],
              'truth better', [entry['truth']['classes'][c]['better'] for c in ('fixed_anchor', 'anchor_touching')], flush=True)
    report['neighbors_examined'] = sum(s['classes'][c]['examined'] for p in report['plants'] for s in (p['selected'], p['truth']) for c in ('fixed_anchor', 'anchor_touching'))
    assert report['neighbors_examined'] == 54448
    report['wall_seconds'] = time.monotonic() - started
    report['run_status'] = 'finished;independent audit pending;N36unchanged'
    save()
    print('Report SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
