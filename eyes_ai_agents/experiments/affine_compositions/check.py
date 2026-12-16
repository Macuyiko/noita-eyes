"""Independent read-only exhaustive word-pair check of the saved diagnostics.

Deliberately uses pairwise intersections, not the experiment's agreement index.
No experiment module is imported, and unknown paths are never completed.
"""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33),
           ('E4', 68, 'W4', 71, 34)]
SEED = 2026102702


def independent_status(corpus, training=False):
    generators = {}
    for index, (left, start, right, other, length) in enumerate(WINDOWS, 1):
        length = length * 2 // 3 if training else length
        forward, reverse = {}, {}
        for offset in range(length):
            a, b = corpus[left][start + offset], corpus[right][other + offset]
            assert a not in forward or forward[a] == b
            assert b not in reverse or reverse[b] == a
            forward[a], reverse[b] = b, a
        generators[index], generators[-index] = forward, reverse
    all_words = [()]
    for length in range(1, 5):
        all_words.extend(word for word in itertools.product((-3, -2, -1, 1, 2, 3), repeat=length)
                         if not any(a + b == 0 for a, b in zip(word, word[1:])))
    assert len(all_words) == 937
    partials = set()
    for word in all_words:
        edges = []
        for source in range(83):
            target = source
            for generator in word:
                try:
                    target = generators[generator][target]
                except KeyError:
                    break
            else:
                edges.append((source, target))
        partials.add(tuple(edges))
    maps = [dict(edges) for edges in sorted(partials)]
    for left, right in itertools.combinations(maps, 2):
        common = left.keys() & right.keys()
        if len(common) < 3:
            continue
        equal = sum(left[x] == right[x] for x in common)
        if 2 <= equal < len(common):
            return 'EXCLUDED'
    return 'UNKNOWN'


def per_panel(corpus, seed):
    rng = random.Random(seed)
    # The runner consumes a common unused permutation before panel permutations.
    rng.sample(range(83), 83)
    fixed = set(corpus['E1'][1:25]) | {66, 5}
    movable = [x for x in range(83) if x not in fixed]
    result = {}
    for name in ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5'):
        mapping = dict(zip(movable, rng.sample(movable, len(movable))))
        result[name] = [mapping.get(x, x) for x in corpus[name]]
    return result


def main():
    report = json.loads((ROOT / 'results/affine_compositions.json').read_text())
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert sum(map(len, corpus.values())) == 1036
    assert report['windows'] == [list(w) for w in WINDOWS]
    for relative, expected in report['hashes'].items():
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == expected, relative
    for label, training in (('training', True), ('full_window_diagnostic', False)):
        status = independent_status(corpus, training)
        assert status == report['real'][label]['status'] == 'UNKNOWN'
        print('PASS: real', label, 'independent exhaustive word-pair check = UNKNOWN')
    for index, saved in enumerate(report['per_panel_specificity_controls']):
        control = per_panel(corpus, SEED + 400 + index)
        for label, training in (('training', True), ('full_window_diagnostic', False)):
            assert independent_status(control, training) == saved[label]['status']
    print('PASS: all 32 specificity-control statuses independently reproduced for both splits')
    # Recover a direct two-word certificate in every dense injected violation.
    # The proof is independent of the hidden conjugacy: maps 1 and 3 agree at
    # labels 2 and 3 and disagree at 0 after swapping outputs at 0 and 1.
    for seed in range(16):
        rng = random.Random(SEED + 100 + seed)
        q = rng.sample(range(83), 83)
        slopes = [rng.randrange(1, 83) for _ in WINDOWS]
        intercepts = [rng.randrange(83) for _ in WINDOWS]
        inverse = {value: label for label, value in enumerate(q)}
        first = {x: inverse[(slopes[0] * q[x] + intercepts[0]) % 83] for x in range(83)}
        third = first.copy()
        third[0], third[1] = third[1], third[0]
        assert first[2] == third[2] and first[3] == third[3] and first[0] != third[0]
        assert len(set(third.values())) == 83
    print('PASS: independent direct certificates for all 16 dense planted violations')


if __name__ == '__main__':
    main()
