"""Independent original-coordinate scan of the fixed zero-cut receipt."""
import hashlib
import itertools
import json
from pathlib import Path

P = Path(__file__).resolve().parent
R = P.parents[1]
data = json.loads((R/'data/corpus.json').read_text())['full']
receipt = json.loads((P/'zero_cut.json').read_text())
for path, key in [(R/'data/corpus.json', 'corpus_sha256'),
                  (P/'zero_cut.py', 'code_sha256'),
                  (P/'ZERO_CUT_PLAN.md', 'plan_sha256')]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt[key]
assert sum(map(len, data.values())) == 1036
eligible = [n for n in data if 0 in data[n]]
assert set(eligible) == set(receipt['eligible'])
assert len(receipt['pairs']) == 15
for pair, (a, b) in zip(receipt['pairs'], itertools.combinations(eligible, 2)):
    assert (pair['a'], pair['b']) == (a, b)
    x, y = data[a], data[b]
    z, w = x.index(0), y.index(0)
    assert x.count(0) == y.count(0) == 1
    for direction, field in [(1, 'after'), (-1, 'before')]:
        count = 0
        crossed = False
        for distance in range(1, min(len(x), len(y))):
            i, j = z+direction*distance, w+direction*distance
            if x[i % len(x)] != y[j % len(y)]:
                break
            count += 1
            crossed |= not(0 <= i < len(x) and 0 <= j < len(y))
        assert count == pair[field]
        assert crossed == pair[field+'_crosses_boundary']
    count = 0
    for i in range(min(len(x), len(y))):
        if x[i] != y[i]:
            break
        count += 1
    assert count == pair['original_common_prefix']
assert max(p['after'] for p in receipt['pairs']) == 1
assert max(p['before'] for p in receipt['pairs']) == 3
assert not any(p['after_crosses_boundary'] or p['before_crosses_boundary']
               for p in receipt['pairs'])
print('PASS: all 15 pairs, original-index runs and boundary flags; full 1036 corpus.')
