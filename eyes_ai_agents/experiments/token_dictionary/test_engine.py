"""N58 pre-fit normalization, literal/cache and exhaustive small-key checks."""
import itertools
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.token_dictionary import check as c, engine as e


def main():
    out = ROOT / 'results/token_dictionary_preflight.json'
    assert not out.exists()
    m = e.model()
    probabilities, tokens, weights = c.build()
    assert [tuple(m['tokens'][i, :n]) for i, n in enumerate(m['lengths'])] == tokens
    independent_mass = np.stack(list(weights.values()))
    assert np.allclose(m['mass'], independent_mass, atol=1e-15, rtol=1e-13)
    normcases = 0
    total = independent_mass.sum(axis=1)
    for previous in range(84):
        denominator = total - independent_mass[:, previous] if previous < 83 else total
        assert np.allclose(denominator / np.exp(m['lognorm'][:, previous]), 1, atol=1e-13)
        normcases += len(total)
    direct = []
    for i in range(128):
        rng = random.Random(e.seed('direct', i))
        size = i % 4
        h = tuple(rng.randrange(26) for _ in range(size))
        token = rng.randrange(83)
        actual = c.direct_mass(h, tokens[token], probabilities)
        assert abs(actual - weights[h][token]) < 1e-15
        direct.append({'history': list(h), 'token': token, 'mass': actual})
    swaps, conjugations = [], []
    for i in range(128):
        rng = random.Random(e.seed('cache', i))
        rows = []
        for _ in range(3):
            row = [rng.randrange(83)]
            for _ in range(4 + i % 17):
                row.append(rng.choice([c for c in range(83) if c != row[-1]]))
            rows.append(row)
        key = rng.sample(range(83), 83)
        arrays = e.layout(rows)
        scores = e.all_scores(arrays[0], arrays[1], np.array(key), m['tokens'], m['lengths'], m['logmass'], m['lognorm'], 26)
        old = c.score(rows, key, tokens, weights)[0]
        assert abs(sum(scores) - old) < 1e-9
        left, right = rng.sample(range(83), 2)
        newkey = np.array(key)
        marks = np.zeros(len(arrays[0]), dtype=np.int64)
        touched = np.empty(len(arrays[0]), dtype=np.int64)
        values = np.empty(len(arrays[0]))
        delta, used = e.trial(*arrays, newkey, left, right, scores, m['tokens'], m['lengths'],
                              m['logmass'], m['lognorm'], 26, marks, 1, touched, values)
        new = c.score(rows, newkey.tolist(), tokens, weights)[0]
        assert abs(new - old - delta) < 1e-9
        accept = bool(i % 2)
        if accept:
            for j in range(used):
                scores[touched[j]] = values[j]
        else:
            newkey[left], newkey[right] = newkey[right], newkey[left]
        assert abs(sum(scores) - c.score(rows, newkey.tolist(), tokens, weights)[0]) < 1e-9
        swaps.append({'index': i, 'raw': rows, 'key': key, 'left': left, 'right': right,
                      'accepted': accept, 'old_score': old, 'new_score': new, 'delta': delta})
        if i < 64:
            p = rng.sample(range(83), 83)
            transported = [[p[x] for x in row] for row in rows]
            transported_key = [0] * 83
            for x in range(83):
                transported_key[p[x]] = key[x]
            assert c.score(transported, transported_key, tokens, weights) == c.score(rows, key, tokens, weights)
            conjugations.append({'permutation': p, 'raw_sha256': e.digest(transported), 'key_sha256': e.digest(transported_key)})
    # Exhaust all keys for 64 different small no-repeat streams.
    p1 = np.array([.4, .6])
    p2 = np.array([[.75, .25], [1 / 3, 2 / 3]])
    p3 = np.stack([p2, p2])
    p4 = np.stack([p3, p3])
    small_probs = [p1, p2, p3, p4]
    st = [(0,), (1,), (0, 0), (1, 1)]
    chars = np.array([[0, -1], [1, -1], [0, 0], [1, 1]])
    lens = np.array([1, 1, 2, 2])
    mass, lm, ln = e.tables(tuple(np.log(p).ravel() for p in small_probs), chars, lens)
    sw = {h: np.array([c.direct_mass(h, t, small_probs) for t in st])
          for k in range(4) for h in itertools.product(range(2), repeat=k)}
    tiny = []
    for i in range(64):
        rng = random.Random(e.seed('tiny', i))
        row = [rng.randrange(4)]
        for _ in range(2 + i % 6):
            row.append(rng.choice([v for v in range(4) if v != row[-1]]))
        arrays = e.layout([row], 4)
        allvalues = []
        for key in itertools.permutations(range(4)):
            actual = float(sum(e.all_scores(arrays[0], arrays[1], np.array(key), chars, lens, lm, ln, 2)))
            expected = c.score([row], key, st, sw)[0]
            assert abs(actual - expected) < 1e-12
            allvalues.append(expected)
        tiny.append({'index': i, 'raw': row, 'literal_scores': allvalues})
    corpus_path = ROOT / 'data/corpus.json'
    assert e.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    actual_controls = e.controls(corpus)
    assert actual_controls == c.controls(corpus)
    control_hashes = [e.digest(control) for control in actual_controls]
    negatives = []
    def reject(name, test):
        try:
            test()
        except AssertionError:
            negatives.append(name)
            return
        raise AssertionError(name)
    def equal(a, b):
        assert a == b
    reject('bad_normalizer', lambda: equal(float(total[0]) / (float(total[0]) + 1), 1))
    reject('constant_no_repeat_denominator', lambda: equal(float(total[0]), float(total[0] - independent_mass[0, 0])))
    reject('token_as_character_coordinates', lambda: equal(len(tokens[26]), 1))
    reject('bad_key', lambda: c.score([[0, 1]], [0] * 83, tokens, weights))
    reject('forbidden_adjacent_double', lambda: equal(math.isfinite(c.score([[0, 0]], list(range(83)), tokens, weights)[0]), True))
    reject('suffix_fitting', lambda: equal(sum(2 * n // 3 for n in e.LENGTHS), 1036))
    # Compile the actual fitter on an unrelated tiny stream, not on a fitted target.
    warm = e.layout([[0, 1, 2], [3, 4, 3]])
    e.search(*warm, m['tokens'], m['lengths'], m['logmass'], m['lognorm'], 123, 1)
    files = [Path(__file__), Path(e.__file__), Path(c.__file__), Path(__file__).with_name('PROTOCOL.md'),
             ROOT / 'experiments/posterior_deck/engine.py', ROOT / 'experiments/posterior_deck/check.py',
             ROOT / 'experiments/collapsed_rank/engine.py', corpus_path,
             ROOT / 'experiments/homophonic_language/resources/en.txt',
             ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt', ROOT / 'results/conditional_gap.json']
    report = {'status': 'PASS_PREFLIGHT', 'model_sha256': m['sha256'], 'inventory': m['strings'],
              'normalization_histories': 18279, 'normalization_previous_choices': 84,
              'normalization_cases': normcases, 'direct': direct, 'swaps': swaps, 'tiny': tiny,
              'conjugations': conjugations, 'controls_sha256': control_hashes, 'negative_fixtures': negatives,
              'hashes': {p.relative_to(ROOT).as_posix(): e.sha(p) for p in files}}
    out.write_text(json.dumps(report, indent=2) + '\n')
    print('PASS N58 preflight', normcases, 'normalizers;128 swaps;1536 tiny keys;64 conjugations', e.sha(out))


if __name__ == '__main__':
    main()
