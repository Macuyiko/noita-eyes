"""N41 preregistered preflight before any full-sized recovery fits."""
import hashlib
import itertools
import json
import random
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

import check
import engine
from inputs import ROOT, SEED, digest, sha, encode

HERE = Path(__file__).resolve().parent


def gates():
    output = {}
    checksum, cases = hashlib.sha256(), 0
    for initial in itertools.permutations(range(5)):
        for selectors in itertools.product(range(1, 5), repeat=4):
            raw = encode(selectors, initial)
            labels, streams = engine.tokens({'0': raw}, initial[0], 5)
            predicted = [1 + (initial.index(labels[b]) - 1 + t) % 4 for b, t in streams['0']]
            assert predicted == list(selectors)
            assert raw == check.physical(selectors, initial)
            checksum.update((json.dumps([list(initial), list(selectors), raw, streams['0']], separators=(',', ':')) + '\n').encode())
            cases += 1
    rng, negatives = random.Random(SEED + 29000), []
    for _ in range(16):
        initial = rng.sample(range(5), 5)
        try:
            engine.tokens({'0': [initial[0]]}, initial[0], 5)
        except ValueError as error:
            assert str(error) == 'ZERO_SELECTOR_REQUIRED'
        else:
            raise AssertionError('selector0 negative accepted')
        negatives.append(initial)
    output['mechanics'] = {'cases': cases, 'records_sha256': checksum.hexdigest(),
                           'zero_negatives': 16, 'negative_keys_sha256': digest(negatives)}
    assert output['mechanics'] == check.mechanics_gate()

    rng, records = random.Random(SEED + 20000), []
    for i in range(128):
        m = 2 + i % 5
        matrix = [[rng.randint(0, 20) for _ in range(m)] for _ in range(m)]
        rows, columns = linear_sum_assignment(matrix)
        cost = sum(matrix[int(r)][int(c)] for r, c in zip(rows, columns))
        oracle = min(sum(matrix[r][c] for r, c in enumerate(p)) for p in itertools.permutations(range(m)))
        assert cost == oracle == check.certify(matrix, columns.tolist())
        records.append([digest(matrix), cost])
    output['matching'] = {'matrices': 128, 'records_sha256': digest(records)}
    assert output['matching'] == check.matching_gate()
    try:
        check.certify([[0, 2], [2, 0]], [1, 0])
    except AssertionError:
        pass
    else:
        raise AssertionError('suboptimal assignment certificate accepted')

    rng, records = random.Random(SEED + 21000), []
    for i in range(128):
        initial = rng.sample(range(9), 9)
        active = rng.sample(range(1, 9), 3)
        selectors = {str(j): [rng.choice(active) for _ in range(12)] for j in range(3)}
        raw = {name: encode(row, initial) for name, row in selectors.items()}
        labels, streams, counts, anchor, locked = engine.table(raw, initial[0], 9)
        clabels, cstreams, times, canchor, clocked = check.occurrences(raw, initial[0], 9)
        assert (labels, streams, anchor, locked) == (clabels, cstreams, canchor, clocked)
        trials = []
        for _ in range(8):
            q = [0] * 8
            for b, p in zip([b for b in range(8) if b != anchor], rng.sample(range(1, 8), 7)):
                q[b] = p
            mask = sorted(locked + rng.sample(sorted(set(range(8)) - set(locked)), 3 - len(locked)))
            matrix = engine.costs(counts, mask)
            assert np.array_equal(matrix, check.cost_matrix(times, mask))
            direct = sum((q[b] + t) % 8 not in mask for row in streams.values() for b, t in row)
            assert direct == int(sum(matrix[b, p] for b, p in enumerate(q)))
            assert engine.histogram(counts, q).sum() == 36
            trials.append([q, mask, direct, digest(matrix.tolist())])
        records.append([digest(raw), labels[anchor], locked, trials])
    output['costs'] = {'fixtures': 128, 'direct_assignments': 1024, 'records_sha256': digest(records)}
    assert output['costs'] == check.cost_gate()

    rng, short = random.Random(SEED + 22000), []
    for i in range(32):
        initial = rng.sample(range(11), 11)
        active = rng.sample(range(1, 11), 4)
        selectors = {str(j): [rng.choice(active) for _ in range(25)] for j in range(3)}
        raw = {name: encode(row, initial) for name, row in selectors.items()}
        fit = engine.fit(raw, initial[0], SEED + 23000 + i, 11, 4, 3, 7, None)
        assert check.replay(raw, initial[0], fit, 11, 4) == 21
        short.append({'index': i, 'raw_sha256': digest(raw), 'fit': fit})
        if i == 0:
            first, firstH = raw, initial[0]
    output['short'] = short
    output['budget'] = engine.fit(first, firstH, SEED + 24000, 11, 4, 3, 7, None)
    output['deadline'] = engine.fit(first, firstH, SEED + 24000, 11, 4, 3, 7, 0)
    assert check.replay(first, firstH, output['budget'], 11, 4) == 21
    assert check.replay(first, firstH, output['deadline'], 11, 4) == 0
    return output


def main():
    path = ROOT / 'results/reserve_assignment_preflight.json'
    assert not path.exists(), 'Preserve original N41 preflight'
    result = gates()
    paths = list(HERE.glob('*.py')) + [HERE / 'PROTOCOL.md']
    report = {'schema': 'eyes-reserve-assignment-preflight-v1', 'seed': SEED,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths}, 'gates': result}
    check.audit_preflight(report)
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('PASS:N41mechanics/matching/costs/whole-iteration duals/masks/streams/budgets/UNKNOWNpreflight')
    print('Preflight SHA256:', sha(path))


if __name__ == '__main__':
    main()
