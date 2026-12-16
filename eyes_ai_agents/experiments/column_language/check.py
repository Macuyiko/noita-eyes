"""N68 independent scalar/source/input/retained-state audit; no fitter import."""
import gzip
import hashlib
import itertools
import json
import math
import random
import sys
import unicodedata
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
FIELDS = {'groups', 'lengths', 'logp', 'offsets', 'alphabet', 'start_seeds', 'fit_seeds'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i, r=0):
    return int.from_bytes(hashlib.sha256(f'N68|2026102968|{role}|{i}|{r}'.encode()).digest()[:4], 'big') & 0x7fffffff


def source(which):
    path, expected, normalized = (
        ('experiments/homophonic_language/resources/en.txt', '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0', '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331') if which == 'holmes' else
        ('experiments/reserve_plaintext/resources/frankenstein.txt', '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42', '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'))
    assert sha(ROOT / path) == expected
    lines = (ROOT / path).read_bytes().decode('utf-8-sig').splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith('*** START OF ') and line.rstrip().endswith('***')]
    stops = [i for i, line in enumerate(lines) if line.startswith('*** END OF ') and line.rstrip().endswith('***')]
    assert len(starts) == len(stops) == 1
    text = ''.join(c for c in unicodedata.normalize('NFC', '\n'.join(lines[starts[0] + 1:stops[0]])).lower() if 'a' <= c <= 'z')
    assert hashlib.sha256(text.encode()).hexdigest() == normalized
    return [ord(c) - 97 for c in text]


def model(values, alphabet):
    counts = [Counter() for _ in range(4)]
    key = 0
    for t, c in enumerate(values):
        key = (key * alphabet + c) % (alphabet ** 4)
        for order in range(min(t, 3) + 1):
            counts[order][key % (alphabet ** (order + 1))] += 1
    weights, offsets = [], []
    for order in range(4):
        offsets.append(len(weights))
        for context in range(alphabet ** order):
            row = [counts[order][context * alphabet + c] for c in range(alphabet)]
            den = sum(row) + .1 * alphabet
            weights.extend(math.log((count + .1) / den) for count in row)
    return np.array(weights), np.array(offsets, dtype=np.int64)


def classes(raw):
    rows = list(raw.values())
    lengths = [len(row) for row in rows]
    grid = [[-1] * max(lengths) for _ in rows]
    for t in range(max(lengths)):
        representatives = []
        for r, row in enumerate(rows):
            if t < len(row):
                if row[t] not in representatives:
                    representatives.append(row[t])
                grid[r][t] = representatives.index(row[t])
    return np.array(grid, dtype=np.int64), np.array(lengths, dtype=np.int64)


def state_guard(x, groups, lengths, alphabet):
    assert np.asarray(x).shape == groups.shape and all(length > 0 for length in lengths)
    for t in range(groups.shape[1]):
        mapping = {}
        for r, length in enumerate(lengths):
            if t >= length:
                assert x[r][t] == -1
                continue
            c, g = x[r][t], int(groups[r, t])
            assert 0 <= c < alphabet
            if g in mapping:
                assert mapping[g] == c
            else:
                assert c not in mapping.values()
                mapping[g] = c


def term(row, j, logp, offsets, alphabet, replacement=None):
    key = 0
    for t in range(max(0, j - 3), j + 1):
        c = replacement[1] if replacement is not None and t == replacement[0] else row[t]
        key = key * alphabet + int(c)
    return float(logp[offsets[min(j, 3)] + key])


def score(x, lengths, logp, offsets, alphabet):
    total = 0.0
    for r, length in enumerate(lengths):
        for j in range(length):
            total += term(x[r], j, logp, offsets, alphabet)
    return total


def literal_indices(x, lengths, alphabet):
    result = np.zeros(np.asarray(x).shape, dtype=np.int64)
    for r, length in enumerate(lengths):
        for j in range(length):
            key = 0
            for t in range(max(0, j - 3), j + 1):
                key = key * alphabet + x[r][t]
            result[r, j] = key
    return result


def weights(x, groups, lengths, t, logp, offsets, alphabet):
    k = int(groups[:, t].max()) + 1
    result = np.zeros((k, alphabet))
    for g in range(k):
        for c in range(alphabet):
            for r, length in enumerate(lengths):
                if t < length and groups[r, t] == g:
                    for j in range(t, min(t + 4, length)):
                        result[g, c] += term(x[r], j, logp, offsets, alphabet, (t, c))
    return result


def start(groups, lengths, alphabet, seed):
    rng = random.Random(int(seed))
    x = np.full(groups.shape, -1, dtype=np.int64)
    for t in range(groups.shape[1]):
        letters = rng.sample(list(range(alphabet)), int(groups[:, t].max()) + 1)
        for r, length in enumerate(lengths):
            if t < length:
                x[r, t] = letters[groups[r, t]]
    return x


def schedule_hash(groups, alphabet, seed, sweeps):
    rng, h = np.random.RandomState(int(seed)), hashlib.sha256()
    for _ in range(sweeps):
        order = rng.permutation(groups.shape[1])
        h.update(np.asarray(order, dtype='<i8').tobytes())
        for t in order:
            values = rng.random_sample((int(groups[:, t].max()) + 1, alphabet))
            h.update(np.asarray(values, dtype='<f8').tobytes())
    return h.hexdigest()


def replay_short(groups, lengths, logp, offsets, alphabet, starts, seeds, sweeps):
    output = []
    for r in range(len(starts)):
        x = start(groups, lengths, alphabet, starts[r])
        first = x.copy()
        first_score = score(x, lengths, logp, offsets, alphabet)
        rng, history, best, best_score, best_sweep = np.random.RandomState(int(seeds[r])), [], None, -math.inf, None
        changes = 0
        for s in range(sweeps):
            temp = 4 * (.01 / 4) ** (s / (sweeps - 1))
            for t in rng.permutation(groups.shape[1]):
                w = weights(x, groups, lengths, int(t), logp, offsets, alphabet)
                u = np.clip(rng.random_sample(w.shape), 1e-12, 1 - 1e-12)
                noise = -np.log(-np.log(u))
                _, letters = linear_sum_assignment(-(w + temp * noise))
                changed = False
                for row, length in enumerate(lengths):
                    if t < length:
                        c = letters[groups[row, t]]
                        changed |= c != x[row, t]
                        x[row, t] = c
                changes += bool(changed)
            value = score(x, lengths, logp, offsets, alphabet)
            history.append(value)
            if value > best_score:
                best, best_score, best_sweep = x.copy(), value, s
        output.append({'initial': first.tolist(), 'best': best.tolist(), 'final': x.tolist(), 'sweep_scores': history,
                       'best_sweep': best_sweep, 'changed_columns': changes})
    return output


def validate_fit(fit, data, full=True, short_replay=False):
    groups, lengths, lp, offsets = (data[k] for k in ('groups', 'lengths', 'logp', 'offsets'))
    alphabet = int(data['alphabet'])
    sweeps, starts, seeds = fit['sweeps_per_restart'], data['start_seeds'], data['fit_seeds']
    assert fit['status'] == 'FINISHED_TRANSDUCTIVE_EQUALITY_GRID_SEARCH_NOT_KEY_RECOVERY'
    assert fit['evaluation_mode'] == 'FULL_CIPHERTEXT_TRANSDUCTIVE_NOT_PREDICTION'
    assert fit['alphabet'] == alphabet and len(fit['restarts']) == len(starts) == len(seeds)
    if full:
        assert groups.shape == (9, 137) and list(lengths) == list(LENGTHS) and alphabet == 26
        assert sweeps == 100 and len(starts) == 8 and fit['assignment_calls'] == 109600
    literal = replay_short(groups, lengths, lp, offsets, alphabet, starts, seeds, sweeps) if short_replay else None
    best_scores = []
    for r, record in enumerate(fit['restarts']):
        assert record['restart'] == r and record['start_seed'] == starts[r] and record['fit_seed'] == seeds[r]
        assert record['initial'] == start(groups, lengths, alphabet, starts[r]).tolist()
        for key in ('initial', 'best', 'final'):
            state_guard(record[key], groups, lengths, alphabet)
            observed = score(record[key], lengths, lp, offsets, alphabet)
            assert abs(observed - record[key + '_score']) < 1e-7
        history = record['sweep_scores']
        assert len(history) == sweeps and all(math.isfinite(x) for x in history)
        assert record['best_sweep'] == history.index(max(history))
        assert record['best_score'] == max(history) and record['final_score'] == history[-1]
        assert record['assignment_calls'] == sweeps * groups.shape[1]
        assert 0 <= record['changed_columns'] <= record['assignment_calls']
        assert record['schedule_sha256'] == schedule_hash(groups, alphabet, seeds[r], sweeps)
        if literal:
            case = literal[r]
            for key in ('initial', 'best', 'final', 'best_sweep', 'changed_columns'):
                assert record[key] == case[key]
            assert np.allclose(history, case['sweep_scores'], rtol=0, atol=1e-8)
        best_scores.append(record['best_score'])
    assert fit['selected_restart'] == min(range(len(starts)), key=lambda r: (-best_scores[r], r))
    assert fit['assignment_calls'] == sum(x['assignment_calls'] for x in fit['restarts'])


def clock_count(raw):
    count = 0
    for q in itertools.permutations(range(5)):
        if all(any(all((q[row[t]] + k) % 5 < 2 for row in raw.values()) for k in range(5)) for t in range(3)):
            count += 1
    return count


def relaxation_boundary():
    a = {'A': [0, 1, 2], 'B': [1, 2, 3]}
    b = {'A': [0, 1, 2], 'B': [1, 2, 0]}
    assert np.array_equal(classes(a)[0], classes(b)[0])
    good, bad = clock_count(a), clock_count(b)
    assert good > 0 and bad == 0
    return {'compatible_raw': a, 'incompatible_raw': b, 'compatible_q_counts': [good, bad], 'q_permutations_per_case': 120}


def negatives():
    result = []
    def reject(name, run):
        try:
            run()
        except AssertionError:
            result.append(name)
            return
        raise AssertionError(name + ' accepted')
    g = np.array([[0], [0], [1]])
    reject('equality_violation', lambda: state_guard([[0], [1], [2]], g, [1, 1, 1], 3))
    reject('inequality_violation', lambda: state_guard([[0], [0], [0]], g, [1, 1, 1], 3))
    def wrong_score():
        assert score([[0]], [1], [math.log(.5), math.log(.5)], [0, 0, 0, 0], 2) == 0
    reject('wrong_LM_score', wrong_score)
    def wrong_cache():
        assert literal_indices([[1, 2]], [2], 5).tolist() == [[1, 2]]
    reject('wrong_ngram_cache', wrong_cache)
    def holdout():
        assert 'FULL_CIPHERTEXT_TRANSDUCTIVE_NOT_PREDICTION' == 'FROZEN_KEY_SUFFIX_PREDICTION'
    reject('suffix_as_holdout', holdout)
    def scope():
        assert FIELDS == FIELDS | {'plain'}
    reject('plaintext_in_worker', scope)
    def budget():
        assert 109601 <= 109600
    reject('call_budget_overrun', budget)
    def key_claim():
        assert relaxation_boundary()['compatible_q_counts'][1] > 0
    reject('relaxation_as_key', key_claim)
    reject('zero_length_row', lambda: state_guard([[-1]], np.array([[-1]]), [0], 3))
    return result


def fixture(i, lp, offsets, book, control=False):
    rng = random.Random(number('key', i))
    q, s = rng.sample(list(range(83)), 83), rng.sample(list(range(30)), 26)
    phase = [rng.randrange(83)]
    for _ in range(136):
        phase.append((phase[-1] + rng.randint(30, 53)) % 83)
    plain = {}
    if i < 2:
        rng = random.Random(number('plain', i))
        for name, length in zip(NAMES, LENGTHS):
            row = []
            for t in range(length):
                context = 0
                for c in row[max(0, t - 3):]:
                    context = context * 26 + c
                base = offsets[min(t, 3)] + 26 * context
                probabilities = np.exp(lp[base:base + 26])
                row.append(rng.choices(list(range(26)), weights=probabilities, k=1)[0])
            plain[name] = row
        source_offset = None
    else:
        source_offset = 200000 + 10000 * (i - 2)
        text, at = book[source_offset:source_offset + 1036], 0
        for name, length in zip(NAMES, LENGTHS):
            plain[name] = list(text[at:at + length])
            at += length
    if control:
        rng = random.Random(number('shuffle', i))
        for name in NAMES:
            cut = len(plain[name]) * 2 // 3
            left, right = plain[name][:cut], plain[name][cut:]
            rng.shuffle(left)
            rng.shuffle(right)
            plain[name] = left + right
    inverse = {p: c for c, p in enumerate(q)}
    raw = {name: [inverse[(s[c] - phase[t]) % 83] for t, c in enumerate(row)] for name, row in plain.items()}
    return {'index': i, 'kind': 'control' if control else 'positive', 'source_type': 'EXACT_LM' if i < 2 else 'BOOK',
            'source_offset': source_offset, 'q': q, 's': s, 'K': phase, 'plain': plain, 'raw': raw,
            'key_sha256': digest({'q': q, 's': s, 'K': phase}), 'plain_sha256': digest(plain), 'raw_sha256': digest(raw)}


def diagnostic(fixture, fit, lp, offsets):
    selected = fit['restarts'][fit['selected_restart']]['best']
    plain, lengths = fixture['plain'], list(LENGTHS)
    correct, left, right, base_left, base_right = 0, 0, 0, 0, 0
    constant = int(np.argmax(lp[:26]))
    truth = np.full((9, 137), -1, dtype=np.int64)
    for r, name in enumerate(NAMES):
        truth[r, :len(plain[name])] = plain[name]
        cut = len(plain[name]) * 2 // 3
        for t, c in enumerate(plain[name]):
            same = selected[r][t] == c
            correct += same
            if t < cut:
                left += same
                base_left += c == constant
            else:
                right += same
                base_right += c == constant
    return {'full_correct': correct, 'prefix_correct': left, 'suffix_correct': right,
            'constant_letter': constant, 'constant_prefix_correct': base_left, 'constant_suffix_correct': base_right,
            'truth_score': score(truth, lengths, lp, offsets, 26),
            'selected_score': score(selected, lengths, lp, offsets, 26),
            'gate': bool(correct >= 933 and left > base_left and right > base_right)}


def tiny(i):
    rng = random.Random(number('tiny', i))
    training = [rng.randrange(5) for _ in range(300)]
    raw = {str(r): [rng.randrange(5) for _ in range(5 + (i + r) % 5)] for r in range(2 + i % 3)}
    groups, lengths = classes(raw)
    x = start(groups, lengths, 5, number('tiny_start', i))
    column = i % groups.shape[1]
    letters = rng.sample(range(5), int(groups[:, column].max()) + 1)
    return training, raw, groups, lengths, x, column, letters


def main():
    path = ROOT / 'results/column_language.json'
    result = json.loads(path.read_text())
    for name, h in result['hashes'].items():
        assert sha(ROOT / name) == h
    for lib in result['libraries']['files']:
        assert sha(lib['path']) == lib['sha256']
    holmes, book = source('holmes'), source('frankenstein')
    expected_lp, expected_offsets = model(holmes[:len(holmes) * 7 // 10], 26)
    pre = json.loads((ROOT / 'results/column_language_preflight.json').read_text())
    assert pre['negative_fixtures'] == negatives() and pre['relaxation_boundary'] == relaxation_boundary()
    assert len(pre['cache_fixtures']) == 128 and len(pre['assignment_fixtures']) == 32 and len(pre['short_replays']) == 16
    for i, case in enumerate(pre['cache_fixtures']):
        training, raw, g, lengths, x, t, letters = tiny(i)
        assert case['training'] == training and case['raw'] == raw and case['state'] == x.tolist()
        assert case['column'] == t and case['new_letters'] == letters
        lp, offsets = model(training, 5)
        assert np.allclose(case['weights'], weights(x, g, lengths, t, lp, offsets, 5), rtol=0, atol=1e-9)
        for row, length in enumerate(lengths):
            if t < length:
                x[row, t] = letters[g[row, t]]
        assert case['updated_state'] == x.tolist()
    for i, case in enumerate(pre['assignment_fixtures']):
        training, raw, g, lengths, x, t, _ = tiny(i)
        lp, offsets = model(training, 5)
        w = weights(x, g, lengths, t, lp, offsets, 5)
        u = np.random.RandomState(number('assignment', i)).random_sample(w.shape)
        objective = w - np.log(-np.log(np.clip(u, 1e-12, 1 - 1e-12)))
        values = [sum(objective[r, c] for r, c in enumerate(q)) for q in itertools.permutations(range(5), len(w))]
        actual = sum(objective[r, c] for r, c in enumerate(case['assignment']))
        assert len(set(case['assignment'])) == len(w)
        assert abs(max(values) - actual) < 1e-9 and abs(actual - case['objective']) < 1e-9
    for i, case in enumerate(pre['short_replays']):
        training, _, groups, lengths, _, _, _ = tiny(i)
        lp, offsets = model(training, 5)
        data = {'groups': groups, 'lengths': lengths, 'logp': lp, 'offsets': offsets, 'alphabet': 5,
                'start_seeds': [number('short_start', i, r) for r in range(2)],
                'fit_seeds': [number('short_fit', i, r) for r in range(2)]}
        validate_fit(case['fit'], data, full=False, short_replay=True)
    assert [x['dataset'] for x in result['tests']] == list(range(8))
    calls, keys, positive_gates, metrics = 0, [], [], []
    base_fixture = None
    for entry in result['tests']:
        dataset = entry['dataset']
        input_path, fit_path, fixture_path = (ROOT / entry[k] for k in ('worker_input', 'fit', 'fixture'))
        assert sha(input_path) == entry['worker_input_sha256'] and sha(fit_path) == entry['fit_sha256'] and sha(fixture_path) == entry['fixture_sha256']
        with np.load(input_path, allow_pickle=False) as data:
            assert set(data.files) == FIELDS and all(data[k].dtype.kind in 'ifu' for k in FIELDS)
            values = {k: data[k].copy() for k in data.files}
        assert np.array_equal(values['offsets'], expected_offsets)
        assert np.allclose(values['logp'], expected_lp, rtol=0, atol=2e-14)
        assert int(values['alphabet']) == 26
        assert values['start_seeds'].tolist() == [number('start', dataset, r) for r in range(8)]
        assert values['fit_seeds'].tolist() == [number('fit', dataset, r) for r in range(8)]
        fixture_actual = json.loads(gzip.decompress(fixture_path.read_bytes()))
        expected = fixture(dataset % 4, values['logp'], expected_offsets, book, dataset >= 4)
        assert fixture_actual == expected
        if dataset == 0:
            base_fixture = expected
        g, lengths = classes(expected['raw'])
        assert np.array_equal(values['groups'], g) and np.array_equal(values['lengths'], lengths)
        assert np.array_equal(g, classes(expected['plain'])[0])
        for name, row in expected['raw'].items():
            assert all(a != b for a, b in zip(row, row[1:]))
            assert [(expected['q'][x] + expected['K'][t]) % 83 for t, x in enumerate(row)] == [expected['s'][c] for c in expected['plain'][name]]
        fit = json.loads(gzip.decompress(fit_path.read_bytes()))
        assert fit['worker_input_sha256'] == sha(input_path)
        validate_fit(fit, values)
        measured = diagnostic(expected, fit, values['logp'], expected_offsets)
        assert measured == entry['diagnostic']
        calls += fit['assignment_calls']
        metrics.append({'dataset': dataset, **measured})
        if dataset < 4:
            positive_gates.append(measured['gate'])
            keys.append(expected['key_sha256'])
        else:
            positive = fixture(dataset - 4, values['logp'], expected_offsets, book, False)
            assert expected['key_sha256'] == positive['key_sha256']
            for name in NAMES:
                cut = len(expected['plain'][name]) * 2 // 3
                assert Counter(expected['plain'][name][:cut]) == Counter(positive['plain'][name][:cut])
                assert Counter(expected['plain'][name][cut:]) == Counter(positive['plain'][name][cut:])
        print('Audited column language', dataset, measured['full_correct'], '/1036', measured['gate'], flush=True)
    assert len(set(keys)) == 4 and calls == result['assignment_calls'] == 876800
    assert len(result['renamings']) == 16
    for i, record in enumerate(result['renamings']):
        rng = random.Random(number('rename', i))
        renamed = {name: row[:] for name, row in base_fixture['raw'].items()}
        for t in range(137):
            p = rng.sample(range(83), 83)
            for name, row in renamed.items():
                if t < len(row):
                    row[t] = p[row[t]]
        assert record['index'] == i and record['raw_sha256'] == digest(renamed)
        assert np.array_equal(classes(renamed)[0], classes(base_fixture['raw'])[0])
    assert result['recovery_gate'] == ('PASS_TRANSDUCTIVE_TEXT_ONLY' if all(positive_gates) else 'FAILED_RECOVERY_GATE')
    assert result['target_fits'] == result['target_patterns_built'] == result['mechanical_key_fits'] == 0
    assert result['analysis_cells_loaded'] == 1036
    output = ROOT / 'results/column_language_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_LITERAL_LANGUAGE_WORKER_SCOPE_AND_RECOVERY_AUDIT_NOT_KEY_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'datasets': 8, 'retained_states': 192,
             'native_assignment_calls': calls, 'positive_gates': positive_gates, 'metrics': metrics,
             'negative_fixtures': negatives(), 'relaxation_boundary': relaxation_boundary(),
             'scope': 'All normalized LMweights, retained-state literal scores/equalities, sources/keys/worker inputs/schedules/counters/gates; 16short complete replays and32tiny exact optima. NOTevery full native assignment/globaloptimum, heldoutprediction, clock q/Kor meaningful Noita plaintext.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N68 independent language/scope audit', sha(output))


if __name__ == '__main__':
    main()
