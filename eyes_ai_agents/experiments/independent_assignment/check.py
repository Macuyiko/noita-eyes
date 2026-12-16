"""Independent N38 inputs, backward assignment DP, literal-stream replay/audit.

Imports no producer, fitter, matrix builder or forward DP.
"""
import hashlib
import itertools
import json
import math
import random
import re
import unicodedata
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026102838
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def normalized(q):
    n = len(q)
    factor = next(a for a in range(1, n) if (q[1] - q[0]) * a % n == 1)
    return [(p - q[0]) * factor % n for p in q]


def resource():
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text = path.read_bytes().decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    text = unicodedata.normalize('NFC', text[start.end():end.start()]).lower()
    letters = ''.join(c for c in text if 'a' <= c <= 'z')
    assert hashlib.sha256(letters.encode()).hexdigest() == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    return [ord(c) - 97 for c in letters]


def make_plant(index, values):
    offset = 419000 + 1200 * index
    letters = values[offset:offset + 1036]
    if len(letters) != 1036:
        return {'index': index, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT',
                'available_cells': len(letters)}
    plain, at = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = letters[at:at + length]
        at += length
    rng = random.Random(SEED + 100 + index)
    q = [0] + rng.sample(range(1, 83), 82)
    increments = rng.sample(range(1, 83), 26)
    order = [q.index(i) for i in range(83)]
    raw = {}
    for name, letters in plain.items():
        wheel = deque(order)
        wheel.rotate(-order.index(0))
        raw[name] = []
        for letter in letters:
            wheel.rotate(-increments[letter])
            raw[name].append(wheel[0])
    return {'index': index, 'offset': offset, 'status': 'AVAILABLE', 'q': q,
            'increments': increments, 'plain': plain, 'raw': raw}


def split(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def literal_pairs(raw):
    pairs = []
    for row in raw.values():
        previous = 0
        for card in row:
            assert previous != card
            pairs.append((previous, card))
            previous = card
    return pairs


def counts_at(pairs, q):
    result = [0] * len(q)
    for left, right in pairs:
        result[(q[right] - q[left]) % len(q)] += 1
    assert result[0] == 0
    return result


def objective(counts):
    value = 1
    for count in counts:
        if count:
            value *= pow(count, count)
    return value


def backward_assignment(matrix):
    m = len(matrix)
    assert 0 < m <= 8 and all(len(row) == m and min(row) > 0 for row in matrix)
    transitions = 0

    @lru_cache(None)
    def solve(remaining):
        nonlocal transitions
        row = m - remaining.bit_count()
        if not remaining:
            return 1, ()
        best_value, best_path = 0, None
        for column in range(m):
            if remaining & (1 << column):
                transitions += 1
                value, path = solve(remaining ^ (1 << column))
                candidate = matrix[row][column] * value
                # Ascending columns and retaining first maximum implements ties.
                if candidate > best_value:
                    best_value, best_path = candidate, (column,) + path
        return best_value, best_path

    value, path = solve((1 << m) - 1)
    assert solve.cache_info().currsize == 1 << m
    assert transitions == m * (1 << (m - 1))
    return path, value, 1 << m, transitions


def oracle(matrix):
    best, path = 0, None
    for columns in itertools.permutations(range(len(matrix))):
        value = math.prod(matrix[i][c] for i, c in enumerate(columns))
        if value > best:
            best, path = value, columns
    return path, best, 1 << len(matrix), len(matrix) * (1 << (len(matrix) - 1))


def incident_lists(pairs, n):
    incoming, outgoing, neighbors = [[] for _ in range(n)], [[] for _ in range(n)], [set() for _ in range(n)]
    for x, y in pairs:
        incoming[y].append(x)
        outgoing[x].append(y)
        neighbors[x].add(y)
        neighbors[y].add(x)
    # Duplicate raw transitions remain explicit, unlike producer weighted edges.
    return incoming, outgoing, neighbors


def matrix_for(pairs, q, hist, block, incidence=None):
    assert 0 < len(block) <= 8 and len(block) == len(set(block))
    assert all(2 <= b < len(q) for b in block)
    members = set(block)
    assert not any(x in members and y in members for x, y in pairs), 'internal edge'
    incoming, outgoing, _ = incidence or incident_lists(pairs, len(q))
    slots = sorted(q[b] for b in block)
    matrix = []
    for b in block:
        row = []
        for v in slots:
            product = 1
            for x in incoming[b]:
                product *= hist[(v - q[x]) % len(q)] + 1
            for y in outgoing[b]:
                product *= hist[(q[y] - v) % len(q)] + 1
            row.append(product)
        matrix.append(row)
    return slots, matrix


def affected_weight(pairs, current_hist, q, block):
    members = set(block)
    return math.prod(current_hist[(q[y] - q[x]) % len(q)] + 1
                     for x, y in pairs if x in members or y in members)


def replay(raw, fit, n=83):
    pairs = literal_pairs(raw)
    incidence = incident_lists(pairs, n)
    neighbors = incidence[2]
    assert fit['status'] in ('FINISHED', 'UNKNOWN_SAFETY_LIMIT')
    assert len(fit['restarts']) <= fit['requested_restarts']
    if fit['status'] == 'FINISHED':
        assert len(fit['restarts']) == fit['requested_restarts']
    else:
        assert len(fit['restarts']) < fit['requested_restarts']
    for r, stored in enumerate(fit['restarts']):
        seed = fit['seed'] + 1000 * r
        rng = random.Random(seed)
        q = [0, 1] + rng.sample(range(2, n), n - 2)
        hist = counts_at(pairs, q)
        value = objective(hist)
        initial_q, initial_product = q.copy(), value
        checksum = hashlib.sha256()
        sizes, accepted_sizes, moved_sizes = Counter(), Counter(), Counter()
        states = transitions = 0
        for step in range(fit['requested_proposals_per_restart']):
            order = list(range(2, n))
            rng.shuffle(order)
            chosen = set()
            for b in order:
                if not neighbors[b].intersection(chosen):
                    chosen.add(b)
                    if len(chosen) == 8:
                        break
            block = sorted(chosen)
            slots, matrix = matrix_for(pairs, q, hist, block, incidence)
            columns, conditional, nstates, ntransitions = backward_assignment(matrix)
            candidate = q.copy()
            for i, b in enumerate(block):
                candidate[b] = slots[columns[i]]
            assert sorted(candidate) == list(range(n)) and candidate[:2] == [0, 1]
            assert conditional == affected_weight(pairs, hist, candidate, block)
            candidate_hist = counts_at(pairs, candidate)
            candidate_value = objective(candidate_hist)
            accepted = candidate_value > value
            moved = sum(x != y for x, y in zip(candidate, q))
            event = [step, block, slots, list(columns), str(conditional), candidate_hist, str(candidate_value), accepted]
            checksum.update((json.dumps(event, separators=(',', ':')) + '\n').encode())
            sizes[len(block)] += 1
            states += nstates
            transitions += ntransitions
            if accepted:
                accepted_sizes[len(block)] += 1
                moved_sizes[moved] += 1
                q, hist, value = candidate, candidate_hist, candidate_value
        expected = {'restart': r, 'seed': seed, 'initial_q': initial_q,
                    'initial_product': str(initial_product), 'q': q, 'histogram': hist,
                    'product': str(value), 'proposals': fit['requested_proposals_per_restart'],
                    'dp_states': states, 'dp_transitions': transitions,
                    'block_sizes': {str(k): v for k, v in sorted(sizes.items())},
                    'accepted_block_sizes': {str(k): v for k, v in sorted(accepted_sizes.items())},
                    'accepted_moved_labels': {str(k): v for k, v in sorted(moved_sizes.items())},
                    'proposal_stream_sha256': checksum.hexdigest()}
        assert stored == expected, ('restart replay mismatch', r)
    best = max(range(len(fit['restarts'])), key=lambda i: int(fit['restarts'][i]['product'])) if fit['restarts'] else None
    assert fit['selected_restart'] == best
    assert fit['q'] == (fit['restarts'][best]['q'] if best is not None else None)
    for field in ('proposals', 'dp_states', 'dp_transitions'):
        assert fit[field] == sum(r[field] for r in fit['restarts'])
    return fit['proposals']


def random_raw(rng, n, rows, length):
    result = {}
    for row in range(rows):
        previous, cards = 0, []
        for _ in range(length):
            card = rng.choice([x for x in range(n) if x != previous])
            cards.append(card)
            previous = card
        result[str(row)] = cards
    return result


def invariance_checks(plant):
    raw, q, increments = plant['raw'], plant['q'], plant['increments']
    n = len(q)
    pairs = literal_pairs(raw)
    hist = counts_at(pairs, q)
    records = []
    for j in range(16):
        rng = random.Random(SEED + 30000 + 100 * plant['index'] + j)
        renaming = [0] + rng.sample(range(1, n), n - 1)
        renamed = {name: [renaming[c] for c in row] for name, row in raw.items()}
        renamed_q = [0] * n
        for c in range(n):
            renamed_q[renaming[c]] = q[c]
        cq = normalized(renamed_q)
        factor = cq[renaming[q.index(1)]]
        # q0=0 for generated plant, so normalized q' is q times a factor.
        transformed_increments = [d * factor % n for d in increments]
        order = sorted(range(n), key=cq.__getitem__)
        decoded = {}
        for name, row in renamed.items():
            wheel = deque(order)
            wheel.rotate(-order.index(0))
            letters = []
            for c in row:
                increment = wheel.index(c)
                assert increment in transformed_increments
                letters.append(transformed_increments.index(increment))
                wheel.rotate(-increment)
            decoded[name] = letters
        assert decoded == plant['plain']
        new_hist = counts_at(literal_pairs(renamed), cq)
        assert all(new_hist[d * factor % n] == hist[d] for d in range(n))
        assert objective(new_hist) == objective(hist)
        # Inverse raw relabeling restores the exact streams and all copy/equality relations.
        inverse = [renaming.index(c) for c in range(n)]
        assert {name: [inverse[c] for c in row] for name, row in renamed.items()} == raw
        records.append({'index': j, 'raw_sha256': digest(renamed), 'q_sha256': digest(cq),
                        'increments_sha256': digest(transformed_increments), 'histogram': new_hist})
    return {'count': 16, 'records_sha256': digest(records)}


def diagnosis(plant, selected):
    raw = plant['raw']
    prefixes = split(raw)
    cq = normalized(plant['q'])
    # Build suffix edges with the TRUE preceding ciphertext, not a new reset.
    suffix_pairs = []
    for name, row in raw.items():
        boundary = len(prefixes[name])
        suffix_pairs.extend((row[i - 1], row[i]) for i in range(boundary, len(row)))
    prefix_pairs = literal_pairs(prefixes)
    out = {'exact_q': selected == cq, 'q_agreement': sum(a == b for a, b in zip(selected, cq)),
           'selected_q_sha256': digest(selected), 'true_q_sha256': digest(cq)}
    for label, q in (('selected', selected), ('truth', cq)):
        train_hist = counts_at(prefix_pairs, q)
        suffix_hist = counts_at(suffix_pairs, q)
        hits = sum(count for d, count in enumerate(suffix_hist) if train_hist[d])
        out[label] = {'training_histogram': train_hist, 'suffix_histogram': suffix_hist,
                      'training_support': sum(c > 0 for c in train_hist),
                      'suffix_support': sum(c > 0 for c in suffix_hist),
                      'training_product': str(objective(train_hist)), 'suffix_product': str(objective(suffix_hist)),
                      'suffix_hits': hits, 'suffix_total': sum(suffix_hist),
                      'suffix_membership': hits / sum(suffix_hist)}
    out['truth_minus_selected_training_nats'] = math.log(int(out['truth']['training_product'])) - math.log(int(out['selected']['training_product']))
    out['truth_minus_selected_suffix_nats'] = math.log(int(out['truth']['suffix_product'])) - math.log(int(out['selected']['suffix_product']))
    out['recovery_gate_passed'] = out['exact_q'] and out['selected']['training_support'] <= 26 and 10 * out['selected']['suffix_hits'] >= 9 * out['selected']['suffix_total']
    return out


def audit_preflight(report):
    assert report['schema'] == 'eyes-independent-assignment-preflight-v1' and report['seed'] == SEED
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    gates = report['gates']
    rng = random.Random(SEED + 20000)
    rows = []
    for i in range(80):
        m = 2 + i % 5 if i < 64 else 8
        matrix = [[rng.randint(1, 9) for _ in range(m)] for _ in range(m)]
        result = backward_assignment(matrix)
        assert result == oracle(matrix)
        rows.append([digest(matrix), list(result[0]), str(result[1]), result[2], result[3]])
    assert gates['matching'] == {'matrices': 80, 'size8_matrices': 16, 'records_sha256': digest(rows)}

    rng = random.Random(SEED + 21000)
    rows = []
    for i in range(100):
        raw = random_raw(rng, 17, 3, 40)
        q = [0, 1] + rng.sample(range(2, 17), 15)
        order = list(range(2, 17))
        rng.shuffle(order)
        pairs = literal_pairs(raw)
        neighbors = incident_lists(pairs, 17)[2]
        selected = set()
        for b in order:
            if not neighbors[b].intersection(selected):
                selected.add(b)
                if len(selected) == 8:
                    break
        block = sorted(selected)
        hist = counts_at(pairs, q)
        slots, matrix = matrix_for(pairs, q, hist, block)
        columns, value, _, _ = backward_assignment(matrix)
        assert backward_assignment(matrix) == oracle(matrix)
        candidate = q.copy()
        for b, c in zip(block, columns):
            candidate[b] = slots[c]
        assert affected_weight(pairs, hist, candidate, block) == value
        assignments = [[slots.index(q[b]) for b in block]]
        assignments += [rng.sample(range(len(block)), len(block)) for _ in range(5)]
        weights = []
        for columns in assignments:
            candidate = q.copy()
            for b, c in zip(block, columns):
                candidate[b] = slots[c]
            value = affected_weight(pairs, hist, candidate, block)
            assert value == math.prod(matrix[i][c] for i, c in enumerate(columns))
            weights.append(str(value))
        rows.append([digest(raw), q, block, digest(matrix), assignments, weights])
    assert gates['separability'] == {'fixtures': 100, 'assignments': 600, 'records_sha256': digest(rows)}

    rng = random.Random(SEED + 22000)
    rejected = []
    for i in range(16):
        raw = {'0': [2, 3, 4, 5, 6, 7, 8, 9, 10, 1, 2]}
        q = [0, 1] + rng.sample(range(2, 11), 9)
        pairs = literal_pairs(raw)
        try:
            matrix_for(pairs, q, counts_at(pairs, q), [2, 3])
        except AssertionError as error:
            assert str(error) == 'internal edge'
        else:
            raise AssertionError('internal edge accepted')
        rejected.append(digest(q))
    assert gates['internal_edge_negatives'] == {'count': 16, 'keys_sha256': digest(rejected)}

    rng = random.Random(SEED + 23000)
    assert len(gates['short_trajectories']) == 32
    for i, record in enumerate(gates['short_trajectories']):
        raw = random_raw(rng, 11, 3, 25)
        assert record['index'] == i and record['raw_sha256'] == digest(raw)
        fit = record['fit']
        assert fit['seed'] == SEED + 24000 + i and fit['status'] == 'FINISHED'
        assert fit['requested_restarts'] == 3 and fit['requested_proposals_per_restart'] == 9
        assert replay(raw, fit, 11) == 27
        if i == 0:
            first = raw
    fit = gates['budget_fixture']
    assert fit['seed'] == SEED + 25000 and fit['status'] == 'FINISHED'
    assert fit['requested_restarts'] == 3 and fit['requested_proposals_per_restart'] == 7
    assert replay(first, fit, 11) == 21
    fit = gates['deadline_fixture']
    assert fit['status'] == 'UNKNOWN_SAFETY_LIMIT' and fit['seed'] == SEED + 25000
    assert fit['requested_restarts'] == 3 and fit['requested_proposals_per_restart'] == 7
    assert replay(first, fit, 11) == 0
    assert gates['missing_label_coverage_rejected'] is True
    assert 11 not in {c for row in first.values() for c in row}
    return {'matching_oracles': 80, 'separability_fixtures': 100, 'internal_edge_negatives': 16,
            'short_trajectories': 32, 'short_proposals': 864, 'budget_fixture_proposals': 21,
            'deadline_unknown_preserved': True, 'coverage_negative_preserved': True}


def main():
    path = ROOT / 'results/independent_assignment.json'
    output = ROOT / 'results/independent_assignment_audit.json'
    assert not output.exists(), 'Preserve original N38 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-independent-assignment-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036
    assert report['Noita_fits'] == report['translation_fits'] == report['language_fits'] == report['control_fits'] == 0
    assert report['run_status'] == 'finished;independent audit pending;synthetic only'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    old_hashes = {'increment_entropy.json': 'b7c1b09f3cdd955b1fd930dc3e694386560c4d796db98db5e5814435757aaf4c',
                  'increment_entropy_audit.json': '9bcebb1544ae99f9fdb0dbc59baa42a171ae8abb06a9ac07e17ec49eb22d4afa',
                  'entropy_neighborhood.json': '75223077c3f692abd879d99cddea76db23290bab84f2293a7b38178e4804a78f',
                  'entropy_neighborhood_audit.json': '44990497ef2b6684b0bd82870189e1547a69b011984e00525ea5f703e79c4fe9'}
    for name, expected in old_hashes.items():
        assert sha(ROOT / 'results' / name) == expected
    preflight = json.loads((ROOT / 'results/independent_assignment_preflight.json').read_text())
    gates = audit_preflight(preflight)
    values = resource()
    assert report['normalized_source_length'] == len(values)
    audit = {'schema': 'eyes-independent-assignment-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'preflight': gates,
             'plants': [], 'proposals_replayed': 0, 'invariance_checks': 0,
             'scope': 'Synthetic recovery capability only; no Noita optimization, plaintext or cipher exclusion.'}
    assert len(report['plants']) == len(report['input_availability']) == 8
    for i, entry in enumerate(report['plants']):
        plant = make_plant(i, values)
        assert report['input_availability'][i] == {k: plant[k] for k in ('index', 'offset', 'status')}
        if plant['status'] != 'AVAILABLE':
            assert entry == plant
            audit['plants'].append({'index': i, 'status': plant['status']})
            continue
        raw, training = plant['raw'], split(plant['raw'])
        assert entry['index'] == i and entry['offset'] == plant['offset']
        assert entry['raw_sha256'] == digest(raw) and entry['plain_sha256'] == digest(plant['plain'])
        assert entry['prefix_sha256'] == digest(training)
        assert entry['planted_key_sha256'] == digest({'q': plant['q'], 'increments': plant['increments']})
        assert entry['canonical_q'] == normalized(plant['q'])
        seen = {c for row in training.values() for c in row}
        assert entry['prefix_coverage'] == sorted(seen)
        assert entry['unidentified_prefix_labels'] == sorted(set(range(83)) - {0} - seen)
        assert entry['invariances'] == invariance_checks(plant)
        audit['invariance_checks'] += 16
        full_seen = sorted({c for row in raw.values() for c in row})
        if full_seen != list(range(83)):
            assert entry['status'] == 'UNKNOWN_COVERAGE' and entry['full_coverage'] == full_seen
            assert 'fit' not in entry
        else:
            fit = entry['fit']
            assert entry['status'] == fit['status'] and fit['seed'] == SEED + 500 + i
            assert fit['requested_restarts'] == 8 and fit['requested_proposals_per_restart'] == 1000
            audit['proposals_replayed'] += replay(training, fit)
            if fit['q'] is not None:
                assert entry['diagnosis'] == diagnosis(plant, fit['q'])
            else:
                assert 'diagnosis' not in entry
        audit['plants'].append({'index': i, 'status': entry['status'],
                                'q_agreement': entry.get('diagnosis', {}).get('q_agreement'),
                                'recovery_gate_passed': entry.get('diagnosis', {}).get('recovery_gate_passed', False)})
        print('Independent replay passed plant', i, entry['status'], flush=True)
    for field in ('proposals', 'dp_states', 'dp_transitions'):
        assert report[field] == sum(p.get('fit', {}).get(field, 0) for p in report['plants'])
    assert report['proposals'] == audit['proposals_replayed'] <= 64000
    assert report['dp_states'] <= 16384000 and report['dp_transitions'] <= 65536000
    gate = all(p['status'] == 'FINISHED' and p.get('diagnosis', {}).get('recovery_gate_passed', False) for p in report['plants'])
    assert report['capability_gate_passed'] == gate
    audit['capability_gate_passed'] = gate
    audit['dp_states_verified'] = report['dp_states']
    audit['dp_transitions_verified'] = report['dp_transitions']
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: complete independent proposal/matching/acceptance/budget/key/source/suffix replay')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
