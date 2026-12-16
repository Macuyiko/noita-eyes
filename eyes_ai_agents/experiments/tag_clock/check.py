"""N75 independent source/score/mechanics/gate audit; imports no fitter/producer."""
import gzip
import hashlib
import itertools
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ALPHABET = 'abcdefghiklmnopqrstuvwxyz'
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
FIELDS = {'prefix_codes', 'prefix_lengths', 'quad', 'unigrams', 'start_seeds', 'fit_seeds', 'proposals'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i, r=0):
    return int.from_bytes(hashlib.sha256(f'N75|2026103075|{role}|{i}|{r}'.encode()).digest()[:4], 'big') & 0x7fffffff


def source(which):
    path, expected, original_hash = (
        ('experiments/homophonic_language/resources/en.txt', '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0', '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331')
        if which == 'holmes' else
        ('experiments/reserve_plaintext/resources/frankenstein.txt', '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42', '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'))
    assert which in ('holmes', 'frankenstein') and sha(ROOT / path) == expected
    text = (ROOT / path).read_text(encoding='utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M).end()
    stop = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M).start()
    original = ''.join(c for c in unicodedata.normalize('NFC', text[start:stop]).lower() if c in 'abcdefghijklmnopqrstuvwxyz')
    assert hashlib.sha256(original.encode()).hexdigest() == original_hash
    folded = original.translate(str.maketrans({'j': 'i'}))
    return [ALPHABET.index(c) for c in folded], {'path': path, 'raw_sha256': expected, 'original26_sha256': original_hash,
                                               'folded25_sha256': hashlib.sha256(folded.encode()).hexdigest(), 'length': len(folded)}


def model(training, a):
    tables = []
    for order in range(4):
        counts = np.zeros((a ** order, a))
        for t in range(order, len(training)):
            code = 0
            for p in training[t - order:t]:
                code = code * a + int(p)
            counts[code, training[t]] += 1
        if order == 0:
            probs = (counts + .5) / (len(training) + a * .5)
        else:
            lower = tables[-1].reshape((-1, a))
            probs = np.empty_like(counts)
            for row in range(len(counts)):
                probs[row] = (counts[row] + 20 * lower[row % len(lower)]) / (sum(counts[row]) + 20)
        tables.append(probs.ravel())
    return np.log(tables[3]), tables[0], tables


def transform(raw):
    codes, states = {}, {}
    for name, row in raw.items():
        states[name] = [sum(x // 25 for x in row[:t]) % 25 for t in range(len(row))]
        assert all(type(x) is int and 0 <= x <= 82 for x in row)
        codes[name] = [(x - 25 * (x // 25) + states[name][t]) % 25 for t, x in enumerate(row)]
    return codes, states


def transform_guard(raw, reported_codes):
    assert reported_codes == transform(raw)[0]


def encode(plain, key, rng):
    raw = {}
    assert sorted(key) == list(range(25))
    for name, row in plain.items():
        current, encoded, previous = 0, [], -1
        for p in row:
            residue = (key.index(p) - current) % 25
            choices = [x for x in range(residue, 83, 25) if x != previous]
            chosen = rng.choice(choices)
            encoded.append(chosen)
            current = (current + chosen // 25) % 25
            previous = chosen
        raw[name] = encoded
    return raw


def mechanics_guard(raw, plain, key):
    assert sorted(key) == list(range(25)) and list(raw) == list(plain)
    codes, states = transform(raw)
    inverse = {letter: slot for slot, letter in enumerate(key)}
    cells = 0
    for name, row in raw.items():
        assert len(row) == len(plain[name]) and all(a != b for a, b in zip(row, row[1:]))
        for t, (x, letter) in enumerate(zip(row, plain[name])):
            assert key[codes[name][t]] == letter
            payload = (inverse[letter] - states[name][t]) % 25
            assert 25 * (x // 25) + payload == x
            cells += 1
    return cells


def initial(counts, probabilities, start_seed, frequency=False):
    if not frequency:
        return random.Random(int(start_seed)).sample(list(range(len(counts))), len(counts))
    slots = sorted(range(len(counts)), key=lambda c: (-int(counts[c]), c))
    letters = sorted(range(len(probabilities)), key=lambda c: (-float(probabilities[c]), c))
    out = [None] * len(counts)
    for c, p in zip(slots, letters):
        out[c] = p
    return out


def rows_and_grams(data):
    rows = [list(map(int, row[:int(length)])) for row, length in zip(data['prefix_codes'], data['prefix_lengths'])]
    grams = [row[t:t + 4] for row in rows for t in range(len(row) - 3)]
    return rows, grams


def decoded_score(rows, quad, probabilities):
    a = len(probabilities)
    letters = [p for row in rows for p in row if p is not None and p >= 0]
    counts = np.bincount(np.array(letters, dtype=np.int64), minlength=a)
    gram_codes = []
    for row in rows:
        for t in range(len(row) - 3):
            gram = row[t:t + 4]
            if any(p is None or p < 0 for p in gram):
                continue
            code = 0
            for p in gram:
                code = a * code + p
            gram_codes.append(code)
    markov = float(np.sum(quad[np.array(gram_codes, dtype=np.int64)]))
    mono = -sum(int(count) * math.log(int(count) / (len(letters) * probabilities[p])) for p, count in enumerate(counts) if count)
    return {'total': markov + mono, 'markov': markov, 'monogram_prior': mono,
            'known_chars': len(letters), 'eligible_quads': len(gram_codes),
            'per_character': (markov + mono) / len(letters) if letters else None}


def score_key(rows, key, quad, probabilities):
    assert sorted(key) == list(range(len(probabilities)))
    return decoded_score([[key[c] for c in row] for row in rows], quad, probabilities)['total']


def input_guard(data):
    assert set(data) == FIELDS
    a = len(data['unigrams'])
    assert a > 1 and len(data['quad']) == a ** 4 and int(data['proposals']) > 0
    assert data['prefix_codes'].shape == (len(data['prefix_lengths']), max(data['prefix_lengths']))
    assert all(int(length) >= 4 for length in data['prefix_lengths'])
    assert len(data['start_seeds']) == len(data['fit_seeds']) > 0
    for row, length in zip(data['prefix_codes'], data['prefix_lengths']):
        assert all(0 <= c < a for c in row[:length]) and all(c == -1 for c in row[length:])


def cache_guard(key, grams, quad, scores, a):
    expected = [quad[((key[g[0]] * a + key[g[1]]) * a + key[g[2]]) * a + key[g[3]]] for g in grams]
    assert np.max(abs(np.asarray(expected) - scores)) < 1e-9


def score_guard(expected, reported):
    assert math.isfinite(reported) and abs(expected - reported) < 1e-6


def budget_guard(fit, data):
    assert fit['proposals'] == len(data['start_seeds']) * int(data['proposals'])
    assert len(fit['restarts']) == len(data['start_seeds'])
    assert all(r['proposals'] == int(data['proposals']) for r in fit['restarts'])


def prediction_rows(codes, key, seen):
    return {name: [key[c] if c in seen else None for c in row] for name, row in codes.items()}


def prediction_guard(codes, key, seen, reported):
    assert reported == prediction_rows(codes, key, seen)


def validate_fit(fit, data, replay=False):
    input_guard(data)
    budget_guard(fit, data)
    a, steps = len(data['unigrams']), int(data['proposals'])
    rows, _ = rows_and_grams(data)
    counts = Counter(c for row in rows for c in row)
    grams_array = np.array([row[t:t + 4] for row in rows for t in range(len(row) - 3)], dtype=np.int64)
    slot_counts = np.array([counts[c] for c in range(a)], dtype=np.int64)
    def direct_score(key):
        assert sorted(key) == list(range(a))
        mapped = np.asarray(key)[grams_array]
        codes = ((mapped[:, 0] * a + mapped[:, 1]) * a + mapped[:, 2]) * a + mapped[:, 3]
        letter_counts = np.zeros(a, dtype=np.int64)
        letter_counts[np.asarray(key)] = slot_counts
        prior = -sum(int(count) * math.log(int(count) / (sum(slot_counts) * data['unigrams'][p]))
                     for p, count in enumerate(letter_counts) if count)
        return float(np.sum(data['quad'][codes])) + prior
    assert fit['status'] == 'FINISHED_PREFIX_ONLY_BIJECTIVE_SUBSTITUTION_SEARCH_NOT_SOLUTION' and fit['alphabet_size'] == a
    assert fit['seen_slots'] == sorted(counts)
    expected_steps = list(range(1000, steps + 1, 1000))
    if not expected_steps or expected_steps[-1] != steps:
        expected_steps.append(steps)
    for i, r in enumerate(fit['restarts']):
        assert r['restart'] == i and r['start_seed'] == int(data['start_seeds'][i]) and r['fit_seed'] == int(data['fit_seeds'][i])
        assert r['initial_key'] == initial([counts[c] for c in range(a)], data['unigrams'], r['start_seed'], i == 0)
        for name in ('initial', 'best', 'final'):
            expected = direct_score(r[name + '_key'])
            score_guard(expected, r[name + '_score'])
        assert 0 <= r['best_step'] <= steps and 0 <= r['accepted'] <= steps
        assert [p['step'] for p in r['checkpoints']] == expected_steps
        previous_best, previous_accepted = r['initial_score'], 0
        for point in r['checkpoints']:
            for role in ('current', 'best'):
                expected = direct_score(point[role + '_key'])
                score_guard(expected, point[role + '_score'])
            assert point['best_score'] >= previous_best - 1e-6 and point['best_score'] >= point['current_score'] - 1e-6
            assert previous_accepted <= point['accepted'] <= point['step'] and re.fullmatch('[0-9a-f]{16}', point['schedule_checksum64'])
            previous_best, previous_accepted = point['best_score'], point['accepted']
        last = r['checkpoints'][-1]
        assert r['final_key'] == last['current_key'] and r['best_key'] == last['best_key']
        assert r['accepted'] == last['accepted'] and r['schedule_checksum64'] == last['schedule_checksum64']
        if replay:
            expected = short_replay(data, i)
            for field in ('best_key', 'final_key', 'best_step', 'accepted', 'schedule_checksum64'):
                assert r[field] == expected[field]
    chosen = min(range(len(fit['restarts'])), key=lambda i: (-fit['restarts'][i]['best_score'], i))
    assert fit['selected_restart'] == chosen and fit['key'] == fit['restarts'][chosen]['best_key']
    assert fit['prefix_score'] == fit['restarts'][chosen]['best_score']


def short_replay(data, restart):
    a, steps = len(data['unigrams']), int(data['proposals'])
    rows, grams = rows_and_grams(data)
    counts = Counter(c for row in rows for c in row)
    key = initial([counts[c] for c in range(a)], data['unigrams'], data['start_seeds'][restart], restart == 0)
    rng = np.random.RandomState(int(data['fit_seeds'][restart]))
    q = data['quad']
    mono = [[0.0] + [-n * math.log(n / (sum(counts.values()) * p)) for n in range(1, sum(counts.values()) + 1)] for p in data['unigrams']]
    cost = lambda g: float(q[((key[g[0]] * a + key[g[1]]) * a + key[g[2]]) * a + key[g[3]]])
    cached = [cost(g) for g in grams]
    total = 0.0
    for value in cached:
        total += value
    for c in range(a):
        total += mono[key[c]][counts[c]]
    best, best_key, best_step, accepted, checksum = total, key[:], 0, 0, 14695981039346656037
    for step in range(steps):
        first, second, uniform = int(rng.randint(a)), int(rng.randint(a - 1)), float(rng.random_sample())
        second += second >= first
        for value in (first + 1, second + 1, int(uniform * (1 << 53))):
            checksum = ((checksum ^ value) * 1099511628211) & ((1 << 64) - 1)
        old_a, old_b = key[first], key[second]
        delta = mono[old_b][counts[first]] + mono[old_a][counts[second]] - mono[old_a][counts[first]] - mono[old_b][counts[second]]
        key[first], key[second] = old_b, old_a
        affected_first = [i for i, g in enumerate(grams) if first in g]
        touched = affected_first + [i for i, g in enumerate(grams) if second in g and i not in affected_first]
        proposed = [cost(grams[i]) for i in touched]
        for i, value in zip(touched, proposed):
            delta += value - cached[i]
        temperature = 15 * math.exp(math.log(.5 / 15) * step / max(steps - 1, 1))
        if delta >= 0 or uniform < math.exp(delta / temperature):
            accepted += 1
            for i, value in zip(touched, proposed):
                cached[i] = value
            total += delta
            if total > best:
                best, best_key, best_step = total, key[:], step + 1
        else:
            key[first], key[second] = old_a, old_b
        if (step + 1) % 1000 == 0 or step + 1 == steps:
            # Same serial summation convention as the compiled evaluator.
            total = 0.0
            for g in grams:
                total += cost(g)
            for c in range(a):
                total += mono[key[c]][counts[c]]
            saved = key[:]
            key = best_key[:]
            best = 0.0
            for g in grams:
                best += cost(g)
            for c in range(a):
                best += mono[key[c]][counts[c]]
            key = saved
    return {'best_key': best_key, 'final_key': key, 'best_step': best_step, 'accepted': accepted,
            'schedule_checksum64': f'{checksum:016x}'}


def evaluate(raw, fit, quad, probabilities, plain=None):
    codes, states = transform(raw)
    key, seen = fit['key'], set(fit['seen_slots'])
    predicted = prediction_rows(codes, key, seen)
    suffix = [predicted[name][2 * len(raw[name]) // 3:] for name in raw]
    prefix = [predicted[name][:2 * len(raw[name]) // 3] for name in raw]
    full_witness = {name: [key[c] for c in row] for name, row in codes.items()}
    roundtrip = mechanics_guard(raw, full_witness, key)
    output = {'raw_sha256': digest(raw), 'codes_sha256': digest(codes), 'states_sha256': digest(states),
              'candidate_key_sha256': digest(key), 'predictions': predicted,
              'rendered_text': {name: ''.join(ALPHABET[p] if p is not None else '?' for p in row) for name, row in predicted.items()},
              'prefix_score': decoded_score(prefix, quad, probabilities), 'suffix_score': decoded_score(suffix, quad, probabilities),
              'constant_suffix_scores': [decoded_score([[p] * len(row) for row in suffix], quad, probabilities)['total'] for p in range(25)],
              'conditioned_compatibility_roundtrip_cells': roundtrip, 'accuracy': None}
    if plain is not None:
        correct, baseline, known, total = [0, 0], [0, 0], [0, 0], [0, 0]
        common = min(range(25), key=lambda p: (-sum(row.count(p) for row in plain.values()), p))
        for name, row in raw.items():
            cut = 2 * len(row) // 3
            for t in range(len(row)):
                part = int(t >= cut)
                correct[part] += predicted[name][t] == plain[name][t]
                baseline[part] += common == plain[name][t]
                known[part] += predicted[name][t] is not None
                total[part] += 1
        output['accuracy'] = {'correct': correct, 'constant_correct': baseline, 'known': known, 'counts': total,
                              'gate': all(c >= .9 * n and c > b for c, b, n in zip(correct, baseline, total)) and roundtrip == 1036}
    return output


def score_fixture(i):
    rng = random.Random(seed('score', i))
    training = [rng.randrange(5) for _ in range(300)]
    rows = [[rng.randrange(5) for _ in range(length)] for length in (12, 13, 14)]
    key = rng.sample(range(5), 5)
    first, second = rng.randrange(5), rng.randrange(4)
    second += second >= first
    return training, rows, key, first, second


def mechanics_fixture(i):
    rng = random.Random(seed('mechanics', i))
    key = rng.sample(range(25), 25)
    plain = {'A': [rng.randrange(25) for _ in range(100)]}
    return {'index': i, 'key': key, 'plain': plain, 'raw': encode(plain, key, rng)}


def short_data(i):
    training, rows, _, _, _ = score_fixture(i)
    quad, unigrams, _ = model(training, 5)
    grid = np.full((3, 14), -1, dtype=np.int64)
    for r, row in enumerate(rows):
        grid[r, :len(row)] = row
    return {'prefix_codes': grid, 'prefix_lengths': np.array([12, 13, 14], dtype=np.int64), 'quad': quad, 'unigrams': unigrams,
            'start_seeds': np.array([seed('short_start', i, r) for r in range(2)]),
            'fit_seeds': np.array([seed('short_fit', i, r) for r in range(2)]), 'proposals': 200}


def audit_preflight(pre):
    if 'preflight_resolution' in pre:
        assert pre['preflight_resolution'] == json.loads((ROOT / 'experiments/tag_clock/preflight_resolution.json').read_text())
        failure = json.loads((ROOT / 'results/tag_clock_preflight_failure.json').read_text())
        diagnostic = json.loads((ROOT / 'results/tag_clock_short_replay_diagnostic.json').read_text())
        for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'check.py', 'worker.py', 'run.py'):
            assert sha(ROOT / f'experiments/tag_clock/preflight_original/{name}') == failure['hashes_at_failure'][f'experiments/tag_clock/{name}']
        for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'worker.py'):
            assert sha(ROOT / f'experiments/tag_clock/{name}') == failure['hashes_at_failure'][f'experiments/tag_clock/{name}']
        assert len(diagnostic['cases']) == 32
        mismatches = [case for case in diagnostic['cases'] if case['mismatches']]
        assert len(mismatches) == 1 and mismatches[0]['fixture'] == 7 and mismatches[0]['restart'] == 0
        assert mismatches[0]['mismatches'] == {'best_step': {'producer': 64, 'checker': 0}}
        assert all(case['producer_best_literal_score'] == case['checker_best_literal_score'] and
                   case['producer_final_literal_score'] == case['checker_final_literal_score'] for case in diagnostic['cases'])
    assert len(pre['mechanics']) == len(pre['score_fixtures']) == 128 and len(pre['short_replays']) == 16
    for i, record in enumerate(pre['mechanics']):
        assert record == mechanics_fixture(i)
        assert mechanics_guard(record['raw'], record['plain'], record['key']) == 100
    for i, record in enumerate(pre['score_fixtures']):
        training, rows, key, first, second = score_fixture(i)
        quad, unigrams, _ = model(training, 5)
        assert record['index'] == i and record['key'] == key and record['swap'] == [first, second]
        before = score_key(rows, key, quad, unigrams)
        changed = key[:]
        changed[first], changed[second] = changed[second], changed[first]
        after = score_key(rows, changed, quad, unigrams)
        assert abs(before - record['before']) < 1e-9 and abs(after - record['after']) < 1e-9
        assert abs(after - before - record['delta']) < 1e-9
        if i < 32:
            assert len(record['complete_key_scores']) == 120
            for permutation, value in zip(itertools.permutations(range(5)), record['complete_key_scores']):
                assert abs(score_key(rows, list(permutation), quad, unigrams) - value) < 1e-9
    for i, fit in enumerate(pre['short_replays']):
        validate_fit(fit, short_data(i), replay=True)
    assert pre['negative_fixtures'] == negatives()


def negatives():
    output = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            output.append(name)
            return
        raise AssertionError(name + ' accepted')
    raw = {'A': [25, 51, 2]}
    wrong = {'A': [1, 4, 5]}
    reject('wrong_state_update', lambda: transform_guard(raw, wrong))
    reject('illegal_carrier', lambda: mechanics_guard({'A': [83]}, {'A': [8]}, list(range(25))))
    data = short_data(0)
    rows, grams = rows_and_grams(data)
    key = list(range(5))
    reject('nonbijective_key', lambda: score_key(rows, [0] * 5, data['quad'], data['unigrams']))
    value = score_key(rows, key, data['quad'], data['unigrams'])
    reject('wrong_score', lambda: score_guard(value, value + 1))
    cache = np.array([data['quad'][((g[0] * 5 + g[1]) * 5 + g[2]) * 5 + g[3]] for g in grams])
    cache_guard(key, grams, data['quad'], cache, 5)
    cache[0] += 1
    reject('wrong_cache', lambda: cache_guard(key, grams, data['quad'], cache, 5))
    reject('truth_in_worker_input', lambda: input_guard(data | {'plain': [0]}))
    reject('wrong_budget', lambda: budget_guard({'proposals': 0, 'restarts': []}, data))
    reject('unseen_fill_as_prediction', lambda: prediction_guard({'A': [0, 1, 2]}, list(range(25)), {0, 1}, {'A': [0, 1, 2]}))
    return output


def positive(i, holmes, frankenstein):
    if i < 2:
        start = len(holmes) * 8 // 10 + i * 3000
        values = holmes[start:start + 1036]
    else:
        start = 240000 + (i - 2) * 10000
        values = frankenstein[start:start + 1036]
    assert len(values) == 1036
    plain, cursor = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = list(map(int, values[cursor:cursor + length]))
        cursor += length
    key = random.Random(seed('key', i)).sample(list(range(25)), 25)
    raw = encode(plain, key, random.Random(seed('carrier', i)))
    return {'index': i, 'key': key, 'key_sha256': digest(key), 'plain': plain, 'plain_sha256': digest(plain),
            'raw': raw, 'raw_sha256': digest(raw)}


def audit_entry(entry, fixture, quad, unigrams):
    for field in ('fixture', 'worker_input', 'fit'):
        assert sha(ROOT / entry[field]) == entry[field + '_sha256']
    saved = json.loads(gzip.decompress((ROOT / entry['fixture']).read_bytes()))
    assert saved == fixture
    with np.load(ROOT / entry['worker_input'], allow_pickle=False) as d:
        data = {k: d[k].copy() for k in d.files}
    input_guard(data)
    assert np.array_equal(data['quad'], quad) and np.array_equal(data['unigrams'], unigrams)
    assert int(data['proposals']) == 250000
    assert np.array_equal(data['start_seeds'], [seed('start', entry['index'], r) for r in range(8)])
    assert np.array_equal(data['fit_seeds'], [seed('fit', entry['index'], r) for r in range(8)])
    codes, _ = transform(fixture['raw'])
    assert data['prefix_lengths'].tolist() == [2 * length // 3 for length in LENGTHS]
    for r, name in enumerate(NAMES):
        n = int(data['prefix_lengths'][r])
        assert data['prefix_codes'][r, :n].tolist() == codes[name][:n]
    transform_guard({name: row[:2 * len(row) // 3] for name, row in fixture['raw'].items()},
                    {name: data['prefix_codes'][r, :int(data['prefix_lengths'][r])].tolist() for r, name in enumerate(NAMES)})
    fit = json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes()))
    assert fit['worker_input_sha256'] == entry['worker_input_sha256']
    validate_fit(fit, data)
    evaluation = evaluate(fixture['raw'], fit, quad, unigrams, fixture.get('plain'))
    assert entry['evaluation'] == evaluation
    prediction_guard(codes, fit['key'], set(fit['seen_slots']), entry['evaluation']['predictions'])
    return evaluation


def controls(raw):
    mask_path = ROOT / 'results/conditional_gap.json'
    old_path = ROOT / 'results/joint_reserve_language.json'
    assert sha(mask_path) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    assert sha(old_path) == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    pinned = json.loads(mask_path.read_text())['mask_fixed_indices']
    expected = json.loads(old_path.read_text())['raw_control_metadata']
    output = []
    for i in range(16):
        k = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{i}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng, candidate = random.Random(k), {}
        for name in NAMES:
            row = raw[name]
            cut = 2 * len(row) // 3
            prefix, suffix = Counter(row[:cut]), Counter(row[cut:])
            fixed = {row[t] for t in pinned[name]}
            signatures = sorted({(prefix[x], suffix[x]) for x in range(83) if x not in fixed})
            mapping = list(range(83))
            for signature in signatures:
                group = [x for x in range(83) if x not in fixed and (prefix[x], suffix[x]) == signature]
                for x, y in zip(group, rng.sample(group, len(group))):
                    mapping[x] = y
            candidate[name] = [mapping[x] for x in row]
            assert Counter(candidate[name][:cut]) == prefix and Counter(candidate[name][cut:]) == suffix
            assert all(candidate[name][t] == row[t] for t in pinned[name])
            assert all(a != b for a, b in zip(candidate[name], candidate[name][1:]))
        assert digest(candidate) == expected[i]['raw_sha256']
        output.append(candidate)
    return output


def load_and_audit_base(index):
    for name, h in index['hashes'].items():
        assert sha(ROOT / name) == h
    pre = json.loads((ROOT / 'results/tag_clock_preflight.json').read_text())
    for name, h in pre['hashes'].items():
        assert sha(ROOT / name) == h
    audit_preflight(pre)
    holmes, h_info = source('holmes')
    book, b_info = source('frankenstein')
    assert pre['sources'] == {'holmes': h_info, 'frankenstein': b_info}
    expected_quad, expected_unigrams, tables = model(holmes[:len(holmes) * 7 // 10], 25)
    with np.load(ROOT / 'results/tag_clock_model.npz', allow_pickle=False) as d:
        assert set(d.files) == {'quad', 'unigrams'}
        quad, unigrams = d['quad'].copy(), d['unigrams'].copy()
    assert len(quad) == 390625 and np.max(abs(quad - expected_quad)) < 2e-14
    assert np.max(abs(unigrams - expected_unigrams)) < 2e-14
    assert all(np.max(abs(table.reshape((-1, 25)).sum(axis=1) - 1)) < 1e-12 for table in tables)
    return holmes, book, quad, unigrams


def audit_calibration(index):
    assert index['status'] == 'FROZEN_FOUR_PLANT_CALIBRATION_PENDING_INDEPENDENT_ADMISSION'
    holmes, book, quad, unigrams = load_and_audit_base(index)
    assert len(index['tests']) == 4
    gates = []
    for i, entry in enumerate(index['tests']):
        fixture = positive(i, holmes, book)
        assert entry['index'] == i and entry['kind'] == 'positive'
        assert mechanics_guard(fixture['raw'], fixture['plain'], fixture['key']) == 1036
        evaluation = audit_entry(entry, fixture, quad, unigrams)
        assert evaluation['accuracy']['counts'] == [688, 348]
        gates.append(evaluation['accuracy']['gate'])
        print('Audited N75 calibration', i, evaluation['accuracy'], flush=True)
    assert index['all_positive_gates_pass'] == all(gates)
    return gates, quad, unigrams


def main():
    if '--calibration' in sys.argv:
        path = ROOT / 'results/tag_clock_calibration.json'
        index = json.loads(path.read_text())
        gates, _, _ = audit_calibration(index)
        output = ROOT / 'results/tag_clock_calibration_audit.json'
        assert not output.exists()
        output.write_text(json.dumps({'status': 'PASS_CALIBRATION_ARTIFACT_AUDIT_NOT_SOLUTION', 'calibration_sha256': sha(path),
                                     'checker_sha256': sha(__file__), 'positive_gates': gates, 'all_positive_gates_pass': all(gates),
                                     'calibration_fits': 4, 'proposals': 8000000, 'actual_or_control_fits_at_this_checkpoint': 0,
                                     'scope': 'Independent full source/model/input/key/checkpoint/score/unknown/prediction/recovery admission audit. Not unique historical key or meaning.'}, indent=2) + '\n')
        print('PASS N75 calibration audit', sha(output), 'gates', gates, flush=True)
        return
    path = ROOT / 'results/tag_clock.json'
    r = json.loads(path.read_text())
    for name, h in r['hashes'].items():
        assert sha(ROOT / name) == h
    for binding in r['libraries']['files']:
        assert sha(binding['path']) == binding['sha256']
    calibration_path = ROOT / 'results/tag_clock_calibration.json'
    calibration = json.loads(calibration_path.read_text())
    gates, quad, unigrams = audit_calibration(calibration)
    audit_path = ROOT / 'results/tag_clock_calibration_audit.json'
    admission = json.loads(audit_path.read_text())
    assert admission['calibration_sha256'] == sha(calibration_path) and admission['checker_sha256'] == sha(__file__)
    assert admission['positive_gates'] == gates and admission['all_positive_gates_pass'] == all(gates)
    assert admission['actual_or_control_fits_at_this_checkpoint'] == 0
    assert r['tests'][:4] == calibration['tests'] and r['all_positive_gates_pass'] == all(gates)
    if not all(gates):
        assert len(r['tests']) == 4 and r['status'] == 'STOPPED_RECOVERY_GATE_FAILED_NO_TARGET_FITS'
        assert r['actual_fits'] == r['control_fits'] == 0 and r['specificity'] is None
    else:
        assert r['status'] == 'FINISHED_TAG_CLOCK_TARGET_AND_CONTROLS_AUDIT_PENDING' and len(r['tests']) == 21
        assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
        corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
        assert list(corpus) == list(NAMES) and tuple(map(len, corpus.values())) == LENGTHS
        cases = [{'index': 4, 'kind': 'actual', 'raw': corpus}]
        cases += [{'index': 5 + i, 'kind': 'raw-control', 'control_index': i, 'raw': raw} for i, raw in enumerate(controls(corpus))]
        for entry, fixture in zip(r['tests'][4:], cases):
            assert entry['index'] == fixture['index'] and entry['kind'] == fixture['kind']
            audit_entry(entry, fixture, quad, unigrams)
            print('Audited N75 actual/control', entry['index'], flush=True)
        fits = [json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes())) for entry in r['tests'][4:]]
        available = all(len(fit['seen_slots']) == 25 for fit in fits)
        assert r['specificity']['available_all25_prefix_slots_on_all17'] == available
        if available:
            actual = r['tests'][4]['evaluation']['suffix_score']['total']
            controls_scores = [entry['evaluation']['suffix_score']['total'] for entry in r['tests'][5:]]
            assert r['specificity']['actual_suffix_beats_controls_count'] == sum(actual > value for value in controls_scores)
            assert r['specificity']['actual_suffix_beats_constant'] == (actual > max(r['tests'][4]['evaluation']['constant_suffix_scores']))
        assert r['actual_fits'] == 1 and r['control_fits'] == 16
    total = len(r['tests']) * 2000000
    assert r['total_proposals'] == total <= 42000000 and r['HTTP_requests'] == 0 and r['analysis_cells_loaded'] == 1036
    output = ROOT / 'results/tag_clock_audit.json'
    assert not output.exists()
    output.write_text(json.dumps({'status': 'PASS_TAG_CLOCK_SOURCE_PREFIX_KEY_GATE_AND_PREDICTION_AUDIT_NOT_SOLUTION',
                                 'result_sha256': sha(path), 'calibration_sha256': sha(calibration_path),
                                 'calibration_audit_sha256': sha(audit_path), 'checker_sha256': sha(__file__),
                                 'positive_gates': gates, 'actual_fits': r['actual_fits'], 'control_fits': r['control_fits'],
                                 'fits': len(r['tests']), 'proposals': total, 'specificity': r['specificity'],
                                 'scope': 'All checkpoint/retained keys and literal objectives, prefix input isolation, sources/model, gate admission, causal tag mechanics and UNKNOWN suffix mask. Short schedules fully replayed, not all full rejected proposals/global optimum/historical meaning.'}, indent=2) + '\n')
    print('PASS N75 full audit', sha(output), flush=True)


if __name__ == '__main__':
    main()
