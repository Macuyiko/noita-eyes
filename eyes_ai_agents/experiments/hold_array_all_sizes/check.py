import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def digest(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def independent_domains(rows, n, m):
    L = n-m
    possible = [set(range(n)) for _ in range(n)]
    for row in rows:
        for x in set(row):
            t = row.index(x)
            active = {(t+p) % L for p in range(m)}
            # For hold p>0, release one step before output is admissible in
            # the algebraic relaxation; hold0 needs L-m+1 steps at minimum.
            holds = {L+p for p in range(1, m)} if t > 0 else set()
            if t >= L-m+1:
                holds.add(L)
            possible[x] &= active | holds
    return [sorted(s) for s in possible]


def position_trace(key, m, word):
    n, L = len(key), len(key)-m
    positions = [key.index(x) for x in range(n)]
    out = []
    for p in word:
        out.append(positions.index(p))
        for x, r in enumerate(positions):
            if r == p:
                positions[x] = L+p
            elif r == L+p:
                positions[x] = (p-1) % L
            elif r < L:
                positions[x] = (r-1) % L
    return out


def certificate(d, decision):
    if decision['status'] == 'REJECT_HALL':
        left, neighbors = decision['left'], decision['neighbors']
        assert len(left) == len(set(left)) and all(0 <= x < len(d) for x in left)
        assert sorted({r for x in left for r in d[x]}) == neighbors
        assert len(neighbors) < len(left)
    else:
        assert decision['status'] == 'RELAXATION_MATCHING'
        positions = decision['positions']
        assert sorted(positions) == list(range(len(d)))
        assert all(r in d[x] for x, r in enumerate(positions))


def tiny_automaton():
    checks = 0
    for n in range(2, 10):
        for m in range(1, n//2+1):
            L = n-m
            for start in range(n):
                reachable = {start}
                for t in range(13):
                    feasible = any(r < m for r in reachable)
                    # Construct a one-label first-hit constraint without using
                    # an out-of-alphabet dummy output.
                    active = {(t+p) % L for p in range(m)}
                    holds = ({L+p for p in range(1, m)} if t else set())
                    if t >= L-m+1:
                        holds.add(L)
                    if feasible:
                        assert start in active | holds
                    nxt = set()
                    for r in reachable:
                        for p in range(m):
                            if r == p:
                                continue  # forbidden earlier emission
                            if r == L+p:
                                nxt.add((p-1) % L)
                            elif r < L:
                                nxt.add((r-1) % L)
                            else:
                                nxt.add(r)
                    reachable = nxt
                    checks += 1
    return checks


def main():
    report = json.loads((HERE/'result.json').read_text(encoding='utf-8'))
    corpus = json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'))
    assert report['corpus_sha256'] == sha(ROOT/'data/corpus.json')
    assert report['plan_sha256'] == sha(HERE/'PLAN.md')
    assert report['producer_sha256'] == sha(HERE/'run.py')
    automaton_checks = tiny_automaton()
    tiny_count = 0
    for n in range(2, 6):
        for m in range(1, n//2+1):
            for key in itertools.permutations(range(n)):
                for length in range(6):
                    for word in itertools.product(range(m), repeat=length):
                        row = position_trace(key, m, word)
                        d = independent_domains([row], n, m)
                        assert all(key.index(x) in d[x] for x in range(n))
                        tiny_count += 1
    assert tiny_count == report['tiny_physical_words'] == 9984
    assert [f['m'] for f in report['fixtures']] == list(range(1, 42))
    for fixture in report['fixtures']:
        key, m = fixture['key'], fixture['m']
        assert sorted(key) == list(range(83)) and digest(key) == fixture['key_sha256']
        for word, row in zip(fixture['words'], fixture['rows'], strict=True):
            assert position_trace(key, m, word) == row
        d = independent_domains(fixture['rows'], 83, m)
        assert all(key.index(x) in d[x] for x in range(83))
    raw = [corpus['full'][name] for name in corpus['names']]
    assert sum(map(len, raw)) == 1036
    assert [(c['h'], c['m']) for c in report['cases']] == [(h,m) for h in (0,1) for m in range(1,42)]
    for case in report['cases']:
        d = independent_domains([r[case['h']:] for r in raw], 83, case['m'])
        assert d == case['domains']
        certificate(d, case['decision'])
    assert len(report['controls']) == 16
    for control in report['controls']:
        key = control['key']
        assert sorted(key) == list(range(83)) and digest(key) == control['key_sha256']
        mapped = [[key[x] for x in row] for row in raw]
        for case in report['cases']:
            d = independent_domains([r[case['h']:] for r in mapped], 83, case['m'])
            assert all(d[key[x]] == case['domains'][x] for x in range(83))
            cert = dict(case['decision'])
            if cert['status'] == 'REJECT_HALL':
                cert['left'] = [key[x] for x in cert['left']]
            else:
                old = cert['positions']
                positions = [None]*83
                for x in range(83):
                    positions[key[x]] = old[x]
                cert['positions'] = positions
            certificate(d, cert)
    result = {'status': 'PASS', 'result_sha256': sha(HERE/'result.json'),
              'checker_sha256': sha(Path(__file__)), 'tiny_words': tiny_count,
              'one_token_automaton_cases': automaton_checks,
              'relaxation_sizes': {str(h): [c['m'] for c in report['cases'] if c['h']==h and c['decision']['status']=='RELAXATION_MATCHING'] for h in (0,1)}}
    (HERE/'check.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
