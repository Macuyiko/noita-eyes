"""Frozen N38 preflight; independent comparisons precede all full fits."""
import hashlib
import json
import math
import random
from pathlib import Path

import check
import engine
from inputs import ROOT, SEED, digest, sha, coverage

HERE = Path(__file__).resolve().parent


def random_raw(rng, n, rows, length):
    raw = {}
    for i in range(rows):
        previous, row = 0, []
        for _ in range(length):
            previous = rng.choice([c for c in range(n) if c != previous])
            row.append(previous)
        raw[str(i)] = row
    return raw


def gates():
    result = {}
    rng = random.Random(SEED + 20000)
    matches = []
    for i in range(80):
        m = 2 + i % 5 if i < 64 else 8
        matrix = [[rng.randint(1, 9) for _ in range(m)] for _ in range(m)]
        actual = engine.assignment(matrix)
        assert actual == check.oracle(matrix) == check.backward_assignment(matrix)
        matches.append([digest(matrix), list(actual[0]), str(actual[1]), actual[2], actual[3]])
    result['matching'] = {'matrices': 80, 'size8_matrices': 16, 'records_sha256': digest(matches)}

    rng = random.Random(SEED + 21000)
    separable = []
    for i in range(100):
        raw = random_raw(rng, 17, 3, 40)
        q = [0, 1] + rng.sample(range(2, 17), 15)
        order = list(range(2, 17))
        rng.shuffle(order)
        edges = engine.edges_from(raw)
        hist = engine.histogram(edges, q)
        block = engine.block_from(order, engine.adjacency(edges, 17))
        slots, matrix = engine.costs(edges, q, hist, block)
        pairs = check.literal_pairs(raw)
        assert hist == check.counts_at(pairs, q)
        assert (slots, matrix) == check.matrix_for(pairs, q, hist, block)
        assert engine.assignment(matrix) == check.backward_assignment(matrix)
        assignments = [[slots.index(q[b]) for b in block]]
        assignments += [rng.sample(range(len(block)), len(block)) for _ in range(5)]
        weights = []
        for columns in assignments:
            candidate = q.copy()
            for b, c in zip(block, columns):
                candidate[b] = slots[c]
            weight = math.prod(matrix[row][c] for row, c in enumerate(columns))
            assert weight == check.affected_weight(pairs, hist, candidate, block)
            assert engine.histogram(edges, candidate) == check.counts_at(pairs, candidate)
            assert engine.product(engine.histogram(edges, candidate)) == check.objective(check.counts_at(pairs, candidate))
            weights.append(str(weight))
        separable.append([digest(raw), q, block, digest(matrix), assignments, weights])
    result['separability'] = {'fixtures': 100, 'assignments': 600, 'records_sha256': digest(separable)}

    rng = random.Random(SEED + 22000)
    rejected = []
    for i in range(16):
        raw = {'0': [2, 3, 4, 5, 6, 7, 8, 9, 10, 1, 2]}
        q = [0, 1] + rng.sample(range(2, 11), 9)
        edges = engine.edges_from(raw)
        hist = engine.histogram(edges, q)
        for builder, args in ((engine.costs, (edges, q, hist, [2, 3])),
                              (check.matrix_for, (check.literal_pairs(raw), q, hist, [2, 3]))):
            try:
                builder(*args)
            except AssertionError as error:
                assert str(error) == 'internal edge'
            else:
                raise AssertionError('internal edge accepted')
        rejected.append(digest(q))
    result['internal_edge_negatives'] = {'count': 16, 'keys_sha256': digest(rejected)}

    rng = random.Random(SEED + 23000)
    trajectories = []
    for i in range(32):
        raw = random_raw(rng, 11, 3, 25)
        fitted = engine.fit(raw, SEED + 24000 + i, 3, 9, 11, None)
        assert check.replay(raw, fitted, 11) == 27
        trajectories.append({'index': i, 'raw_sha256': digest(raw), 'fit': fitted})
        if i == 0:
            first = raw
    result['short_trajectories'] = trajectories
    budget = engine.fit(first, SEED + 25000, 3, 7, 11, None)
    assert check.replay(first, budget, 11) == budget['proposals'] == 21
    result['budget_fixture'] = budget
    assert not coverage(first, 12)
    unknown = engine.fit(first, SEED + 25000, 3, 7, 11, 0)
    assert unknown['status'] == 'UNKNOWN_SAFETY_LIMIT'
    assert check.replay(first, unknown, 11) == 0
    result['deadline_fixture'] = unknown
    result['missing_label_coverage_rejected'] = True
    return result


def main():
    output = ROOT / 'results/independent_assignment_preflight.json'
    assert not output.exists(), 'Preserve original preflight outcomes'
    result = gates()
    paths = list(HERE.glob('*.py')) + [HERE / 'PROTOCOL.md', HERE / 'FIXTURES.md']
    report = {'schema': 'eyes-independent-assignment-preflight-v1', 'seed': SEED,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'gates': result}
    check.audit_preflight(report)
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('PASS:80exact matching oracles/100separability fixtures/16internal-edge negatives')
    print('PASS:32independent short trajectory replays/21proposal budget/zero-deadline and missing-label negatives')
    print('Preflight SHA256:', sha(output))


if __name__ == '__main__':
    main()
