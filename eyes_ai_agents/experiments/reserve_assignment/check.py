"""N41 independent mechanics, occurrence costs, integer optimality/replay audit.

No fitter, producer, token-builder or Hungarian backend is imported.
"""
import hashlib
import itertools
import json
import random
import re
import unicodedata
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026102841
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def physical(selectors, initial):
    n = len(initial)
    positions = [initial.index(c) for c in range(n)]
    raw = []
    for h in selectors:
        chosen, old_top = positions.index(h), positions.index(0)
        positions[chosen], positions[old_top] = 0, h
        raw.append(chosen)
        positions = [0 if p == 0 else 1 + p % (n - 1) for p in positions]
    return raw


def physical_decode(raw, initial):
    n = len(initial)
    positions = [initial.index(c) for c in range(n)]
    selectors = []
    for c in raw:
        h = positions[c]
        old_top = positions.index(0)
        positions[c], positions[old_top] = 0, h
        selectors.append(h)
        positions = [0 if p == 0 else 1 + p % (n - 1) for p in positions]
    return selectors


def occurrences(raw, H, n):
    labels = [c for c in range(n) if c != H]
    row_index = {c: i for i, c in enumerate(labels)}
    streams = {}
    for name, row in raw.items():
        # Inverse ownership: each TOKEN points to its currently attached card.
        attached = {token: token for token in labels}
        top, events = H, []
        for t, c in enumerate(row):
            if c == top:
                raise ValueError('ZERO_SELECTOR_REQUIRED')
            token = next(b for b, card in attached.items() if card == c)
            events.append((row_index[token], t % (n - 1)))
            attached[token] = top
            top = c
        streams[name] = events
    by_token = [[] for _ in labels]
    for events in streams.values():
        for b, t in events:
            by_token[b].append(t)
    anchor = min(range(n - 1), key=lambda b: (-len(set(by_token[b])), -len(by_token[b]), labels[b]))
    locked = sorted(set(by_token[anchor]))
    return labels, streams, by_token, anchor, locked


def cost_matrix(by_token, mask):
    m = len(by_token)
    allowed = np.zeros(m, dtype=bool)
    allowed[mask] = True
    matrix = np.zeros((m, m), dtype=np.int64)
    for b, times in enumerate(by_token):
        if times:
            indices = (np.arange(m)[:, None] + np.array(times)[None, :]) % m
            matrix[b] = np.count_nonzero(~allowed[indices], axis=1)
    return matrix


def certify(matrix, assignment):
    """Exact integer dual certificate via difference-graph shortest paths."""
    n = len(assignment)
    matrix = np.asarray(matrix, dtype=np.int64)
    assert matrix.shape == (n, n) and sorted(assignment) == list(range(n))
    row_at_column = [assignment.index(c) for c in range(n)]
    ordered = matrix[row_at_column]
    weights = ordered - ordered.diagonal()[:, None]
    potential = np.zeros(n, dtype=np.int64)
    for _ in range(n):
        updated = np.minimum(potential, (potential[:, None] + weights).min(axis=0))
        if np.array_equal(updated, potential):
            break
        potential = updated
    else:
        raise AssertionError('negative improving assignment cycle')
    dual_rows = np.array([matrix[i, c] - potential[c] for i, c in enumerate(assignment)])
    assert np.all(dual_rows[:, None] + potential[None, :] <= matrix)
    primal = sum(int(matrix[i, c]) for i, c in enumerate(assignment))
    assert primal == int(dual_rows.sum() + potential.sum())
    return primal


def replay(raw, H, fit, n=83, cap=26):
    labels, _, times, anchor, locked = occurrences(raw, H, n)
    assert fit['anchor'] == labels[anchor] and fit['locked'] == locked
    if len(locked) > cap:
        assert fit == {'status': 'UNKNOWN_BOUND', 'anchor': labels[anchor], 'locked': locked, 'restarts': [], 'assignments': 0}
        return 0
    assert fit['given_top_card'] == H and fit['labels'] == labels and fit['cap'] == cap
    assert fit['status'] in ('FINISHED', 'UNKNOWN_SAFETY_LIMIT')
    assert len(fit['restarts']) <= fit['requested_restarts']
    assert (len(fit['restarts']) == fit['requested_restarts']) == (fit['status'] == 'FINISHED')
    m, best = n - 1, None
    free_rows = [b for b in range(m) if b != anchor]
    for r, record in enumerate(fit['restarts']):
        seed = fit['seed'] + 1000 * r
        rng = random.Random(seed)
        mask = sorted(locked + rng.sample(sorted(set(range(m)) - set(locked)), cap - len(locked)))
        assert record['restart'] == r and record['seed'] == seed and record['initial_mask'] == mask
        assert len(record['history']) == fit['requested_iterations']
        checksum, prior = hashlib.sha256(), None
        for step, event in enumerate(record['history']):
            matrix = cost_matrix(times, mask)
            q = event['q']
            assert sorted(q) == list(range(m)) and q[anchor] == 0
            reduced = matrix[np.ix_(free_rows, list(range(1, m)))]
            optimal = certify(reduced, [q[b] - 1 for b in free_rows])
            assignment_error = optimal + int(matrix[anchor, 0])
            hist = [0] * m
            for b, timestamps in enumerate(times):
                for t in timestamps:
                    hist[(q[b] + t) % m] += 1
            unused = sorted(set(range(m)) - set(locked), key=lambda p: (-hist[p], p))
            mask = sorted(locked + unused[:cap - len(locked)])
            error = sum(hist[p] for p in range(m) if p not in mask)
            assert error <= assignment_error and (prior is None or assignment_error <= prior)
            prior = error
            expected = {'iteration': step, 'q': q, 'mask': mask, 'assignment_error': assignment_error,
                        'error': error, 'cost_sha256': digest(matrix.tolist()), 'histogram_sha256': digest(hist)}
            assert event == expected
            checksum.update((json.dumps(event, sort_keys=True, separators=(',', ':')) + '\n').encode())
            if best is None or error < best['error']:
                best = {'restart': r, 'iteration': step, 'error': error, 'q': q, 'mask': mask}
        assert checksum.hexdigest() == record['stream_sha256']
    assert fit['best'] == best
    assert fit['assignments'] == sum(len(r['history']) for r in fit['restarts'])
    return fit['assignments']


def resource():
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text = path.read_bytes().decode('utf-8-sig')
    a = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    b = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    letters = ''.join(c for c in unicodedata.normalize('NFC', text[a.end():b.start()]).lower() if 'a' <= c <= 'z')
    assert hashlib.sha256(letters.encode()).hexdigest() == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    return [ord(c) - 97 for c in letters]


def make_plant(index, values):
    offset = 200000 + 1200 * index
    passage = values[offset:offset + 1036]
    if len(passage) != 1036:
        return {'index': index, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT', 'available_cells': len(passage)}
    rng = random.Random(SEED + 100 + index)
    initial = rng.sample(range(83), 83)
    selectors = rng.sample(range(1, 83), 26)
    plain, raw, at = {}, {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = passage[at:at + length]
        raw[name] = physical([selectors[c] for c in plain[name]], initial)
        at += length
    return {'index': index, 'offset': offset, 'status': 'AVAILABLE', 'initial': initial,
            'selectors': selectors, 'plain': plain, 'raw': raw}


def diagnosis(plant, fit):
    H, raw, initial = plant['initial'][0], plant['raw'], plant['initial']
    labels, streams, _, anchor, _ = occurrences(raw, H, 83)
    # Anchor must be chosen from TRAINING, not the complete streams.
    prefix = {name: row[:2 * len(row) // 3] for name, row in raw.items()}
    _, _, _, anchor, _ = occurrences(prefix, H, 83)
    origin = initial.index(labels[anchor]) - 1
    true_q = [(initial.index(c) - 1 - origin) % 82 for c in labels]
    true_mask = sorted((h - 1 - origin) % 82 for h in plant['selectors'])
    selected = fit['best']
    output = {'given_top_card': H, 'exact_q_conditional_on_top': selected['q'] == true_q,
              'q_agreement_of82': sum(a == b for a, b in zip(selected['q'], true_q)),
              'true_q_sha256': digest(true_q), 'selected_q_sha256': digest(selected['q']),
              'true_mask': true_mask}
    for label, q, mask in (('selected', selected['q'], selected['mask']), ('truth', true_q, true_mask)):
        train, suffix = [0] * 82, [0] * 82
        for name, events in streams.items():
            boundary = len(prefix[name])
            for t, (token, residue) in enumerate(events):
                target = train if t < boundary else suffix
                target[(q[token] + residue) % 82] += 1
        hits = sum(suffix[p] for p in mask)
        output[label] = {'training_histogram': train, 'suffix_histogram': suffix,
                         'training_support': sum(c > 0 for c in train),
                         'training_errors': sum(c for p, c in enumerate(train) if p not in mask),
                         'suffix_hits': hits, 'suffix_total': sum(suffix), 'suffix_membership': hits / sum(suffix)}
    assert output['selected']['training_errors'] == selected['error']
    output['conditional_recovery_gate_passed'] = fit['status'] == 'FINISHED' and selected['error'] == 0 and output['exact_q_conditional_on_top'] and 10 * output['selected']['suffix_hits'] >= 9 * output['selected']['suffix_total']
    return output


def mechanics_gate():
    checksum = hashlib.sha256()
    cases = 0
    for initial in itertools.permutations(range(5)):
        H = initial[0]
        for selectors in itertools.product(range(1, 5), repeat=4):
            raw = physical(selectors, initial)
            labels, streams, _, _, _ = occurrences({'0': raw}, H, 5)
            predicted = [1 + (initial.index(labels[b]) - 1 + t) % 4 for b, t in streams['0']]
            assert predicted == list(selectors) == physical_decode(raw, initial)
            checksum.update((json.dumps([list(initial), list(selectors), raw, streams['0']], separators=(',', ':')) + '\n').encode())
            cases += 1
    assert cases == 30720
    rng = random.Random(SEED + 29000)
    negatives = []
    for _ in range(16):
        initial = rng.sample(range(5), 5)
        try:
            occurrences({'0': [initial[0]]}, initial[0], 5)
        except ValueError as error:
            assert str(error) == 'ZERO_SELECTOR_REQUIRED'
        else:
            raise AssertionError('selector0 negative accepted')
        negatives.append(initial)
    return {'cases': cases, 'records_sha256': checksum.hexdigest(),
            'zero_negatives': 16, 'negative_keys_sha256': digest(negatives)}


def matching_gate():
    rng, records = random.Random(SEED + 20000), []
    for i in range(128):
        n = 2 + i % 5
        matrix = [[rng.randint(0, 20) for _ in range(n)] for _ in range(n)]
        optimum = min(sum(matrix[r][c] for r, c in enumerate(p)) for p in itertools.permutations(range(n)))
        records.append([digest(matrix), optimum])
    return {'matrices': 128, 'records_sha256': digest(records)}


def cost_gate():
    rng, records = random.Random(SEED + 21000), []
    for i in range(128):
        initial = rng.sample(range(9), 9)
        active = rng.sample(range(1, 9), 3)
        selectors = {str(j): [rng.choice(active) for _ in range(12)] for j in range(3)}
        raw = {name: physical(row, initial) for name, row in selectors.items()}
        labels, streams, times, anchor, locked = occurrences(raw, initial[0], 9)
        trials = []
        for _ in range(8):
            q = [0] * 8
            for b, p in zip([b for b in range(8) if b != anchor], rng.sample(range(1, 8), 7)):
                q[b] = p
            mask = sorted(locked + rng.sample(sorted(set(range(8)) - set(locked)), 3 - len(locked)))
            matrix = cost_matrix(times, mask)
            direct = sum((q[b] + t) % 8 not in mask for row in streams.values() for b, t in row)
            assert direct == sum(int(matrix[b, p]) for b, p in enumerate(q))
            trials.append([q, mask, direct, digest(matrix.tolist())])
        records.append([digest(raw), labels[anchor], locked, trials])
    return {'fixtures': 128, 'direct_assignments': 1024, 'records_sha256': digest(records)}


def audit_preflight(report):
    assert report['schema'] == 'eyes-reserve-assignment-preflight-v1' and report['seed'] == SEED
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    gates = report['gates']
    assert gates['mechanics'] == mechanics_gate()
    assert gates['matching'] == matching_gate()
    assert gates['costs'] == cost_gate()
    rng = random.Random(SEED + 22000)
    assert len(gates['short']) == 32
    for i, entry in enumerate(gates['short']):
        initial = rng.sample(range(11), 11)
        active = rng.sample(range(1, 11), 4)
        selectors = {str(j): [rng.choice(active) for _ in range(25)] for j in range(3)}
        raw = {name: physical(row, initial) for name, row in selectors.items()}
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        fit = entry['fit']
        assert fit['seed'] == SEED + 23000 + i and fit['status'] == 'FINISHED'
        assert fit['requested_restarts'] == 3 and fit['requested_iterations'] == 7
        assert replay(raw, initial[0], fit, 11, 4) == 21
        if i == 0:
            first, firstH = raw, initial[0]
    for field, status, assignments in (('budget', 'FINISHED', 21), ('deadline', 'UNKNOWN_SAFETY_LIMIT', 0)):
        fit = gates[field]
        assert fit['seed'] == SEED + 24000 and fit['status'] == status
        assert fit['requested_restarts'] == 3 and fit['requested_iterations'] == 7
        assert replay(first, firstH, fit, 11, 4) == assignments
    return {'mechanical_cases': 30720, 'zero_negatives': 16, 'matching_oracles': 128,
            'cost_fixtures': 128, 'direct_assignments': 1024, 'short_streams': 32,
            'short_global_assignments': 672, 'budget_assignments': 21, 'deadline_unknown_preserved': True}


def invariances(plant):
    records = []
    for i in range(16):
        rng = random.Random(SEED + 30000 + 100 * plant['index'] + i)
        rename = rng.sample(range(83), 83)
        raw = {name: [rename[c] for c in row] for name, row in plant['raw'].items()}
        initial = [rename[c] for c in plant['initial']]
        coded = {name: physical_decode(row, initial) for name, row in raw.items()}
        assert coded == {name: [plant['selectors'][c] for c in row] for name, row in plant['plain'].items()}
        inverse = [rename.index(c) for c in range(83)]
        assert {name: [inverse[c] for c in row] for name, row in raw.items()} == plant['raw']
        records.append([i, digest(raw), digest(initial), digest(coded)])
    return {'count': 16, 'records_sha256': digest(records)}


def main():
    path = ROOT / 'results/reserve_assignment.json'
    output = ROOT / 'results/reserve_assignment_audit.json'
    assert not output.exists(), 'Preserve original N41 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-reserve-assignment-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open' and report['analysis_symbols_loaded'] == 1036
    assert report['conditional_true_initial_top_supplied'] is True
    assert report['Noita_fits'] == report['unknown_top_fits'] == report['translation_fits'] == report['language_fits'] == report['control_fits'] == 0
    assert report['run_status'] == 'finished;independent audit pending;known-top synthetic only'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['dependencies']['numpy']['version'] == '2.5.4'
    assert report['dependencies']['scipy']['version'] == '1.18.1'
    for dependency in report['dependencies'].values():
        assert sha(dependency['binary_path']) == dependency['binary_sha256']
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    preflight = json.loads((ROOT / 'results/reserve_assignment_preflight.json').read_text())
    preflight_summary = audit_preflight(preflight)
    values = resource()
    assert report['normalized_source_length'] == len(values)
    assert len(report['plants']) == len(report['input_availability']) == 8
    audit = {'schema': 'eyes-reserve-assignment-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'preflight': preflight_summary,
             'global_assignments_certified': 0, 'invariances_verified': 0, 'plants': [],
             'scope': 'Conditional known-top synthetic recovery only, not unknown-top/historical key or Noita text.'}
    for i, entry in enumerate(report['plants']):
        plant = make_plant(i, values)
        assert report['input_availability'][i] == {k: plant[k] for k in ('index', 'offset', 'status')}
        if plant['status'] != 'AVAILABLE':
            assert entry == plant
            audit['plants'].append({'index': i, 'status': plant['status']})
            continue
        raw, H = plant['raw'], plant['initial'][0]
        training = {name: row[:2 * len(row) // 3] for name, row in raw.items()}
        labels, _, times, _, _ = occurrences(training, H, 83)
        assert entry['index'] == i and entry['offset'] == plant['offset'] and entry['given_initial_top'] == H
        assert entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(training)
        assert entry['plain_sha256'] == digest(plant['plain'])
        assert entry['planted_key_sha256'] == digest({'initial': plant['initial'], 'selectors': plant['selectors']})
        assert entry['prefix_raw_coverage'] == sorted({c for row in training.values() for c in row})
        assert entry['unobserved_training_tokens'] == [labels[b] for b in range(82) if not times[b]]
        assert entry['invariances'] == invariances(plant)
        audit['invariances_verified'] += 16
        seen = sorted({c for row in raw.values() for c in row})
        if seen != list(range(83)):
            assert entry['status'] == 'UNKNOWN_COVERAGE' and entry['full_raw_coverage'] == seen and 'fit' not in entry
        else:
            fit = entry['fit']
            assert fit['status'] == entry['status']
            if fit['status'] != 'UNKNOWN_BOUND':
                assert fit['seed'] == SEED + 500 + i
                assert fit['requested_restarts'] == 8 and fit['requested_iterations'] == 50
            audit['global_assignments_certified'] += replay(training, H, fit)
            if fit.get('best') is not None:
                assert entry['diagnosis'] == diagnosis(plant, fit)
            else:
                assert 'diagnosis' not in entry
        audit['plants'].append({'index': i, 'status': entry['status'],
                                'conditional_recovery_gate_passed': entry.get('diagnosis', {}).get('conditional_recovery_gate_passed', False),
                                'q_agreement_of82': entry.get('diagnosis', {}).get('q_agreement_of82')})
        print('Independent integer-dual/iteration/diagnostic replay passed plant', i, entry['status'], flush=True)
    assert report['global_assignments'] == audit['global_assignments_certified'] <= 3200
    assert report['restarts'] == sum(len(p.get('fit', {}).get('restarts', [])) for p in report['plants']) <= 64
    gate = all(p['status'] == 'FINISHED' and p.get('diagnosis', {}).get('conditional_recovery_gate_passed', False) for p in report['plants'])
    assert report['conditional_capability_gate_passed'] == gate
    audit['conditional_capability_gate_passed'] = gate
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS:complete independent exact matching/mask/token/source/key/split/budget replay')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
