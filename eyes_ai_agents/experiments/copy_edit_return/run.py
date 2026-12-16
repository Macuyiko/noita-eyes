import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SEEDS = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33),
         ('E4', 68, 'W4', 71, 34), ('W1', 33, 'W1', 63, 33)]
GAPS = [(0, 0)] + [(k, 0) for k in range(1, 4)] + [(0, k) for k in range(1, 4)]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freeze(a, b):
    f = dict(zip(a, b))
    assert len(a) == len(b) and len(set(f.values())) == len(f)
    assert all(f[x] == y for x, y in zip(a, b))
    return f


def continuation(a, b, i, j, f):
    hits = []
    while len(hits) < 32:
        x, y = i + len(hits), j + len(hits)
        if x >= len(a) or y >= len(b):
            return dict(hits=hits, stop='END', at=[x, y])
        if a[x] not in f:
            return dict(hits=hits, stop='UNKNOWN_SOURCE', at=[x, y], raw=[a[x], b[y]])
        if f[a[x]] != b[y]:
            return dict(hits=hits, stop='WRONG_PREDICTION', at=[x, y],
                        raw=[a[x], b[y]], predicted=f[a[x]])
        hits.append([x, y, a[x], b[y]])
    return dict(hits=hits, stop='CAP', at=[i + 32, j + 32])


def scan(c):
    out = []
    for an, i, bn, j, n in SEEDS:
        a, b = c[an], c[bn]
        f = freeze(a[i:i+n], b[j:j+n])
        out.append(dict(seed=[an, i, bn, j, n], mapping=sorted(f.items()),
                        cases=[dict(gap=[u, v], **continuation(a, b, i+n+u, j+n+v, f))
                               for u, v in GAPS]))
    return out


def checks():
    f = {i: (i + 37) % 83 for i in range(30)}
    a0 = list(range(30))
    tail = [(7*i + 3) % 30 for i in range(20)]
    b0 = [f[x] for x in a0]
    tests = []
    for u, v in GAPS[1:]:
        a = a0 + [82]*u + tail
        b = b0 + [82]*v + [f[x] for x in tail]
        frozen = freeze(a[:30], b[:30])
        r = continuation(a, b, 30+u, 30+v, frozen)
        assert len(r['hits']) == 20 and r['stop'] == 'END'
        b[30+v] = 81
        negative = continuation(a, b, 30+u, 30+v, frozen)
        assert not negative['hits'] and negative['stop'] == 'WRONG_PREDICTION'
        tests.append(dict(gap=[u, v], recovered=len(r['hits']), negative=negative['stop']))
    return tests


def main():
    p = ROOT/'data/corpus.json'
    assert digest(p) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c = json.loads(p.read_text())['full']
    assert sum(map(len, c.values())) == 1036
    actual = scan(c)
    renamed = scan({name: [(17*x+9) % 83 for x in a] for name, a in c.items()})
    for s, t in zip(actual, renamed):
        for x, y in zip(s['cases'], t['cases']):
            assert (x['gap'], len(x['hits']), x['stop'], x['at']) == (y['gap'], len(y['hits']), y['stop'], y['at'])
    result = dict(input_sha256=digest(p), plan_sha256=digest(HERE/'PLAN.md'),
                  code_sha256=digest(Path(__file__)), coordinates='zero-based header-inclusive half-open',
                  recovery=checks(), cases=actual, invariance='PASS',
                  criterion_met=any(len(x['hits']) >= 8 for s in actual for x in s['cases']))
    (HERE/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    for s in actual:
        print(s['seed'], [(x['gap'], len(x['hits']), x['stop']) for x in s['cases']])
    print('eight-hit criterion:', result['criterion_met'])


if __name__ == '__main__':
    main()
