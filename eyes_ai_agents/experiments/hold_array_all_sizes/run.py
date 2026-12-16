import hashlib
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def encode(key, m, codes):
    L = len(key)-m
    A, H = list(key[:L]), list(key[L:])
    out = []
    for p in codes:
        out.append(A[p])
        A[p], H[p] = H[p], A[p]
        A = A[1:]+A[:1]
    return out


def domains(rows, n, m):
    L = n-m
    hits = {x: [] for x in range(n)}
    for row in rows:
        seen = set()
        for t, x in enumerate(row):
            if x not in seen:
                hits[x].append(t)
                seen.add(x)
    d = []
    for x in range(n):
        slots = []
        for r in range(n):
            if r < L:
                good = all((r-t) % L < m for t in hits[x])
            else:
                p = r-L
                good = all(any((p-t+j) % L < m for j in range(t)) for t in hits[x])
            if good:
                slots.append(r)
        d.append(slots)
    return d


def match(d):
    n = len(d)
    owner = [-1]*n
    def augment(x, seen):
        for r in d[x]:
            if r in seen:
                continue
            seen.add(r)
            if owner[r] == -1 or augment(owner[r], seen):
                owner[r] = x
                return True
        return False
    for x in range(n):
        augment(x, set())
    assigned = {x for x in owner if x >= 0}
    if len(assigned) == n:
        positions = [-1]*n
        for r, x in enumerate(owner):
            positions[x] = r
        return {'status': 'RELAXATION_MATCHING', 'positions': positions}
    left = set(range(n))-assigned
    right = set()
    frontier = list(left)
    while frontier:
        x = frontier.pop()
        for r in d[x]:
            right.add(r)
            y = owner[r]
            assert y >= 0
            if y not in left:
                left.add(y)
                frontier.append(y)
    assert len(right) < len(left)
    return {'status': 'REJECT_HALL', 'left': sorted(left), 'neighbors': sorted(right)}


def main():
    assert match([[]])['status'] == 'REJECT_HALL'
    assert match([[0], [0]])['status'] == 'REJECT_HALL'
    assert match([[0, 1], [0, 1]])['status'] == 'RELAXATION_MATCHING'
    tiny_words = 0
    for n in range(2, 6):
        for m in range(1, n//2+1):
            for key in itertools.permutations(range(n)):
                inv = {x: r for r, x in enumerate(key)}
                for length in range(6):
                    for word in itertools.product(range(m), repeat=length):
                        row = encode(key, m, word)
                        d = domains([row], n, m)
                        assert all(inv[x] in d[x] for x in range(n))
                        tiny_words += 1
    lengths = [99, 103, 118, 102, 137, 124, 119, 120, 114]
    fixtures = []
    for m in range(1, 42):
        rng = random.Random(323000+m)
        key = list(range(83))
        rng.shuffle(key)
        words = [[rng.randrange(m) for _ in range(length)] for length in lengths]
        rows = [encode(key, m, word) for word in words]
        d = domains(rows, 83, m)
        assert all(key.index(x) in d[x] for x in range(83))
        assert match(d)['status'] == 'RELAXATION_MATCHING'
        fixtures.append({'m': m, 'key': key, 'key_sha256': digest(key), 'words': words, 'rows': rows})
    # Actual corpus is opened only after all supplied-key preflights.
    path = ROOT/'data/corpus.json'
    corpus = json.loads(path.read_text(encoding='utf-8'))
    names = corpus['names']
    raw = [corpus['full'][name] for name in names]
    assert sum(map(len, raw)) == 1036 and list(map(len, raw)) == lengths
    cases = []
    for h in (0, 1):
        for m in range(1, 42):
            d = domains([row[h:] for row in raw], 83, m)
            cases.append({'h': h, 'm': m, 'domains': d, 'decision': match(d)})
    controls = []
    for seed in range(16):
        key = list(range(83))
        random.Random(323100+seed).shuffle(key)
        renamed = [[key[x] for x in row] for row in raw]
        for case in cases:
            d = domains([row[case['h']:] for row in renamed], 83, case['m'])
            assert all(d[key[x]] == case['domains'][x] for x in range(83))
            assert match(d)['status'] == case['decision']['status']
        controls.append({'key': key, 'key_sha256': digest(key)})
    result = {'corpus_sha256': sha(path), 'plan_sha256': sha(HERE/'PLAN.md'),
              'producer_sha256': sha(Path(__file__)), 'tiny_physical_words': tiny_words,
              'fixtures': fixtures, 'cases': cases, 'controls': controls,
              'coordinates': 'raw zero-based header-inclusive half-open; local first-hit t=raw-h'}
    (HERE/'result.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    for h in (0, 1):
        print('h', h, 'matching sizes:', [c['m'] for c in cases if c['h'] == h and c['decision']['status'] == 'RELAXATION_MATCHING'])
        print('h', h, 'rejected sizes:', [c['m'] for c in cases if c['h'] == h and c['decision']['status'] == 'REJECT_HALL'])
    print('tiny physical words', tiny_words)


if __name__ == '__main__':
    main()
