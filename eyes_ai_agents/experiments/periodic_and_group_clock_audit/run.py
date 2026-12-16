import hashlib
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS_PATH = ROOT / 'data/corpus.json'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def periodic_check(windows, d):
    """Exact Union-Find check for c_t = S_{t mod d}(p_t) with injective S_r."""
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    nodes_by_phase = {r: set() for r in range(d)}
    for w in windows:
        sa, sb = w['start_a'], w['start_b']
        for idx, (x, y) in enumerate(zip(w['left'], w['right'], strict=True)):
            ra = (sa + idx) % d
            rb = (sb + idx) % d
            na = (ra, x)
            nb = (rb, y)
            nodes_by_phase[ra].add(x)
            nodes_by_phase[rb].add(y)
            union(na, nb)

    conflicts = []
    for r, syms in nodes_by_phase.items():
        roots = {}
        for s in syms:
            rt = find((r, s))
            if rt in roots:
                conflicts.append({'phase': r, 'sym_a': roots[rt], 'sym_b': s})
                break
            roots[rt] = s
        if conflicts:
            break
    return len(conflicts) == 0, (conflicts[0] if conflicts else None)


def group_clock_closure(base_edges, max_exp=40):
    """Exact partial-bijection composition closure for E[m] = g^m over Z."""
    # E[m]: dict x -> (y, proof)
    E = {}
    for m, pairs in base_edges.items():
        E.setdefault(m, {})
        E.setdefault(-m, {})
        for x, y, meta in pairs:
            if x in E[m] and E[m][x][0] != y:
                return False, {'type': 'direct', 'exp': m, 'x': x, 'y1': E[m][x][0], 'y2': y, 'p1': E[m][x][1], 'p2': meta}
            if y in E[-m] and E[-m][y][0] != x:
                return False, {'type': 'direct_inv', 'exp': -m, 'y': y, 'x1': E[-m][y][0], 'x2': x, 'p1': E[-m][y][1], 'p2': meta}
            E[m][x] = (y, [meta])
            E[-m][y] = (x, [{'inv': True, **meta}])

    changed = True
    while changed:
        changed = False
        exps = sorted(E.keys())
        for a in exps:
            for b in exps:
                c = a + b
                if c == 0 or abs(c) > max_exp:
                    continue
                Ec = E.setdefault(c, {})
                Eneg = E.setdefault(-c, {})
                for x, (y, pa) in list(E[a].items()):
                    if y not in E[b]:
                        continue
                    z, pb = E[b][y]
                    proof = pa + pb
                    if x in Ec:
                        if Ec[x][0] != z:
                            return False, {
                                'type': 'composition_conflict',
                                'exp': c, 'x': x,
                                'z1': Ec[x][0], 'z2': z,
                                'proof1': Ec[x][1], 'proof2': proof,
                            }
                    elif z in Eneg:
                        return False, {
                            'type': 'injectivity_conflict',
                            'exp': c, 'z': z,
                            'x1': Eneg[z][0], 'x2': x,
                            'proof1': Eneg[z][1], 'proof2': proof,
                        }
                    else:
                        Ec[x] = (z, proof)
                        inv_proof = list(reversed([dict(step, inv=not step.get('inv', False)) for step in proof]))
                        Eneg[z] = (x, inv_proof)
                        changed = True
    return True, {'max_edges_table': {str(k): len(v) for k, v in sorted(E.items()) if v}}


def run_calibration():
    rng = random.Random(772000)
    # 1. Periodic calibration on d in (7, 17, 29, 43)
    for d in (7, 17, 29, 43):
        S = []
        for _ in range(d):
            p = list(range(83))
            rng.shuffle(p)
            S.append(p)
        pt_e4 = [rng.randrange(37) for _ in range(120)]
        pt_w4 = [rng.randrange(37) for _ in range(120)]
        pt_w4[71:105] = pt_e4[68:102]
        pt_w1 = [rng.randrange(37) for _ in range(120)]
        pt_e2 = [rng.randrange(37) for _ in range(120)]
        pt_e2[34:62] = pt_w1[29:57]
        e4 = [S[t % d][x] for t, x in enumerate(pt_e4)]
        w4 = [S[t % d][x] for t, x in enumerate(pt_w4)]
        w1 = [S[t % d][x] for t, x in enumerate(pt_w1)]
        e2 = [S[t % d][x] for t, x in enumerate(pt_e2)]
        ws = [
            {'name': 'H3', 'start_a': 68, 'start_b': 71, 'left': e4[68:102], 'right': w4[71:105]},
            {'name': 'H5', 'start_a': 29, 'start_b': 34, 'left': w1[29:57], 'right': e2[34:62]},
        ]
        ok, _ = periodic_check(ws, d)
        assert ok, f'true period {d} rejected'

    # Negative periodic check: force two distinct symbols at same phase to match different partners
    bad_ws = [
        {'name': 'B1', 'start_a': 0, 'start_b': 3, 'left': [1, 2, 3, 4], 'right': [10, 11, 12, 13]},
        {'name': 'B2', 'start_a': 0, 'start_b': 4, 'left': [1], 'right': [11]},  # d=1: (0,1)->(0,10) and (0,1)->(0,11)
    ]
    ok_bad, _ = periodic_check(bad_ws, 1)
    assert not ok_bad

    # 2. Multi-cycle group clock calibration (cycles 8 + 11 + 17 + 47 = 83)
    perm = list(range(83))
    cyc = []
    pos = 0
    for L in (8, 11, 17, 47):
        block = perm[pos:pos + L]
        for i in range(L):
            cyc.append((block[i], block[(i + 1) % L]))
        pos += L
    g = dict(cyc)

    def pow_g(k, x):
        cur = x
        for _ in range(k):
            cur = g[cur]
        return cur

    sample_a = [rng.randrange(83) for _ in range(34)]
    sample_b = [rng.randrange(83) for _ in range(28)]
    base_ok = {
        3: [(x, pow_g(3, x), {'w': 'T3', 'i': i}) for i, x in enumerate(sample_a)],
        5: [(x, pow_g(5, x), {'w': 'T5', 'i': i}) for i, x in enumerate(sample_b)],
    }
    ok_g, _ = group_clock_closure(base_ok, max_exp=16)
    assert ok_g

    base_bad = {
        3: [(33, 77, {'w': 'B', 'i': 0}), (77, 79, {'w': 'B', 'i': 1})],
        5: [(79, 77, {'w': 'B', 'i': 2}), (77, 45, {'w': 'B', 'i': 3})],
    }
    ok_gbad, cert_bad = group_clock_closure(base_bad, max_exp=16)
    assert not ok_gbad and cert_bad is not None
    return {'periodic_oracles_passed': [7, 17, 29, 43], 'periodic_bad_rejected': True, 'group_clock_oracle': True, 'group_clock_bad_rejected': True}


def main():
    t0 = time.monotonic()
    cal = run_calibration()

    raw = CORPUS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']

    win_defs = {
        'H1': {'name': 'H1', 'delta': 35, 'start_a': 39, 'start_b': 74, 'left': c['E2'][39:71], 'right': c['E2'][74:106]},
        'H2': {'name': 'H2', 'delta': 1, 'start_a': 57, 'start_b': 58, 'left': c['E4'][57:90], 'right': c['E5'][58:91]},
        'H3': {'name': 'H3', 'delta': 3, 'start_a': 68, 'start_b': 71, 'left': c['E4'][68:102], 'right': c['W4'][71:105]},
        'H5': {'name': 'H5', 'delta': 5, 'start_a': 29, 'start_b': 34, 'left': c['W1'][29:57], 'right': c['E2'][34:62]},
    }

    subsets = [
        ('H3', ['H3']),
        ('H5', ['H5']),
        ('H1', ['H1']),
        ('H3+H5', ['H3', 'H5']),
        ('H1+H3', ['H1', 'H3']),
        ('H1+H5', ['H1', 'H5']),
        ('H1+H3+H5', ['H1', 'H3', 'H5']),
        ('H1+H2+H3+H5', ['H1', 'H2', 'H3', 'H5']),
    ]

    periodic_results = {}
    for label, names in subsets:
        ws = [win_defs[n] for n in names]
        surviving = []
        excluded = []
        sample_certs = {}
        for d in range(1, 138):
            ok, conf = periodic_check(ws, d)
            if ok:
                surviving.append(d)
            else:
                excluded.append(d)
                if len(sample_certs) < 10:
                    sample_certs[str(d)] = conf
        periodic_results[label] = {
            'surviving_d_1_to_137': surviving,
            'excluded_count': len(excluded),
            'excluded_d_1_to_137': excluded,
            'sample_conflicts': sample_certs,
        }

    # Group clock closure on {H3, H5} and {H1, H3, H5}
    def make_edges(names):
        edges = {}
        for n in names:
            w = win_defs[n]
            m = w['delta']
            edges.setdefault(m, [])
            for idx, (x, y) in enumerate(zip(w['left'], w['right'], strict=True)):
                edges[m].append((x, y, {'window': n, 'rel_pos': idx, 'left': x, 'right': y}))
        return edges

    g_h3_h5_ok, g_h3_h5_info = group_clock_closure(make_edges(['H3', 'H5']), max_exp=16)
    g_h1_h3_h5_ok, g_h1_h3_h5_info = group_clock_closure(make_edges(['H1', 'H3', 'H5']), max_exp=40)

    result = {
        'schema': 'n772-periodic-group-clock-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'calibration': cal,
        'periodic_d_1_to_137': periodic_results,
        'group_clock_arbitrary_set': {
            'H3+H5': {'compatible': g_h3_h5_ok, 'detail': g_h3_h5_info},
            'H1+H3+H5': {'compatible': g_h1_h3_h5_ok, 'detail': g_h1_h3_h5_info},
        },
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(CORPUS_PATH),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    summary = {
        'periodic_surviving_counts': {k: len(v['surviving_d_1_to_137']) for k, v in periodic_results.items()},
        'periodic_surviving_lists': {k: v['surviving_d_1_to_137'] for k, v in periodic_results.items()},
        'group_clock': {
            'H3+H5': g_h3_h5_ok,
            'H1+H3+H5': g_h1_h3_h5_ok,
        },
        'seconds': result['seconds'],
    }
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
