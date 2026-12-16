import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
r = json.loads((HERE / 'result.json').read_bytes())
for name, sha in r['hashes'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha
corpus = json.loads((ROOT / 'data/corpus.json').read_bytes())
prior = json.loads((ROOT / 'experiments/xgak_policy_closure/result.json').read_bytes())
order = {name: i for i, name in enumerate(corpus['names'])}
for policy in prior['policies']:
    offsets = defaultdict(set)
    for group in policy['groups']:
        for (a, t), (b, u) in itertools.combinations(sorted(group, key=lambda s: (order[s[0]], s[1])), 2):
            offsets[a, b, u - t].add(t + 1)
    expected = {}
    run_count = 0
    for (a, b, delta), positions in offsets.items():
        for lo in sorted(t for t in positions if t - 1 not in positions):
            hi = lo + 1
            while hi in positions:
                hi += 1
            run_count += 1
            pairs = list(zip(corpus['full'][a][lo:hi], corpus['full'][b][lo+delta:hi+delta]))
            edges = [(i, j) for i, j in itertools.combinations(range(len(pairs)), 2)
                     if (pairs[i][0] == pairs[j][0]) ^ (pairs[i][1] == pairs[j][1])]
            if edges:
                expected[(a, b, lo, hi, delta)] = edges
    report = r['policies'][policy['name']]
    assert report['run_count'] == run_count
    for case in report['conflicts']:
        a, lo, hi = case['left']
        b, start, end = case['right']
        delta = start - lo
        assert end == hi + delta
        edges = expected.pop((a, b, lo, hi, delta))
        assert case['conflicts'] == [list(edge) for edge in edges]
        vertices = sorted(set(itertools.chain.from_iterable(edges)))
        for size in range(len(vertices) + 1):
            options = [[lo + t for t in subset] for subset in itertools.combinations(vertices, size)
                       if all(i in subset or j in subset for i, j in edges)]
            if options:
                assert size == case['minimum'] == case['oracle'] and options == case['covers']
                break
    assert not expected
print('PASS: independent enumeration of policy runs and all minimum covers')
