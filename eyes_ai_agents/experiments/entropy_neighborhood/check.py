"""Independent weighted-edge neighborhood audit; no runner or fitter import."""
import hashlib
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
# This is the already audited N36source/physical-wheel checker, NOTits fitter.
from experiments.increment_entropy.check import resource, plant, prefix

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
RESULT_HASH = 'b7c1b09f3cdd955b1fd930dc3e694386560c4d796db98db5e5814435757aaf4c'
AUDIT_HASH = '9bcebb1544ae99f9fdb0dbc59baa42a171ae8abb06a9ac07e17ec49eb22d4afa'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalization(q):
    n = len(q)
    zero, one = q[0], q[1]
    multiplier = next(k for k in range(1, n) if (one - zero) * k % n == 1)
    return [(position - zero) * multiplier % n for position in q], multiplier


def weighted_edges(raw):
    counts = Counter()
    for row in raw.values():
        prev = 0
        for c in row:
            counts[prev, c] += 1
            prev = c
    return sorted((x, y, weight) for (x, y), weight in counts.items())


def edge_hist(edges, q):
    counts = [0] * len(q)
    for x, y, weight in edges:
        counts[(q[y] - q[x]) % len(q)] += weight
    return counts


def exact_product(counts):
    assert counts[0] == 0
    total = 1
    for count in counts[1:]:
        if count:
            total *= pow(count, count)
    return total


def neighborhood(raw, q):
    n = len(q)
    assert q[:2] == [0, 1] and sorted(q) == list(range(n))
    edges = weighted_edges(raw)
    original = edge_hist(edges, q)
    original_value = exact_product(original)
    groups = {c: {'examined': 0, 'better': 0, 'equal': 0, 'worse': 0, 'maximum_product': 0,
                  'maximum_pairs': [], 'support_minimum': n, 'support_maximum': 0}
              for c in ('fixed_anchor', 'anchor_touching')}
    seen = {c: set() for c in groups}
    checksum = hashlib.sha256()
    for a in range(n):
        for b in range(a + 1, n):
            q_next = q.copy()
            q_next[a], q_next[b] = q_next[b], q_next[a]
            counts = original.copy()
            for x, y, weight in edges:
                if x in (a, b) or y in (a, b):
                    counts[(q[y] - q[x]) % n] -= weight
                    counts[(q_next[y] - q_next[x]) % n] += weight
            assert min(counts) >= 0 and sum(counts) == sum(original)
            normalized, multiplier = normalization(q_next)
            normalized_counts = edge_hist(edges, normalized)
            assert all(normalized_counts[d * multiplier % n] == counts[d] for d in range(n))
            value = exact_product(counts)
            assert value == exact_product(normalized_counts)
            category = 'fixed_anchor' if a > 1 else 'anchor_touching'
            group = groups[category]
            group['examined'] += 1
            if value > original_value:
                group['better'] += 1
            elif value == original_value:
                group['equal'] += 1
            else:
                group['worse'] += 1
            if value > group['maximum_product']:
                group['maximum_product'], group['maximum_pairs'] = value, [[a, b]]
            elif value == group['maximum_product']:
                group['maximum_pairs'].append([a, b])
            support = len([count for count in counts[1:] if count])
            group['support_minimum'] = min(group['support_minimum'], support)
            group['support_maximum'] = max(group['support_maximum'], support)
            seen[category].add(tuple(normalized))
            row = [a, b, str(value), digest(normalized), digest(counts), digest(normalized_counts), support]
            checksum.update((json.dumps(row, separators=(',', ':')) + '\n').encode())
    for category, group in groups.items():
        maximum = group['maximum_product']
        text = str(maximum)
        group['maximum_product'] = text
        group['maximum_product_sha256'] = hashlib.sha256(text.encode()).hexdigest()
        group['maximum_minus_base_nats'] = math.log(maximum) - math.log(original_value)
        group['distinct_canonical_neighbors'] = len(seen[category])
    union = seen['fixed_anchor'] | seen['anchor_touching']
    better, ties = sum(c['better'] for c in groups.values()), sum(c['equal'] for c in groups.values())
    if n == 83:
        assert [groups[c]['examined'] for c in ('fixed_anchor', 'anchor_touching')] == [3240, 163]
        assert len(union) == 3403 and tuple(q) not in union
    return {'q_sha256': digest(q), 'base_histogram': original, 'base_product': str(original_value),
            'classes': groups, 'distinct_canonical_neighbors': len(union), 'base_is_neighbor': tuple(q) in union,
            'weak_single_transposition_local_maximum': better == 0,
            'strict_single_transposition_local_maximum': better == ties == 0,
            'ordered_neighbors_sha256': checksum.hexdigest()}


def equal_state(stored, expected):
    # All classification/product/hash fields must match exactly; nat displays too
    # are calculated from the same exact integers, not used to break ties.
    assert stored == expected


def load_previous():
    result = ROOT / 'results/increment_entropy.json'
    audit = ROOT / 'results/increment_entropy_audit.json'
    assert sha(result) == RESULT_HASH and sha(audit) == AUDIT_HASH
    previous = json.loads(result.read_text())
    assert json.loads(audit.read_text())['report_sha256'] == RESULT_HASH
    for relative, expected in previous['hashes'].items():
        assert sha(ROOT / relative) == expected
    assert previous['capability_gate_passed'] is False
    return previous


def tiny_preflight(previous):
    rows = []
    states = moves = duplicates = 0
    for item in previous['gates']['tiny'][1:]:
        raw = item['raw']
        edges = weighted_edges(raw)
        choices = [[0, 1] + list(rest) for rest in itertools.permutations(range(2, 5))]
        # Independent oracle over ALL5!permutations verifies affine quotient.
        canonical_values = {}
        for p in itertools.permutations(range(5)):
            normalized, _ = normalization(p)
            value = exact_product(edge_hist(edges, p))
            assert value == exact_product(edge_hist(edges, normalized))
            canonical_values[tuple(normalized)] = value
        assert set(canonical_values) == set(map(tuple, choices))
        for q in choices:
            expected = neighborhood(raw, q)
            assert expected['distinct_canonical_neighbors'] <= 6
            rows.append({'tiny_index': item['index'], 'q_sha256': digest(q), 'state_sha256': digest(expected)})
            states += 1
            moves += 10
            duplicates += 10 - expected['distinct_canonical_neighbors']
    assert states == 378 and moves == 3780 and duplicates > 0
    assert previous['gates']['tiny'][0]['fit_status'] == 'INFEASIBLE_NONZERO_INCREMENT_SELF_LOOP'
    return {'states': states, 'moves': moves, 'duplicate_canonical_moves_retained': duplicates,
            'records_sha256': digest(rows), 'self_loop_negative_retained': True}


def main():
    path = ROOT / 'results/entropy_neighborhood.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-entropy-neighborhood-v1'
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open' and report['analysis_symbols_loaded'] == 1036
    assert report['post_evaluation_diagnostic'] is True
    assert report['key_updates'] == report['key_fits'] == report['suffix_evaluations'] == 0
    assert report['run_status'] == 'finished;independent audit pending;N36unchanged'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    previous = load_previous()
    values = resource()
    gates = tiny_preflight(previous)
    assert report['gates'] == gates
    audit = {'schema': 'eyes-entropy-neighborhood-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'gates': gates, 'plants': [], 'exact_neighbor_checks': 0,
             'boundary': 'Post-evaluation frozen synthetic entropy diagnosis only; no replacement key, Noita fit or recovered plaintext.'}
    assert len(report['plants']) == 8
    for i, entry in enumerate(report['plants']):
        offset, plain, q, increments, raw = plant(i, values)
        old = previous['full_plants'][i]
        assert old['offset'] == offset and old['raw_sha256'] == digest(raw) and old['plain_sha256'] == digest(plain)
        assert old['planted_key_sha256'] == digest({'q': q, 'increments': increments})
        cq, _ = normalization(q)
        assert cq == old['canonical_q']
        training = prefix(raw)
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(training)
        expected_selected = neighborhood(training, old['fit']['q'])
        expected_truth = neighborhood(training, cq)
        equal_state(entry['selected'], expected_selected)
        equal_state(entry['truth'], expected_truth)
        audit['exact_neighbor_checks'] += 2 * 3403
        audit['plants'].append({'index': i,
                                'selected_better_fixed': expected_selected['classes']['fixed_anchor']['better'],
                                'selected_better_anchor': expected_selected['classes']['anchor_touching']['better'],
                                'truth_better_fixed': expected_truth['classes']['fixed_anchor']['better'],
                                'truth_better_anchor': expected_truth['classes']['anchor_touching']['better'],
                                'selected_weak_local_maximum': expected_selected['weak_single_transposition_local_maximum'],
                                'truth_weak_local_maximum': expected_truth['weak_single_transposition_local_maximum']})
    assert audit['exact_neighbor_checks'] == report['neighbors_examined'] == 54448
    assert sha(ROOT / 'results/increment_entropy.json') == RESULT_HASH
    assert sha(ROOT / 'results/increment_entropy_audit.json') == AUDIT_HASH
    output = ROOT / 'results/entropy_neighborhood_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: all54448exact neighborhoods,378tiny states,source/key/gauge/extrema/count/digest checks')
    print('Plant diagnoses:', audit['plants'])
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
