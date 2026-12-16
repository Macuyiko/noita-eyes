"""N70 independent scalar costs, replay, source and retained-artifact audit."""
import gzip
import hashlib
import itertools
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[2]
# Explicit canonical order, never dictionary-sorted.
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
INPUT_FIELDS = {'raw', 'lengths', 'logp', 'offsets', 'n', 'alphabet', 'cap', 'start_seeds', 'fit_seeds', 'sweeps'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i, r=0):
    return int.from_bytes(hashlib.sha256(f'N70|2026102970|{role}|{i}|{r}'.encode()).digest()[:4], 'big') & 0x7fffffff


def distance(z, n):
    return min(z % n, (-z) % n) ** 2


def groups(raw, lengths):
    out = np.full(raw.shape, -1, dtype=np.int64)
    for t in range(raw.shape[1]):
        present = []
        for r, length in enumerate(lengths):
            if t < length:
                c = int(raw[r, t])
                if c not in present:
                    present.append(c)
                out[r, t] = present.index(c)
    return out


def literal_indices(x, lengths, a):
    out = np.zeros_like(x)
    for r, length in enumerate(lengths):
        for t in range(length):
            for p in x[r, max(0, t - 3):t + 1]:
                out[r, t] = a * out[r, t] + p
    return out


def lm_score(x, lengths, lp, offsets, a):
    return sum(float(lp[int(offsets[min(t, 3)]) + sum(int(x[r, j]) * a ** (t - j) for j in range(max(0, t - 3), t + 1))])
               for r, length in enumerate(lengths) for t in range(length))


def lm_weights(x, g, lengths, t, lp, offsets, a):
    w = np.zeros((int(g[:, t].max()) + 1, a))
    for r, length in enumerate(lengths):
        if t >= length:
            continue
        for p in range(a):
            row = x[r].copy()
            row[t] = p
            w[g[r, t], p] += sum(float(lp[int(offsets[min(j, 3)]) + sum(int(row[k]) * a ** (j - k) for k in range(max(0, j - 3), j + 1))])
                                      for j in range(t, min(length, t + 4)))
    return w


def costs(raw, x, lengths, q, s, K, n, a, cap, t):
    cq, cs = np.zeros((n, n), dtype=np.int64), np.zeros((a, cap), dtype=np.int64)
    cp, g = np.zeros(n, dtype=np.int64), groups(raw, lengths)
    cl = np.zeros((int(g[:, t].max()) + 1, a), dtype=np.int64)
    for r, length in enumerate(lengths):
        for u in range(length):
            c, p = int(raw[r, u]), int(x[r, u])
            cq[c] += [distance(j + K[u] - s[p], n) for j in range(n)]
            cs[p] += [distance(q[c] + K[u] - j, n) for j in range(cap)]
        if t < length:
            c, p = int(raw[r, t]), int(x[r, t])
            cp += [distance(q[c] + k - s[p], n) for k in range(n)]
            cl[g[r, t]] += [distance(q[c] + K[t] - s[j], n) for j in range(a)]
    return cq, cs, cp, cl


def initial(raw, lengths, n, a, cap, start):
    rng = random.Random(int(start))
    q, s = np.array(rng.sample(range(n), n)), np.array(rng.sample(range(cap), a))
    K = np.array([rng.randrange(n) for _ in range(raw.shape[1])])
    g = groups(raw, lengths)
    x = np.full(raw.shape, -1, dtype=np.int64)
    for t in range(raw.shape[1]):
        letters = rng.sample(range(a), int(g[:, t].max()) + 1)
        for r, length in enumerate(lengths):
            if t < length:
                x[r, t] = letters[g[r, t]]
    return x, q, s, K


def state(raw, x, lengths, q, s, K, n, lp, offsets, a):
    lm = lm_score(x, lengths, lp, offsets, a)
    residuals = [distance(int(q[raw[r, t]]) + int(K[t]) - int(s[x[r, t]]), n)
                 for r, length in enumerate(lengths) for t in range(length)]
    D = sum(residuals)
    return {'P': x.tolist(), 'q': q.tolist(), 's': s.tolist(), 'K': K.tolist(), 'LM': lm, 'D': D,
            'mismatches': sum(d != 0 for d in residuals), 'fixed_score': lm - 2 * D}


def state_guard(payload, data):
    raw, lengths, n, a, cap = data['raw'], data['lengths'], int(data['n']), int(data['alphabet']), int(data['cap'])
    x, q, s, K = (np.array(payload[k], dtype=np.int64) for k in ('P', 'q', 's', 'K'))
    assert x.shape == raw.shape and sorted(q.tolist()) == list(range(n))
    assert s.shape == (a,) and len(set(s.tolist())) == a and all(0 <= value < cap for value in s)
    assert K.shape == (raw.shape[1],) and all(0 <= value < n for value in K)
    for r, length in enumerate(lengths):
        assert all(0 <= p < a for p in x[r, :length]) and all(p == -1 for p in x[r, length:])
    g = groups(raw, lengths)
    for t in range(raw.shape[1]):
        mapping = {}
        for r, length in enumerate(lengths):
            if t < length:
                group, p = int(g[r, t]), int(x[r, t])
                assert group not in mapping or mapping[group] == p
                mapping[group] = p
        assert len(set(mapping.values())) == len(mapping)
    expected = state(raw, x, lengths, q, s, K, n, data['logp'], data['offsets'], a)
    for k in ('D', 'mismatches'):
        assert payload[k] == expected[k]
    for k in ('LM', 'fixed_score'):
        assert math.isfinite(payload[k]) and abs(payload[k] - expected[k]) < 1e-7
    return expected


def input_guard(data):
    assert set(data) == INPUT_FIELDS
    assert int(data['n']) >= int(data['cap']) >= int(data['alphabet']) > 0
    assert np.array_equal(data['raw'].shape, [len(data['lengths']), max(data['lengths'])])
    assert int(data['sweeps']) >= 2 and len(data['start_seeds']) == len(data['fit_seeds']) > 0
    for r, length in enumerate(data['lengths']):
        assert all(0 <= c < int(data['n']) for c in data['raw'][r, :length])
        assert all(c == -1 for c in data['raw'][r, length:])


def counter_guard(fit, data):
    calls = int(data['sweeps']) * (data['raw'].shape[1] + 2)
    phases = int(data['sweeps']) * data['raw'].shape[1] * 2
    assert len(fit['restarts']) == len(data['start_seeds'])
    assert fit['assignment_calls'] == calls * len(fit['restarts'])
    assert fit['phase_enumerations'] == phases * len(fit['restarts'])
    for r in fit['restarts']:
        assert r['assignment_calls'] == calls and r['phase_enumerations'] == phases


def schedule_hash(data, restart):
    rng = np.random.RandomState(int(data['fit_seeds'][restart]))
    h = hashlib.sha256()
    g = groups(data['raw'], data['lengths'])
    n, a, cap, T = int(data['n']), int(data['alphabet']), int(data['cap']), data['raw'].shape[1]
    def draw(shape):
        u = rng.random_sample(shape)
        h.update(np.asarray(u, dtype='<f8').tobytes())
    for _ in range(int(data['sweeps'])):
        draw((n, n))
        draw((a, cap))
        order = rng.permutation(T)
        h.update(np.asarray(order, dtype='<i8').tobytes())
        for t in order:
            draw((n,))
            draw((int(g[:, t].max()) + 1, a))
            draw((n,))
    return h.hexdigest()


def validate_fit(fit, data, replay=False):
    assert fit['status'] == 'FINISHED_BLIND_JOINT_SOFT_CLOCK_SEARCH_NOT_SOLUTION'
    input_guard(data)
    counter_guard(fit, data)
    n, a, cap, sweeps = (int(data[k]) for k in ('n', 'alphabet', 'cap', 'sweeps'))
    assert (fit['n'], fit['alphabet'], fit['cap'], fit['sweeps']) == (n, a, cap, sweeps)
    for index, r in enumerate(fit['restarts']):
        assert r['restart'] == index and r['start_seed'] == int(data['start_seeds'][index]) and r['fit_seed'] == int(data['fit_seeds'][index])
        assert len(r['history']) == sweeps
        for name in ('initial', 'best', 'final'):
            state_guard(r[name], data)
        x, q, s, K = initial(data['raw'], data['lengths'], n, a, cap, r['start_seed'])
        expected = state(data['raw'], x, data['lengths'], q, s, K, n, data['logp'], data['offsets'], a)
        for k in ('P', 'q', 's', 'K', 'D', 'mismatches'):
            assert r['initial'][k] == expected[k]
        assert abs(r['initial']['LM'] - expected['LM']) < 1e-7
        best = min(range(sweeps), key=lambda k: (-r['history'][k]['fixed_score'], k))
        assert r['best_sweep'] == best
        for name, hindex in (('best', best), ('final', sweeps - 1)):
            for k in ('D', 'mismatches', 'LM', 'fixed_score'):
                assert r[name][k] == r['history'][hindex][k]
        for h in r['history']:
            assert type(h['D']) is int and h['D'] >= 0 and type(h['mismatches']) is int and 0 <= h['mismatches'] <= sum(data['lengths'])
            assert math.isfinite(h['LM']) and abs(h['fixed_score'] - (h['LM'] - 2 * h['D'])) < 1e-7
        assert r['schedule_sha256'] == schedule_hash(data, index)
        if replay:
            expected_r = short_replay(data, index)
            for name in ('initial', 'best', 'final'):
                for k in ('P', 'q', 's', 'K', 'D', 'mismatches'):
                    assert r[name][k] == expected_r[name][k]
                assert abs(r[name]['LM'] - expected_r[name]['LM']) < 1e-7
            assert r['best_sweep'] == expected_r['best_sweep']
            for h, expected_h in zip(r['history'], expected_r['history']):
                assert h['D'] == expected_h['D'] and h['mismatches'] == expected_h['mismatches'] and abs(h['LM'] - expected_h['LM']) < 1e-7
    chosen = min(range(len(fit['restarts'])), key=lambda i: (-fit['restarts'][i]['best']['fixed_score'], i))
    assert fit['selected_restart'] == chosen


def short_replay(data, restart):
    raw, lengths, lp, offsets = (data[k] for k in ('raw', 'lengths', 'logp', 'offsets'))
    n, a, cap, sweeps = (int(data[k]) for k in ('n', 'alphabet', 'cap', 'sweeps'))
    g = groups(raw, lengths)
    x, q, s, K = initial(raw, lengths, n, a, cap, data['start_seeds'][restart])
    first = state(raw, x, lengths, q, s, K, n, lp, offsets, a)
    rng = np.random.RandomState(int(data['fit_seeds'][restart]))
    def perturb(shape):
        return -np.log(-np.log(np.clip(rng.random_sample(shape), 1e-12, 1 - 1e-12)))
    best, best_sweep, history = None, None, []
    for sweep in range(sweeps):
        weight, temperature = .001 * 2000 ** (sweep / (sweeps - 1)), 4 * (.01 / 4) ** (sweep / (sweeps - 1))
        cq, _, _, _ = costs(raw, x, lengths, q, s, K, n, a, cap, 0)
        q = linear_sum_assignment(weight * cq - temperature * perturb((n, n)))[1]
        _, cs, _, _ = costs(raw, x, lengths, q, s, K, n, a, cap, 0)
        s = linear_sum_assignment(weight * cs - temperature * perturb((a, cap)))[1]
        for t in rng.permutation(raw.shape[1]):
            _, _, cp, _ = costs(raw, x, lengths, q, s, K, n, a, cap, int(t))
            K[t] = int(np.argmin(weight * cp - temperature * perturb((n,))))
            _, _, _, cl = costs(raw, x, lengths, q, s, K, n, a, cap, int(t))
            w = lm_weights(x, g, lengths, int(t), lp, offsets, a) - weight * cl
            letters = linear_sum_assignment(-(w + temperature * perturb(w.shape)))[1]
            for r, length in enumerate(lengths):
                if t < length:
                    x[r, t] = letters[g[r, t]]
            _, _, cp, _ = costs(raw, x, lengths, q, s, K, n, a, cap, int(t))
            K[t] = int(np.argmin(weight * cp - temperature * perturb((n,))))
        snap = state(raw, x, lengths, q, s, K, n, lp, offsets, a)
        history.append({k: snap[k] for k in ('LM', 'D', 'mismatches', 'fixed_score')})
        if best is None or snap['fixed_score'] > best['fixed_score']:
            best, best_sweep = snap, sweep
    return {'initial': first, 'best': best, 'final': snap, 'best_sweep': best_sweep, 'history': history}


def small_model(training, a):
    values, offsets = [], []
    for order in range(4):
        offsets.append(len(values))
        table = Counter(tuple(training[t - order:t + 1]) for t in range(order, len(training)))
        for context in itertools.product(range(a), repeat=order):
            counts = [table[context + (p,)] for p in range(a)]
            values.extend(math.log((count + .1) / (sum(counts) + .1 * a)) for count in counts)
    return np.array(values), np.array(offsets, dtype=np.int64)


def tiny(i):
    rng = random.Random(seed('tiny', i))
    training = [rng.randrange(3) for _ in range(120)]
    lengths = np.array([5 + (i + r) % 3 for r in range(2 + i % 2)], dtype=np.int64)
    raw = np.full((len(lengths), int(max(lengths))), -1, dtype=np.int64)
    for r, length in enumerate(lengths):
        for t in range(length):
            raw[r, t] = rng.randrange(7)
    return training, raw, lengths


def book():
    path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    text = path.read_text(encoding='utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M).end()
    stop = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M).start()
    normalized = ''.join(c for c in unicodedata.normalize('NFC', text[start:stop]).lower() if 'a' <= c <= 'z')
    assert len(normalized) == 332392 and hashlib.sha256(normalized.encode()).hexdigest() == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    return [ord(c) - 97 for c in normalized]


def generate(i, lp, offsets, source, control=False):
    rng = random.Random(seed('key', i))
    q, s = rng.sample(list(range(83)), 83), rng.sample(list(range(30)), 26)
    K = [rng.randrange(83)]
    for _ in range(136):
        K.append((K[-1] + rng.randint(30, 53)) % 83)
    plain = {}
    if i < 2:
        rng = random.Random(seed('plain', i))
        for name, length in zip(NAMES, LENGTHS):
            row = []
            for t in range(length):
                context = sum(p * 26 ** j for j, p in enumerate(reversed(row[-3:])))
                at = int(offsets[min(t, 3)]) + context * 26
                # Match Python choices using the same frozen floating weights.
                row.append(rng.choices(list(range(26)), weights=np.exp(lp[at:at + 26]), k=1)[0])
            plain[name] = row
    else:
        offset = 220000 + (i - 2) * 10000
        for name, length in zip(NAMES, LENGTHS):
            plain[name] = source[offset:offset + length]
            offset += length
    if control:
        rng = random.Random(seed('shuffle', i))
        for name in NAMES:
            row = plain[name]
            cut = 2 * len(row) // 3
            first, last = list(row[:cut]), list(row[cut:])
            rng.shuffle(first)
            rng.shuffle(last)
            plain[name] = first + last
    inverse = {position: raw for raw, position in enumerate(q)}
    raw = {name: [inverse[(s[p] - K[t]) % 83] for t, p in enumerate(plain[name])] for name in NAMES}
    return {'index': i + 4 * control, 'kind': 'control' if control else 'positive', 'q': q, 's': s, 'K': K,
            'plain': plain, 'raw': raw, 'key_sha256': digest({'q': q, 's': s, 'K': K}),
            'plain_sha256': digest(plain), 'raw_sha256': digest(raw)}


def accuracy(fixture, state):
    x = state['P']
    text = [p for name in NAMES for p in fixture['plain'][name]]
    constant = min(range(26), key=lambda p: (-text.count(p), p))
    correct, baseline, counts = [0, 0], [0, 0], [0, 0]
    for r, name in enumerate(NAMES):
        row = fixture['plain'][name]
        cut = 2 * len(row) // 3
        for t, p in enumerate(row):
            split = int(t >= cut)
            correct[split] += int(x[r][t] == p)
            baseline[split] += int(constant == p)
            counts[split] += 1
    q = state['q']
    normalize = lambda q: [((v - q[0]) * pow((q[1] - q[0]) % 83, -1, 83)) % 83 for v in q]
    q_matches = sum(a == b for a, b in zip(normalize(q), normalize(fixture['q'])))
    return {'correct': correct, 'baseline': baseline, 'counts': counts, 'full_correct': sum(correct),
            'normalized_q_matches': q_matches,
            'gate': sum(correct) >= .9 * 1036 and all(a > b for a, b in zip(correct, baseline)) and state['mismatches'] == 0}


def negatives():
    training, raw, lengths = tiny(0)
    lp, offsets = small_model(training, 3)
    data = {'raw': raw, 'lengths': lengths, 'logp': lp, 'offsets': offsets, 'n': 7, 'alphabet': 3, 'cap': 4,
            'start_seeds': np.array([seed('tiny_start', 0)]), 'fit_seeds': np.array([1]), 'sweeps': 3}
    x, q, s, K = initial(raw, lengths, 7, 3, 4, data['start_seeds'][0])
    snap = state(raw, x, lengths, q, s, K, 7, lp, offsets, 3)
    state_guard(snap, data)
    names = []
    def reject(name, function):
        try:
            function()
        except AssertionError:
            names.append(name)
            return
        raise AssertionError(name + ' accepted')
    def damage(k, value):
        changed = json.loads(json.dumps(snap))
        changed[k] = value
        state_guard(changed, data)
    reject('duplicate_q', lambda: damage('q', [0] * 7))
    reject('duplicate_and_out_of_cap_s', lambda: damage('s', [4, 4, 4]))
    reject('phase_with_false_residuals', lambda: damage('K', [(int(k) + 1) % 7 for k in K]))
    reject('wrong_LM', lambda: damage('LM', snap['LM'] + 1))
    reject('wrong_component_score', lambda: damage('fixed_score', snap['fixed_score'] + 1))
    badP = [row[:] for row in snap['P']]
    badP[1][0] = badP[0][0] if raw[1, 0] != raw[0, 0] else (badP[0][0] + 1) % 3
    reject('class_equality_or_inequality', lambda: damage('P', badP))
    reject('truth_in_worker_input', lambda: input_guard(data | {'plain': snap['P']}))
    fake = {'restarts': [{'assignment_calls': 0, 'phase_enumerations': 0}], 'assignment_calls': 0, 'phase_enumerations': 0}
    reject('wrong_budget', lambda: counter_guard(fake, data))
    return names


def audit_preflight(result):
    assert result['negative_fixtures'] == negatives()
    assert len(result['fixtures']) == 128 and len(result['short_replays']) == 16
    for i, record in enumerate(result['fixtures']):
        training, raw, lengths = tiny(i)
        lp, offsets = small_model(training, 3)
        x, q, s, K = initial(raw, lengths, 7, 3, 4, seed('tiny_start', i))
        t, g = i % raw.shape[1], groups(raw, lengths)
        assert record['index'] == i and record['raw'] == raw.tolist() and record['lengths'] == lengths.tolist()
        cq, cs, cp, cl = costs(raw, x, lengths, q, s, K, 7, 3, 4, t)
        assert record['q_cost'] == cq.tolist() and record['s_cost'] == cs.tolist()
        assert record['phase_cost'] == cp.tolist() and record['letter_cost'] == cl.tolist()
        assert np.max(abs(np.array(record['LM_weights']) - lm_weights(x, g, lengths, t, lp, offsets, 3))) < 1e-9
        if i < 32:
            rng = np.random.RandomState(seed('optima', i))
            shapes = ((7, 7), (3, 4), cl.shape, (7,))
            objects = [cq, cs, cl, cp]
            for name, shape, base in zip(('q', 's', 'letter', 'phase'), shapes, objects):
                noise = rng.random_sample(shape)
                objective = -base + noise
                if name == 'phase':
                    optimum = max(objective)
                    actual = objective[record['optima'][name]['assignment']]
                else:
                    optimum = max(sum(objective[row, col] for row, col in enumerate(assignment))
                                  for assignment in itertools.permutations(range(shape[1]), shape[0]))
                    assignment = record['optima'][name]['assignment']
                    assert len(set(assignment)) == len(assignment) == shape[0]
                    actual = sum(objective[row, col] for row, col in enumerate(assignment))
                assert abs(actual - optimum) < 1e-8 and abs(record['optima'][name]['objective'] - optimum) < 1e-8
    for i, record in enumerate(result['short_replays']):
        training, raw, lengths = tiny(i)
        lp, offsets = small_model(training, 3)
        data = {'raw': raw, 'lengths': lengths, 'logp': lp, 'offsets': offsets, 'n': 7, 'alphabet': 3, 'cap': 4,
                'start_seeds': np.array([seed('short_start', i, r) for r in range(2)]),
                'fit_seeds': np.array([seed('short_fit', i, r) for r in range(2)]), 'sweeps': 3}
        assert record['index'] == i
        validate_fit(record['fit'], data, replay=True)


def main():
    result_path = ROOT / 'results/joint_clock_blocks.json'
    r = json.loads(result_path.read_text())
    for name, h in r['hashes'].items():
        assert sha(ROOT / name) == h
    for binding in r['libraries']['files']:
        assert sha(binding['path']) == binding['sha256']
    assert r['status'] == 'FINISHED_BLIND_JOINT_CALIBRATION_AUDIT_PENDING'
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert [len(corpus[name]) for name in NAMES] == list(LENGTHS)
    pre = json.loads((ROOT / 'results/joint_clock_blocks_preflight.json').read_text())
    for name, h in pre['hashes'].items():
        assert sha(ROOT / name) == h
    audit_preflight(pre)
    assert sha(ROOT / 'results/column_language.json') == 'e2022b27a2643312c03e9784085cb5d480cca08583a80335bc94369e89f1671b'
    assert sha(ROOT / 'results/column_language_audit.json') == '2e7090d6d0ddac1b9f6ac59bd1bd3c13c4c7ae79ffa6ee0c62832f3befed7b4c'
    source = book()
    with np.load(ROOT / 'results/column_language_model.npz', allow_pickle=False) as d:
        lp, offsets = d['logp'], d['offsets']
    for order in range(4):
        probabilities = np.exp(lp[offsets[order]:offsets[order] + 26 ** (order + 1)]).reshape(-1, 26)
        assert np.max(abs(probabilities.sum(axis=1) - 1)) < 1e-12
    assert len(r['tests']) == 8
    all_fixtures, gates, calls, phases = [], [], 0, 0
    for index, entry in enumerate(r['tests']):
        assert entry['index'] == index
        for field in ('fixture', 'worker_input', 'fit'):
            assert sha(ROOT / entry[field]) == entry[field + '_sha256']
        fixture = json.loads(gzip.decompress((ROOT / entry['fixture']).read_bytes()))
        assert fixture == generate(index % 4, lp, offsets, source, index >= 4)
        all_fixtures.append(fixture)
        with np.load(ROOT / entry['worker_input'], allow_pickle=False) as d:
            data = {k: d[k].copy() for k in d.files}
        input_guard(data)
        assert (int(data['n']), int(data['alphabet']), int(data['cap']), int(data['sweeps'])) == (83, 26, 30, 120)
        assert np.array_equal(data['lengths'], LENGTHS) and np.array_equal(data['logp'], lp) and np.array_equal(data['offsets'], offsets)
        assert np.array_equal(data['start_seeds'], [seed('start', index, j) for j in range(8)])
        assert np.array_equal(data['fit_seeds'], [seed('fit', index, j) for j in range(8)])
        for row, name in zip(data['raw'], NAMES):
            assert row[:len(fixture['raw'][name])].tolist() == fixture['raw'][name]
        for name, row in fixture['raw'].items():
            assert all(a != b for a, b in zip(row, row[1:]))
            assert all((fixture['q'][cipher] + fixture['K'][t]) % 83 == fixture['s'][fixture['plain'][name][t]] for t, cipher in enumerate(row))
        fit = json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes()))
        assert fit['worker_input_sha256'] == entry['worker_input_sha256']
        validate_fit(fit, data)
        selected = fit['restarts'][fit['selected_restart']]['best']
        measured = accuracy(fixture, selected)
        assert measured == entry['accuracy']
        truth = np.full(data['raw'].shape, -1, dtype=np.int64)
        for row, name in enumerate(NAMES):
            truth[row, :len(fixture['plain'][name])] = fixture['plain'][name]
        truth_LM = lm_score(truth, data['lengths'], lp, offsets, 26)
        assert abs(truth_LM - entry['given_truth_LM_after_selection']) < 1e-7
        if index < 4:
            gates.append(measured['gate'])
        calls += fit['assignment_calls']
        phases += fit['phase_enumerations']
        print('Audited N70', index, measured['full_correct'], selected['mismatches'], flush=True)
    assert calls == 1067520 and phases == 2104320
    for i in range(4):
        original, control = all_fixtures[i], all_fixtures[i + 4]
        assert all(original[k] == control[k] for k in ('q', 's', 'K'))
        for name in NAMES:
            cut = 2 * len(original['plain'][name]) // 3
            assert Counter(original['plain'][name][:cut]) == Counter(control['plain'][name][:cut])
            assert Counter(original['plain'][name][cut:]) == Counter(control['plain'][name][cut:])
    assert r['all_positive_gates_pass'] == all(gates)
    assert r['actual_target_fits'] == r['HTTP_requests'] == 0 and r['analysis_cells_loaded'] == 1036
    assert len(r['renamings']) == 16
    fixture = all_fixtures[0]
    for i, renaming in enumerate(r['renamings']):
        permutation = random.Random(seed('rename', i)).sample(range(83), 83)
        raw = {name: [permutation[c] for c in row] for name, row in fixture['raw'].items()}
        q = [0] * 83
        for c in range(83):
            q[permutation[c]] = fixture['q'][c]
        assert all((q[cipher] + fixture['K'][t]) % 83 == fixture['s'][fixture['plain'][name][t]] for name, row in raw.items() for t, cipher in enumerate(row))
        assert renaming == {'index': i, 'permutation': permutation, 'raw_sha256': digest(raw), 'q_sha256': digest(q)}
    output = ROOT / 'results/joint_clock_blocks_audit.json'
    assert not output.exists()
    output.write_text(json.dumps({'status': 'PASS_BLIND_JOINT_CALIBRATION_AUDIT_NOT_SOLUTION', 'result_sha256': sha(result_path),
                                 'checker_sha256': sha(__file__), 'datasets': 8, 'retained_states': 192,
                                 'assignment_calls': calls, 'phase_enumerations': phases, 'positive_gates': gates,
                                 'actual_target_fits': 0, 'scope': 'Full retained states/sources/input isolation, scalar block costs and short schedule replay. Not every full native assignment or global optimum/meaning/historical identification.'}, indent=2) + '\n')
    print('PASS N70 independent audit', sha(output), flush=True)


if __name__ == '__main__':
    main()
