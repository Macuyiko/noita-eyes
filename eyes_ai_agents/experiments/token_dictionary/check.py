"""Independent N58 character-context, generator and retained-state audit."""
import hashlib
import itertools
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.posterior_deck.check import model as character_model, normalized

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N58|2026102958|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def build():
    probabilities = character_model()
    text = normalized(ROOT / 'experiments/homophonic_language/resources/en.txt')
    train = text[:7 * len(text) // 10]
    count = Counter(zip(train, train[1:]))
    others = sorted((p for p in itertools.product(range(26), repeat=2) if p[0] != p[1]),
                    key=lambda p: (-count[p], p))[:31]
    tokens = [(l,) for l in range(26)] + [(l, l) for l in range(26)] + others
    # Every history, independently traversed as literal character tuples.
    weights = {}
    for size in range(4):
        for history in itertools.product(range(26), repeat=size):
            values = []
            for token in tokens:
                h, value = history, 1.0
                for l in token:
                    value *= float(probabilities[len(h)][h + (l,)] if h else probabilities[0][l])
                    h = (h + (l,))[-3:]
                values.append(value)
            weights[history] = np.array(values)
    return probabilities, tokens, weights


def direct_mass(history, token, probabilities):
    value = 1.0
    for l in token:
        value *= float(probabilities[len(history)][history + (l,)] if history else probabilities[0][l])
        history = (history + (l,))[-3:]
    return value


def score(rows, key, tokens, weights):
    assert sorted(key) == list(range(len(tokens)))
    total, decoded, histories = 0.0, [], []
    for row in rows:
        h, prev, text, offsets = (), None, [], [0]
        for raw in row:
            token = key[raw]
            if token == prev:
                return -math.inf, [], []
            mass = weights[h]
            denominator = math.fsum(float(x) for j, x in enumerate(mass) if j != prev)
            total += math.log(float(mass[token]) / denominator)
            text.extend(tokens[token])
            offsets.append(len(text))
            h, prev = tuple(text[-3:]), token
        decoded.append(''.join(chr(97 + c) for c in text))
        histories.append(offsets)
    return total, decoded, histories


def segment(letters, tokens):
    # Bottom-up feasibility, independent of producer recursion/memoization.
    lookup = {s: i for i, s in enumerate(tokens)}
    possible = [set() for _ in range(len(letters) + 1)]
    possible[-1] = set(range(-1, len(tokens)))
    options = []
    for pos in range(len(letters)):
        opts = []
        for size in (2, 1):
            word = tuple(letters[pos:pos + size])
            if len(word) == size and word in lookup:
                opts.append((lookup[word], size))
        options.append(opts)
    for pos in range(len(letters) - 1, -1, -1):
        for prev in range(-1, len(tokens)):
            if any(t != prev and t in possible[pos + size] for t, size in options[pos]):
                possible[pos].add(prev)
    assert -1 in possible[0]
    out, pos, prev = [], 0, -1
    while pos < len(letters):
        token, size = next((t, size) for t, size in options[pos] if t != prev and t in possible[pos + size])
        out.append(token)
        pos, prev = pos + size, token
    return out


def fixtures(tokens, weights):
    source = normalized(ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt')
    plants = []
    for i in range(4):
        rng = random.Random(seed('plant', i))
        key = rng.sample(range(83), 83)
        inverse = {token: raw for raw, token in enumerate(key)}
        offset = rng.randrange(len(source) - 2072 + 1) if i >= 2 else None
        at, truth, raw = offset, [], []
        for n in LENGTHS:
            if i < 2:
                h, prev, text = (), None, []
                for _ in range(n):
                    mass = weights[h].copy()
                    if prev is not None:
                        mass[prev] = 0
                    t = rng.choices(range(83), weights=mass, k=1)[0]
                    text.append(t)
                    h, prev = (h + tokens[t])[-3:], t
            else:
                text = segment(source[at:at + 2 * n], tokens)[:n]
                at += sum(len(tokens[t]) for t in text)
            truth.append(text)
            raw.append([inverse[t] for t in text])
        plants.append({'index': i, 'status': 'AVAILABLE', 'key': key, 'key_sha256': digest(key),
                       'token_truth': truth, 'raw': raw, 'source_offset': offset})
    return plants


def evaluation(raw, key, tokens, weights, truth=None):
    prefixes = [row[:2 * len(row) // 3] for row in raw]
    train = score(prefixes, key, tokens, weights)[0]
    full, text, offsets = score(raw, key, tokens, weights)
    out = {'training_loglikelihood': train, 'full_loglikelihood': full,
           'conditional_suffix_loglikelihood': full - train, 'plaintext': text,
           'plaintext_character_lengths': list(map(len, text)), 'plaintext_character_boundaries': offsets}
    if truth is not None:
        a = sum(key[c] == t for row, target in zip(raw, truth) for c, t in zip(row[:2 * len(row) // 3], target))
        b = sum(key[c] == t for row, target in zip(raw, truth) for c, t in zip(row[2 * len(row) // 3:], target[2 * len(row) // 3:]))
        out.update(training_correct_tokens=a, suffix_correct_tokens=b,
                   training_accuracy=a / 688, suffix_accuracy=b / 348)
    return out


def controls(corpus):
    pins = json.loads((ROOT / 'results/conditional_gap.json').read_text())['mask_fixed_indices']
    assert sum(map(len, pins.values())) == 534
    output = []
    for j in range(16):
        number = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{j}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng = random.Random(number)
        raw, perms = {}, {}
        for name in NAMES:
            row = corpus[name]
            cut = 2 * len(row) // 3
            a, b = Counter(row[:cut]), Counter(row[cut:])
            frozen = {row[t] for t in pins[name]}
            groups = {}
            for c in range(83):
                if c not in frozen:
                    groups.setdefault((a[c], b[c]), []).append(c)
            p = list(range(83))
            for _, members in sorted(groups.items()):
                for c, image in zip(members, rng.sample(members, len(members))):
                    p[c] = image
            perms[name] = p
            raw[name] = [p[c] for c in row]
            assert Counter(raw[name][:cut]) == a and Counter(raw[name][cut:]) == b
            assert all(raw[name][t] == row[t] for t in pins[name])
            assert all(x != y for x, y in zip(raw[name], raw[name][1:]))
        forward, backward, global_equiv = {}, {}, True
        changed = 0
        for name in NAMES:
            for a, b in zip(corpus[name], raw[name]):
                changed += a != b
                if (a in forward and forward[a] != b) or (b in backward and backward[b] != a):
                    global_equiv = False
                forward[a], backward[b] = b, a
        assert changed > 0 and not global_equiv
        output.append({'index': j, 'raw': raw, 'permutations': perms})
    return output


def verify_preflight(pre, probabilities, tokens, weights):
    assert pre['status'] == 'PASS_PREFLIGHT'
    assert pre['normalization_cases'] == 18279 * 84
    assert len(pre['direct']) == len(pre['swaps']) == 128
    assert len(pre['tiny']) == len(pre['conjugations']) == 64
    for p, h in pre['hashes'].items():
        assert sha(ROOT / p) == h
    for item in pre['direct']:
        assert abs(item['mass'] - direct_mass(tuple(item['history']), tokens[item['token']], probabilities)) < 1e-15
    for i, item in enumerate(pre['swaps']):
        rows, key = item['raw'], item['key']
        old = score(rows, key, tokens, weights)[0]
        newkey = key[:]
        a, b = item['left'], item['right']
        newkey[a], newkey[b] = newkey[b], newkey[a]
        new = score(rows, newkey, tokens, weights)[0]
        assert abs(old - item['old_score']) < 1e-9 and abs(new - item['new_score']) < 1e-9
        assert abs(new - old - item['delta']) < 1e-9
        assert item['accepted'] == bool(i % 2)
        if i < 64:
            transport = pre['conjugations'][i]
            p = transport['permutation']
            assert sorted(p) == list(range(83))
            raw = [[p[v] for v in row] for row in rows]
            transported_key = [0] * 83
            for v in range(83):
                transported_key[p[v]] = key[v]
            assert digest(raw) == transport['raw_sha256'] and digest(transported_key) == transport['key_sha256']
            assert score(raw, transported_key, tokens, weights) == score(rows, key, tokens, weights)
    p1 = np.array([.4, .6])
    p2 = np.array([[.75, .25], [1 / 3, 2 / 3]])
    p3 = np.stack([p2, p2])
    small = [p1, p2, p3, np.stack([p3, p3])]
    st = [(0,), (1,), (0, 0), (1, 1)]
    sw = {h: np.array([direct_mass(h, t, small) for t in st])
          for k in range(4) for h in itertools.product(range(2), repeat=k)}
    for item in pre['tiny']:
        expected = [score([item['raw']], key, st, sw)[0] for key in itertools.permutations(range(4))]
        assert np.allclose(expected, item['literal_scores'], atol=1e-12, rtol=0)
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert [digest(control) for control in controls(corpus)] == pre['controls_sha256']
    assert len(pre['negative_fixtures']) == 6


def main():
    calibration = '--calibration' in sys.argv
    path = ROOT / ('results/token_dictionary_calibration.json' if calibration else 'results/token_dictionary.json')
    r = json.loads(path.read_text())
    for p, h in r['hashes'].items():
        assert sha(ROOT / p) == h
    probabilities, tokens, weights = build()
    assert r['inventory'] == [''.join(chr(97 + l) for l in t) for t in tokens]
    assert fixtures(tokens, weights) == r['plants']
    pre = json.loads((ROOT / 'results/token_dictionary_preflight.json').read_text())
    verify_preflight(pre, probabilities, tokens, weights)
    assert len(r['fits']) >= 4
    retained, gates = 0, []
    for i, fit in enumerate(r['fits']):
        for p, h in fit['files'].items():
            assert sha(ROOT / p) == h
        if i < 4:
            raw = r['plants'][i]['raw']
            truth = r['plants'][i]['token_truth']
        else:
            corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
            control_list = controls(corpus)
            raw = [corpus[n] for n in NAMES] if i == 4 else [control_list[i - 5]['raw'][n] for n in NAMES]
            truth = None
        input_path = ROOT / f'results/token_dictionary_work/fit_{i}_input.json'
        inp = json.loads(input_path.read_text())
        assert set(inp) == {'index', 'prefixes'} and inp['index'] == i
        assert inp['prefixes'] == [row[:2 * len(row) // 3] for row in raw]
        if fit['status'] == 'UNKNOWN_TIMEOUT':
            assert fit['selected'] is None and fit['reaped']
            gates.append(False)
            continue
        assert fit['status'] == 'FINISHED' and len(fit['restarts']) == 8
        worker = json.loads((ROOT / f'results/token_dictionary_work/fit_{i}_worker.json').read_text())
        assert worker['restarts'] == fit['restarts'] and fit['exit_code'] == 0 and fit['reaped']
        assert fit['elapsed_seconds'] == worker['elapsed_seconds'] <= 900
        best = None
        for j, restart in enumerate(fit['restarts']):
            assert restart['seed'] == seed(f'fit-{i}', j) and restart['proposals'] == 250000
            assert 0 <= restart['accepted'] <= 250000 and len(restart['trace']) == 10
            for label in ('best', 'current'):
                key = restart[label + '_key']
                actual = score(inp['prefixes'], key, tokens, weights)[0]
                assert abs(actual - restart[label + '_score']) < 1e-6
                assert restart[label + '_key_sha256'] == digest(key)
                retained += 1
            prevbest, prevaccepted = -math.inf, 0
            for k, point in enumerate(restart['trace']):
                step, current, maximum, accepted = point
                assert step == (k + 1) * 25000 and current <= maximum + 1e-6
                assert maximum >= prevbest - 1e-6 and accepted >= prevaccepted
                prevbest, prevaccepted = maximum, accepted
            assert abs(restart['trace'][-1][1] - restart['current_score']) < 1e-6
            assert abs(restart['trace'][-1][2] - restart['best_score']) < 1e-6
            assert restart['trace'][-1][3] == restart['accepted']
            if best is None or restart['best_score'] > best['best_score']:
                best = restart
        assert fit['selected'] == best['best_key']
        expected = evaluation(raw, best['best_key'], tokens, weights, truth)
        for field, value in expected.items():
            if isinstance(value, float):
                assert abs(value - fit['evaluation'][field]) < 1e-6
            else:
                assert value == fit['evaluation'][field]
        if truth is not None:
            passed = expected['training_accuracy'] >= .9 and expected['suffix_accuracy'] >= .9
            assert passed == fit['gate']
            gates.append(passed)
        print('Audited token key fit', i, 'train/suffix', expected.get('training_correct_tokens'), expected.get('suffix_correct_tokens'), flush=True)
    assert r['all_gates_pass'] == all(gates[:4])
    if not all(gates[:4]):
        assert len(r['fits']) == 4 and r['target_fits'] == 0
    elif not calibration:
        assert len(r['fits']) == 21 and r['target_fits'] == 17
    output = ROOT / ('results/token_dictionary_calibration_audit.json' if calibration else 'results/token_dictionary_audit.json')
    assert not output.exists()
    audit = {'status': 'PASS_SCOPED_CALIBRATION_AUDIT' if calibration else 'PASS_SCOPED_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'retained_keys': retained,
             'gates': gates[:4], 'all_gates_pass': all(gates[:4]), 'target_fits': r['target_fits'],
             'scope': 'Independent character/token model, generators, retained keys/scores/selection/counters/decodes and prefix-only worker artifacts. Not every full discarded swap or global optimum.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS independent scoped audit', sha(output))


if __name__ == '__main__':
    main()
