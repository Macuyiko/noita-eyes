"""N207 finite structural certificates; stdlib only, no search frameworks."""
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest = lambda x: hashlib.sha256(json.dumps(x, separators=(',', ':')).encode()).hexdigest()


def cycles(f):
    unseen = set(range(len(f)))
    out = []
    while unseen:
        x = min(unseen)
        c = []
        while x in unseen:
            unseen.remove(x)
            c.append(x)
            x = f[x]
        assert x == c[0]
        out.append(c)
    return out


def union(f, S):
    return set().union(*(set(c) for c in cycles(f) if set(c) & ({0} | set(S))))


def forward(C, f):
    D = [None] * len(C)
    for p, c in enumerate(C):
        D[f[p]] = c
    return D


def gaps(rows, names, body=False):
    found = {}
    count = 0
    for name, row in zip(names, rows):
        last = {}
        for t in range(int(body), 2 * len(row) // 3):
            c = row[t]
            if c in last:
                d = t - last[c]
                count += 1
                found.setdefault(d, {'panel': name, 'card': c, 'previous': last[c],
                                     'current': t, 'interval': [last[c], t + 1]})
            last[c] = t
    return {'events': count, 'distinct_gaps': sorted(found),
            'certificate': [{'gap': d, **found[d]} for d in sorted(found) if d <= 41][:31]}


def classify(f):
    cs = cycles(f)
    r = next(len(c) for c in cs if 0 in c)
    if max(map(len, cs)) <= 2:
        return 'involution', r
    if r >= 41:
        return 'long_output', r
    if r == 1 and sorted(map(len, cs)) in ([1, 82], [1, 41, 41]):
        return 'fixed_output', r
    return 'UNKNOWN', r


def canonical(f):
    assert f[0] == 0
    cs = [c for c in cycles(f) if c != [0]]
    ds = {len(c) for c in cs}
    assert len(ds) == 1
    d = ds.pop()
    stride = (82 // d) % 82
    phi = [0] * 83
    for k, c in enumerate(cs):
        for j, p in enumerate(c):
            phi[p] = 1 + (k + stride * j) % 82
    assert sorted(phi) == list(range(83))
    assert all(phi[f[p]] == (0 if p == 0 else 1 + (phi[p] - 1 + stride) % 82)
               for p in range(83))
    return stride, phi


def tiny():
    receipts = []
    for n in range(2, 7):
        for f in itertools.permutations(range(n)):
            if not all(f[f[x]] == x for x in range(n)):
                continue
            for bits in range(1 << n):
                S = [s for s in range(n) if bits >> s & 1]
                U = union(f, S)
                assert len(U) <= 2 * (len(S) + 1)
                seen, todo = {0}, [0]
                while todo:
                    p = todo.pop()
                    for s in S:
                        q = f[p]
                        q = s if q == 0 else 0 if q == s else q
                        assert q in U
                        if q not in seen:
                            seen.add(q)
                            todo.append(q)
                assert seen <= U
                for s in S:
                    assert {s if f[p] == 0 else 0 if f[p] == s else f[p] for p in U} == U
                receipts.append([n, list(f), bits, sorted(U), sorted(seen)])
    assert len(receipts) == 5896
    return {'cases': len(receipts), 'receipt_sha256': digest(receipts)}


def affine_classes():
    assert all(83 % d for d in range(2, 10))
    records = []
    for a in range(1, 83):
        for b in range(83):
            f = [(a * p + b) % 83 for p in range(83)]
            assert sorted(f) == list(range(83))
            family, r = classify(f)
            rec = {'a': a, 'b': b, 'family': family, 'output_cycle': r,
                   'cycle_lengths': sorted(map(len, cycles(f)))}
            if family == 'fixed_output':
                stride, phi = canonical(f)
                rec.update(stride=stride, phi=phi)
            records.append(rec)
    return records


def fixture(seed, i, lengths):
    rng = random.Random(seed)
    def order(a):
        return len(next(c for c in cycles([(a*x) % 83 for x in range(83)]) if 1 in c))
    a41 = next(a for a in range(2, 83) if order(a) == 41)
    a82 = next(a for a in range(2, 83) if order(a) == 82)
    j, k = divmod(i, 4)
    if k == 0:
        a, b = 1, 0
    elif k == 1:
        a, b = 82, j % 2
    elif k == 2:
        a, b = [1, a41, a82][j % 3], 1
    else:
        a, b = [a41, a82][j % 2], 0
    C = list(range(83)); rng.shuffle(C)
    rest = list(range(1, 83)); rng.shuffle(rest)
    q = [0] + rest
    f = [None] * 83
    for p in range(83):
        f[q[p]] = q[(a*p+b) % 83]
    S = sorted(rng.sample([s for s in range(83) if s != f[0]], 30))
    views = []
    family, r = classify(f)
    inv = [f.index(p) for p in range(83)]
    for body in [False, True]:
        headers, selectors, rows, state_receipts = [], [], [], []
        for n in lengths:
            D = C[:]
            h = rng.randrange(83) if body else None
            ss = [rng.choice(S) for _ in range(n-int(body))]
            row, states = [], []
            if body:
                p = D.index(h); D[0], D[p] = D[p], D[0]
                row.append(D[0]); states.append(D[:])
            for s in ss:
                D = forward(D, f)
                D[0], D[s] = D[s], D[0]
                row.append(D[0]); states.append(D[:])
            assert all(x != y for x, y in zip(row, row[1:]))
            if f[0] == 0:
                stride, phi = canonical(f)
                initial = C[:] if body else forward(C, f)
                # Ordinary first base is absorbed in the common reset.
                first_rank = initial.index(h) if body else ss[0]
                initial[0], initial[first_rank] = initial[first_rank], initial[0]
                assert initial == states[0]
                canon = [None] * 83
                for p, c in enumerate(initial): canon[phi[p]] = c
                for t, s in enumerate(ss if body else ss[1:], 1):
                    rr = inv[s]
                    assert rr != 0
                    initial[0], initial[rr] = initial[rr], initial[0]
                    initial = forward(initial, f)
                    assert initial == states[t]
                    cr = phi[rr]
                    canon[0], canon[cr] = canon[cr], canon[0]
                    nxt = [canon[0]] + [None]*82
                    for p in range(1, 83): nxt[1+(p-1+stride)%82] = canon[p]
                    canon = nxt
                    assert all(canon[phi[p]] == initial[p] for p in range(83))
            if family == 'involution':
                labels = {C[p] for p in union(f, S)}
                assert set(row) <= labels | ({h} if body else set())
            last = {}
            for t, c in enumerate(row):
                if c in last and t-last[c] <= r:
                    d = t-last[c]
                    pos = 0
                    for _ in range(d): pos = f[pos]
                    assert ss[t-int(body)] == pos and pos in S
                last[c] = t
            rows.append(row); headers.append(h); selectors.append(ss)
            state_receipts.append(digest(states))
        g = gaps(rows, list(range(9)), body)
        eligible = [d for d in g['distinct_gaps'] if d <= r]
        assert len(eligible) <= len(S)
        views.append({'framing': 'B' if body else 'A', 'headers': headers,
                      'selectors': selectors, 'rows': rows, 'state_sha256': state_receipts,
                      'eligible_repeat_gaps': eligible})
    key = {'a': a, 'b': b, 'C': C, 'q': q, 'f': f, 'S': S}
    return {'seed': seed, 'family': family, 'key': key, 'key_sha256': digest(key), 'views': views}


def dependencies():
    paths = {'results/base_cycle.json', 'results/base_cycle_audit.json',
             'experiments/base_cycle/check.py', 'experiments/base_cycle/run.py'}
    for folder in ['iv_reserve_bounds', 'iv_reserve_budget']:
        for name in ['audit.json', 'report.json', 'check.py', 'run.py', 'PROTOCOL.md']:
            paths.add(f'experiments/{folder}/{name}')
    for name in ['inputs.json', 'registration_receipt.json', 'audit_core.py', 'preflight.json']:
        paths.add(f'experiments/iv_reserve_budget/{name}')
    paths.add('experiments/finnish_fixed_top/inputs.json')
    return {p: sha(ROOT/p) for p in sorted(paths)}


def main():
    corpus = json.loads((ROOT/'data/corpus.json').read_text())
    lengths = [len(corpus['full'][n]) for n in corpus['names']]
    # All calibration and finite mechanics BEFORE evaluating new target bounds.
    calibration = tiny()
    classes = affine_classes()
    plants = [fixture(207001+i, i, lengths) for i in range(32)]
    inputs = {'names': corpus['names'], 'lengths': lengths, 'fixtures': plants,
              'bindings': dependencies()}
    old = json.loads((ROOT/'experiments/iv_reserve_budget/inputs.json').read_text())
    inputs['datasets'] = old['datasets']
    assert inputs['datasets'][0]['rows'] == [corpus['full'][n] for n in corpus['names']]
    (P/'inputs.json').write_text(json.dumps(inputs, indent=2)+'\n')
    prior = json.loads((ROOT/'experiments/iv_reserve_budget/audit.json').read_text())
    records = []
    for dataset in inputs['datasets']:
        rows = dataset['rows']
        V = sorted({c for row in rows for c in row[:2*len(row)//3]})
        H = sorted({row[0] for row in rows})
        known_fixed = next(x for x in prior['dataset_summary'] if x['name'] == dataset['name'])['both_representatives_excluded']
        for body in [False, True]:
            g = gaps(rows, inputs['names'], body)
            branches = {'involution': len(V) > 62 + (len(H) if body else 0),
                        'long_output': len(g['certificate']) == 31,
                        'fixed_output': known_fixed and all(x != y for row in rows for x,y in zip(row,row[1:]))}
            records.append({'dataset': dataset['name'], 'framing': 'B' if body else 'A',
                            'raw_sha256': digest(rows), 'prefix_cells': sum(2*len(r)//3-int(body) for r in rows),
                            'alphabet': V, 'headers': H, 'involution_upper': 62+(len(H) if body else 0),
                            'gaps': g, 'excluded_branches': branches,
                            'status': 'EXCLUDED' if all(branches.values()) and all(c['family']!='UNKNOWN' for c in classes) else 'UNKNOWN'})
    report = {'status': 'COMPLETE_STRUCTURAL_EVALUATION', 'calibration': calibration,
              'affine_partition': dict(Counter(x['family'] for x in classes)), 'classes': classes,
              'source_views': 64, 'source_cells': 64*sum(lengths), 'results': records,
              'coordinates': 'zero-based/header-inclusive/half-open', 'full_cells': sum(lengths),
              'suffix_cells_unused': sum(n-2*n//3 for n in lengths),
              'bindings': {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [P/'PROTOCOL.md',Path(__file__),P/'inputs.json']},
              'dependency_scope': 'Reuses prior independent N40/N183/N187 audits; not a new replay of their million closed proof nodes. New certificates independently checked in check.py.'}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','calibration','affine_partition','source_views','source_cells']}))
    print([(r['dataset'],r['framing'],len(r['alphabet']),len(r['gaps']['certificate']),r['status']) for r in records])


if __name__ == '__main__': main()
