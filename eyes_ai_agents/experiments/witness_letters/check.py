"""Independent N34 inverse-position, scalar-language and artifact audit."""
import hashlib
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 2026102834
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inverse_decode(raw, initial, operations):
    n = len(initial)
    assert sorted(initial) == list(range(n))
    assert all(sorted(row) == list(range(n)) for row in operations)
    heads = {row[0]: s for s, row in enumerate(operations)}
    assert len(heads) == len(operations)
    inverse = [[row.index(i) for i in range(n)] for row in operations]
    result = {}
    for name, values in raw.items():
        position = [initial.index(c) for c in range(n)]
        decoded = []
        for i, c in enumerate(values):
            s = heads.get(position[c])
            if s is None:
                raise ValueError((name, i, 'UNAVAILABLE_OPERATION'))
            decoded.append(s)
            position = [inverse[s][p] for p in position]
            assert position[c] == 0
        result[name] = decoded
    return result


def forward(symbols, initial, operations):
    result = {}
    for name, values in symbols.items():
        position = [initial.index(c) for c in range(len(initial))]
        raw = []
        for s in values:
            inverse = [operations[s].index(i) for i in range(len(initial))]
            position = [inverse[p] for p in position]
            raw.append(position.index(0))
        result[name] = raw
    return result


def rebuild_language():
    raw = (ROOT / 'experiments/homophonic_language/resources/en.txt').read_bytes().decode('utf-8-sig')
    lines = raw.splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.startswith('*** START OF ')) + 1
    end = next(i for i, line in enumerate(lines) if line.startswith('*** END OF '))
    body = unicodedata.normalize('NFC', ''.join(lines[start:end])).lower()
    body = ''.join(c for c in body if c in 'abcdefghijklmnopqrstuvwxyz')
    assert hashlib.sha256(body.encode()).hexdigest() == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    values = [ord(c) - 97 for c in body]
    train = values[:len(values) * 7 // 10]
    assert len(train) == 302023
    counts = []
    for width in (1, 2, 3, 4):
        frequencies = Counter(tuple(train[i:i + width]) for i in range(len(train) - width + 1))
        data = np.zeros((26,) * width, dtype=np.float64)
        for gram, count in frequencies.items():
            data[gram] = count
        counts.append(data)
    p1 = (counts[0] + .5) / (len(train) + .5 * 26)
    p2 = (counts[1] + 20 * p1[None, :]) / (counts[1].sum(axis=-1)[:, None] + 20)
    p3 = (counts[2] + 20 * p2[None, :, :]) / (counts[2].sum(axis=-1)[:, :, None] + 20)
    p4 = (counts[3] + 20 * p3[None, :, :, :]) / (counts[3].sum(axis=-1)[:, :, :, None] + 20)
    scores = np.log(p4).ravel()
    return {'unigrams': p1, 'quad_scores': scores, 'values': values, 'alphabet': 'abcdefghijklmnopqrstuvwxyz',
            'model_sha256': hashlib.sha256(scores.astype('<f8').tobytes() + p1.astype('<f8').tobytes()).hexdigest(),
            'normalized_sha256': hashlib.sha256(body.encode()).hexdigest()}


def scalar_score(raw, key, language):
    letters = [[key[c] for c in row] for row in raw.values()]
    counts = Counter(c for row in letters for c in row)
    length = sum(map(len, letters))
    markov = 0.
    windows = 0
    for row in letters:
        for a, b, c, d in zip(row, row[1:], row[2:], row[3:]):
            markov += float(language['quad_scores'][((a * 26 + b) * 26 + c) * 26 + d])
            windows += 1
    kl = sum(count * math.log(count / (length * float(language['unigrams'][letter]))) for letter, count in counts.items())
    return {'total': markov - kl, 'markov': markov, 'monogram_prior': -kl,
            'chars': length, 'windows': windows, 'per_character': (markov - kl) / length}


def parts(raw):
    training, suffix = {}, {}
    for name, row in raw.items():
        cut = 2 * len(row) // 3
        training[name], suffix[name] = row[:cut], row[cut:]
    return training, suffix


def replay_kernel(raw, start, language, first, other, uniforms):
    key = list(start)
    current = scalar_score(raw, key, language)['total']
    best, selected = current, key.copy()
    accepted = count = 0
    for j, (a, b, uniform) in enumerate(zip(first, other, uniforms)):
        a, b = int(a), int(b)
        candidate = key.copy()
        candidate[a], candidate[b] = candidate[b], candidate[a]
        value = scalar_score(raw, candidate, language)['total']
        temperature = 15 * ((.5 / 15) ** (j / max(1, len(first) - 1)))
        delta = value - current
        count += 1
        if delta >= 0 or uniform < math.exp(delta / temperature):
            key, current = candidate, value
            accepted += 1
            if value > best:
                best, selected = value, key.copy()
    return [selected, best, accepted, count, key, current]


def schedule(seed, count):
    state = np.random.RandomState(seed)
    first = state.randint(0, 26, count).astype(np.int64)
    shifts = state.randint(1, 26, count)
    other = np.array([(int(a) + int(s)) % 26 for a, s in zip(first, shifts)], dtype=np.int64)
    return first, other, state.uniform(size=count)


def start_mapping(raw, probabilities, seed, restart):
    counts = Counter(c for row in raw.values() for c in row)
    left = sorted(range(26), key=lambda c: (-counts[c], c))
    right = sorted(range(26), key=lambda c: (-probabilities[c], c))
    mapping = dict(zip(left, right))
    key = [int(mapping[i]) for i in range(26)]
    if restart:
        rng = random.Random(seed)
        for _ in range(12):
            a, b = rng.sample(range(26), 2)
            key[a], key[b] = key[b], key[a]
    return key


def close_scores(left, right):
    assert left.keys() == right.keys()
    for name, value in left.items():
        assert math.isclose(value, right[name], abs_tol=1e-6), (name, value, right[name])


def audit_fit(fit, raw, language, seed, restarts=8, proposals=250000, evaluated=True):
    assert fit['seed'] == seed and fit['restart_limit'] == restarts and fit['proposal_limit_per_restart'] == proposals
    assert fit['safety_seconds_before_restart'] == 600
    training, suffix = parts(raw)
    records = fit['restarts']
    for r, entry in enumerate(records):
        assert entry['index'] == r and entry['seed'] == seed + 1000 * r and 0 <= entry['started_seconds'] < 600
        start = start_mapping(training, language['unigrams'], entry['seed'], r)
        assert entry['start_mapping'] == start
        a, b, u = schedule(entry['seed'], proposals)
        assert entry['schedule_sha256'] == hashlib.sha256(a.astype('<i8').tobytes() + b.astype('<i8').tobytes() + u.astype('<f8').tobytes()).hexdigest()
        assert all(a != b) and entry['proposals'] == proposals and 0 <= entry['accepted'] <= proposals
        assert sorted(entry['mapping']) == sorted(entry['final_mapping']) == list(range(26))
        score = scalar_score(training, entry['mapping'], language)['total']
        assert math.isclose(score, entry['training_score'], abs_tol=1e-5)
        final_score = scalar_score(training, entry['final_mapping'], language)['total']
        assert math.isclose(final_score, entry['final_training_score'], abs_tol=1e-5)
        assert score >= final_score - 1e-6
        assert score >= scalar_score(training, start, language)['total'] - 1e-6
        if proposals <= 37:
            expected = replay_kernel(training, start, language, a, b, u)
            assert expected[0] == entry['mapping'] and expected[4] == entry['final_mapping']
            assert expected[2:4] == [entry['accepted'], entry['proposals']]
    if fit['status'] == 'UNKNOWN_TIMEOUT':
        assert len(records) < restarts and fit['wall_seconds'] >= 600 and 'mapping' not in fit
        return {'status': 'UNKNOWN_TIMEOUT_RETAINED', 'proposals': sum(e['proposals'] for e in records)}
    assert fit['status'] == 'HEURISTIC_CANDIDATE' and len(records) == restarts
    best = max(range(restarts), key=lambda r: records[r]['training_score'])
    assert fit['selected_restart'] == best and fit['mapping'] == records[best]['mapping']
    assert fit['proposals'] == restarts * proposals
    if evaluated:
        assert fit['key_sha256'] == digest(fit['mapping'])
        close_scores(fit['training_score'], scalar_score(training, fit['mapping'], language))
        close_scores(fit['suffix_score'], scalar_score(suffix, fit['mapping'], language))
        expected = {name: ''.join(chr(97 + fit['mapping'][s]) for s in raw[name]) for name in NAMES}
        assert fit['frozen_text'] == expected
    return {'status': 'FROZEN_MAP_SCORE_VERIFIED', 'proposals': fit['proposals']}


def accuracy(symbols, mapping, plain):
    hits = [0, 0]
    sizes = [0, 0]
    for name, row in symbols.items():
        cut = len(row) * 2 // 3
        for i, s in enumerate(row):
            side = int(i >= cut)
            hits[side] += mapping[s] == plain[name][i]
            sizes[side] += 1
    return {'training': hits[0] / sizes[0], 'suffix': hits[1] / sizes[1]}


def regenerate_plant(i, language):
    offset = 302023 + 5000 + 7000 * i
    passage = language['values'][offset:offset + 1036]
    assert len(passage) == 1036
    plain, at = {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name], at = passage[at:at + n], at + n
    rng = random.Random(SEED + 100 + i)
    heads = rng.sample(range(1, 83), 26)
    rows = []
    for h in heads:
        rows.append([h] + rng.sample([c for c in range(83) if c != h], 82))
    letter_to_selector = rng.sample(range(26), 26)
    symbols = {name: [letter_to_selector[a] for a in row] for name, row in plain.items()}
    raw = forward(symbols, list(range(83)), rows)
    assert inverse_decode(raw, list(range(83)), rows) == symbols
    assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
    return offset, plain, symbols, raw, rows, letter_to_selector


def audit_gates(gates, language):
    assert gates['counts'] == {'tiny_mechanical_roundtrips': 64, 'unavailable_head_negatives': 64,
                               'swap_cache_checks': 100, 'short_kernel_replays': 32, 'budget_fixtures': 1,
                               'global_map_invariances': 16}
    for i in range(64):
        rng = random.Random(SEED + 200000 + i)
        n = 5 if i % 2 else 7
        heads = rng.sample(range(1, n), 3)
        ops = [[h] + rng.sample([c for c in range(n) if c != h], n - 1) for h in heads]
        plain = {'A': [rng.randrange(3) for _ in range(17)], 'B': [rng.randrange(3) for _ in range(19)]}
        assert inverse_decode(forward(plain, list(range(n)), ops), list(range(n)), ops) == plain
        try:
            inverse_decode({'A': [0]}, list(range(n)), ops)
        except ValueError:
            pass
        else:
            raise AssertionError('Unavailable head accepted')
    rng = random.Random(SEED + 300000)
    assert len(gates['cache_checks']) == 100
    for i, entry in enumerate(gates['cache_checks']):
        raw = {name: [rng.randrange(26) for _ in range(27 + j)] for j, name in enumerate(NAMES[:3])}
        key = rng.sample(range(26), 26)
        a, b = rng.sample(range(26), 2)
        assert entry['raw_sha256'] == digest(raw) and entry['mapping_sha256'] == digest(key)
        assert math.isclose(entry['before_score'], scalar_score(raw, key, language)['total'], abs_tol=1e-7)
        if i < 16:
            permutation = rng.sample(range(26), 26)
            renamed = {name: [permutation[s] for s in row] for name, row in raw.items()}
            adjusted = [key[permutation.index(t)] for t in range(26)]
            assert scalar_score(renamed, adjusted, language) == scalar_score(raw, key, language)
        key[a], key[b] = key[b], key[a]
        assert math.isclose(entry['after_score'], scalar_score(raw, key, language)['total'], abs_tol=1e-7)
    raw = {name: [rng.randrange(26) for _ in range(27 + j)] for j, name in enumerate(NAMES)}
    assert gates['budget_raw'] == raw
    audit_fit(gates['budget_fixture'], raw, language, SEED + 400000, restarts=3, proposals=37, evaluated=False)
    return gates['counts']


def main():
    path = ROOT / 'results/witness_letters.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-witness-letters-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_symbols'] == 688 and report['suffix_symbols'] == 348
    assert report['mechanical_key_fits'] == 0
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert report['hashes']['evidence/full_fit.json'] == 'b6f3b1c950d62f5523f3394a20126da6fe248b419c5407555946c5edde641932'
    assert report['hashes']['experiments/homophonic_language/resources/en.txt'] == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    witness = json.loads((ROOT / 'evidence/full_fit.json').read_text())
    selectors = inverse_decode(corpus, witness['initial_deck'], witness['operations'])
    assert forward(selectors, witness['initial_deck'], witness['operations']) == corpus
    assert selectors == witness['plaintexts'] == report['decoded_selectors'] and report['selector_sha256'] == digest(selectors)
    assert report['selector_counts'] == {str(k): v for k, v in sorted(Counter(c for row in selectors.values() for c in row).items())}
    assert witness['clipboard_sha256'] == '513ff22bf0bcb5822e3f8cc28463e03f82515e304240f9f426ff4d2daa1cb216'
    language = rebuild_language()
    assert report['language'] == {'mode': 'en_letters', 'model_sha256': language['model_sha256'],
                                  'normalized_sha256': language['normalized_sha256']}
    assert language['model_sha256'] == '9c1d7dd7a1940577214f599c1739480704e170f4383e36df09b2c881c92baad0'
    audit = {'schema': 'eyes-witness-letters-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'gates': audit_gates(report['gates'], language), 'full_plants': [], 'target_admitted': report['target_admitted'],
             'scope': 'Frozen-key letter hypothesis only; no historical authorship or unknown mechanical-key recovery.'}
    assert len(report['full_plants']) == 8
    for i, entry in enumerate(report['full_plants']):
        offset, plain, symbols, raw, ops, truth = regenerate_plant(i, language)
        assert entry['index'] == i and entry['offset'] == offset
        assert entry['raw_sha256'] == digest(raw) and entry['plaintext_sha256'] == digest(plain) and entry['selector_sha256'] == digest(symbols)
        assert entry['mechanical_key_sha256'] == digest(ops) and entry['letter_to_selector'] == truth and entry['letter_key_sha256'] == digest(truth)
        assert entry['unobserved_raw_labels'] == sorted(set(range(83)) - set(sum(raw.values(), [])))
        checked = audit_fit(entry['fit'], symbols, language, SEED + 500 + i)
        expected_accuracy = accuracy(symbols, entry['fit']['mapping'], plain) if entry['fit']['status'] == 'HEURISTIC_CANDIDATE' else None
        assert entry['accuracy'] == expected_accuracy
        passed = expected_accuracy is not None and min(expected_accuracy.values()) >= .9
        assert entry['passed'] == passed
        audit['full_plants'].append(dict(checked, accuracy=expected_accuracy, passed=passed))
    admitted = all(e['passed'] for e in report['full_plants'])
    assert report['target_admitted'] == admitted
    if admitted:
        audit['target'] = audit_fit(report['target'], selectors, language, SEED + 600)
        assert len(report['controls']) == 16 and report['run_status'] == 'finished;independent audit pending'
        audit['controls'] = []
        for i, entry in enumerate(report['controls']):
            rng = random.Random(SEED + 400 + i)
            permutations = {name: rng.sample(range(26), 26) for name in NAMES}
            symbols = {name: [permutations[name][s] for s in selectors[name]] for name in NAMES}
            assert entry['index'] == i and entry['permutations_sha256'] == digest(permutations) and entry['selector_sha256'] == digest(symbols)
            for name in NAMES:
                permutation = permutations[name]
                rows = [witness['operations'][permutation.index(t)] for t in range(26)]
                assert forward({name: symbols[name]}, witness['initial_deck'], rows)[name] == corpus[name]
                # Same within-panel equality pattern, not merely histogram counts.
                assert [permutation.index(s) for s in symbols[name]] == selectors[name]
            audit['controls'].append(audit_fit(entry['fit'], symbols, language, SEED + 700 + i))
        if report['target']['status'] == 'HEURISTIC_CANDIDATE' and all(e['fit']['status'] == 'HEURISTIC_CANDIDATE' for e in report['controls']):
            rank = sum(e['fit']['suffix_score']['total'] < report['target']['suffix_score']['total'] for e in report['controls'])
            assert report['target_strictly_beats_controls'] == rank
    else:
        assert report['controls'] == [] and 'target' not in report
        assert report['run_status'] == 'finished;capability gate incomplete;no target/control letter fits'
    audit['total_proposals'] = sum(entry['proposals'] for entry in audit['full_plants'])
    if admitted:
        audit['total_proposals'] += audit['target']['proposals'] + sum(e['proposals'] for e in audit['controls'])
    assert audit['total_proposals'] <= 50000000
    out = ROOT / 'results/witness_letters_audit.json'
    out.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: source/mechanical/inverse/scalar/key/schedule/selection/control audit')
    print('Target admitted:', admitted, '; proposals:', audit['total_proposals'])
    print('Audit SHA256:', sha(out))


if __name__ == '__main__':
    main()
