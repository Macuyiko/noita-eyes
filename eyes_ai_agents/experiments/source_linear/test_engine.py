"""N53 finite preflight, before full source scans and never on target equations."""
import itertools
import json
import random
from pathlib import Path

import numba
import numpy as np

import check
import engine as e

HERE = Path(__file__).resolve().parent


def main():
    output = e.ROOT / 'results/source_linear_preflight.json'
    assert not output.exists(), 'Preserve original preflight'
    assert (np.__version__, numba.__version__) == ('2.5.4', '0.68.1')
    generator = random.Random(e.seed('field', 0))
    systems = []
    for i in range(128):
        n = 1 + i % 3
        matrix = [[generator.randrange(5) for _ in range(n + 1)] for _ in range(1 + i % 7)]
        valid, basis, active = e.eliminate(np.array(matrix, dtype=np.int64), 5)
        solutions = [v for v in itertools.product(range(5), repeat=n)
                     if all(sum(a * b for a, b in zip(row[:-1], v)) % 5 == row[-1] for row in matrix)]
        assert valid == bool(solutions)
        systems.append({'variables': n, 'matrix': matrix, 'consistent': bool(valid),
                        'basis': basis.tolist(), 'active': active.tolist()})
    tiny = []
    for i in range(64):
        generator = random.Random(e.seed('tiny', i))
        q = [0, 1] + generator.sample(range(2, 5), 3)
        s = generator.sample(range(1, 5), 2)
        values = [generator.randrange(2) for _ in range(8)]
        raw = {}
        for panel, at in (('A', 0), ('B', 4)):
            coordinate, row = 0, []
            for c in values[at:at + 4]:
                coordinate = (coordinate + s[c]) % 5
                row.append(q.index(coordinate))
            raw[panel] = row
        descriptors, forms = e.describe(raw, 5)
        statuses = []
        for text in itertools.product(range(2), repeat=8):
            status = int(e.classify(e.table(text, 2), 0, descriptors, forms, 5)[0])
            statuses.append(status)
        # Source positions2/3/6/7 are suffixes, and may not affect inference.
        altered = values[:]
        for t in (2, 3, 6, 7):
            altered[t] ^= 1
        assert e.recover(e.table(values, 2), 0, descriptors, forms, 5) == e.recover(e.table(altered, 2), 0, descriptors, forms, 5)
        tiny.append({'index': i, 'raw': raw, 'q': q, 's': s, 'plain': values, 'statuses': statuses})
    descriptors, forms = e.describe(tiny[0]['raw'], 5)
    test_table = e.table([0] * 9, 2)
    budget = {}
    for label, limit in (('zero', 0), ('one', 1), ('two', 2)):
        status, complete = e.scan(test_table, descriptors, forms, 8, limit, 5)
        budget[label + '_tested'] = len(status)
        budget[label + '_complete'] = bool(complete)
    negatives = []
    for label, q, s in (
        ('duplicate_q', [0, 1, 2, 3, 3], [1, 2]),
        ('zero_s', [0, 1, 2, 3, 4], [0, 2]),
        ('duplicate_s', [0, 1, 2, 3, 4], [2, 2]),
        ('wrong_gauge', [1, 0, 2, 3, 4], [1, 2]),
    ):
        try:
            e.validate_key(q, s, 5)
        except AssertionError:
            negatives.append(label)
        else:
            raise AssertionError('Invalid key accepted')
    frankenstein, fm = e.source('frankenstein')
    holmes, hm = e.source('holmes')
    corpus = e.ROOT / 'data/corpus.json'
    assert e.sha(corpus) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads(corpus.read_text(encoding='utf-8'))['full']
    assert tuple(len(raw[n]) for n in e.NAMES) == e.LENGTHS and sum(map(len, raw.values())) == 1036
    assert len(frankenstein) - 1036 + 1 == 331357 < 400000 and len(holmes) >= 1036
    report = {'schema': 'eyes-source-linear-preflight-v1',
              'hashes': {p.relative_to(e.ROOT).as_posix(): e.sha(p) for p in (
                  HERE / 'PROTOCOL.md', HERE / 'engine.py', HERE / 'check.py', Path(__file__), corpus,
                  e.ROOT / fm['path'], e.ROOT / hm['path'])},
              'field_systems': systems, 'tiny_models': tiny, 'budget_tests': budget,
              'negative_key_fixtures_rejected': negatives, 'source_suffix_leak_tests': 64,
              'sources': {'frankenstein': fm, 'holmes': hm}, 'preflight_gate_passed': True,
              'target_fits': 0, 'full_scans': 0}
    # Independently certify the original in-memory outcome BEFORE it is admitted.
    audit = check.verify_preflight(report)
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('PASS N53 original preflight', audit)
    print('Preflight SHA256:', e.sha(output))


if __name__ == '__main__':
    main()
