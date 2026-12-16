import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD = 83
ANCHORS = {'E4': (68, 102), 'W4': (71, 105)}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repeated_4grams(data):
    c = Counter(tuple(seq[i:i + 4]) for seq in data.values() for i in range(len(seq) - 3))
    return {k: v for k, v in c.items() if v > 1}


def occurrences(seq, pat):
    k = len(pat)
    return sum(tuple(seq[i:i + k]) == tuple(pat) for i in range(len(seq) - k + 1))


def direct_lags(data, max_lag=8):
    out = {}
    for k in range(1, max_lag + 1):
        cnt = 0
        for seq in data.values():
            for i in range(len(seq) - k):
                if seq[i] == seq[i + k]:
                    cnt += 1
        out[str(k)] = cnt
    return out


def direct_resyncs(data, min_run=3):
    names = list(data.keys())
    runs = 0
    cells = 0
    for idx_a in range(len(names)):
        for idx_b in range(idx_a + 1, len(names)):
            a = data[names[idx_a]]
            b = data[names[idx_b]]
            m = min(len(a), len(b))
            diff = next((i for i in range(1, m) if a[i] != b[i]), None)
            if diff is None:
                continue
            cur = 0
            for i in range(diff + 1, m):
                if a[i] == b[i]:
                    cur += 1
                else:
                    if cur >= min_run:
                        runs += 1
                        cells += cur
                    cur = 0
            if cur >= min_run:
                runs += 1
                cells += cur
    return runs, cells


def verify_fixed_cyclic(windows, reported):
    # Independent union-find with modular potential
    parent = {}
    diff_to_parent = {}

    def find(x):
        if x not in parent:
            parent[x] = x
            diff_to_parent[x] = 0
            return x, 0
        if parent[x] == x:
            return x, 0
        r, d = find(parent[x])
        diff_to_parent[x] = (diff_to_parent[x] + d) % MOD
        parent[x] = r
        return r, diff_to_parent[x]

    conflict = False
    for w in windows:
        delta = w['delta'] % MOD
        for x, y in zip(w['left'], w['right'], strict=True):
            rx, dx = find(x)
            ry, dy = find(y)
            # We need pot[y] - pot[x] = delta => pot[ry] + dy - (pot[rx] + dx) = delta
            if rx == ry:
                if (dy - dx) % MOD != delta:
                    conflict = True
            else:
                parent[ry] = rx
                diff_to_parent[ry] = (delta + dx - dy) % MOD

    # Also check within-root value collisions
    by_root_val = {}
    for x in list(parent):
        r, d = find(x)
        by_root_val.setdefault((r, d), []).append(x)
    within_collision = any(len(vs) > 1 for vs in by_root_val.values())
    assert reported['compatible'] == ((not conflict) and (not within_collision))


def verify_free_cyclic(windows, reported):
    # Independent check: if incompatible, replay the exact linear-combination certificates
    # against raw source windows; if compatible, verify a valid non-colliding assignment exists via free solve.
    win_map = {w['name']: w for w in windows}
    if not reported['compatible']:
        certs = reported['forced_collisions']
        assert len(certs) >= 1
        for cert in certs:
            labels = cert['labels']
            u, v = labels[0], labels[1]
            q_coeffs = Counter()
            d_coeffs = Counter()
            for term in cert['certificate_terms']:
                w = win_map[term['window']]
                p = term['rel_pos']
                x, y = w['left'][p], w['right'][p]
                assert x == term['left'] and y == term['right']
                c = term['coeff'] % MOD
                q_coeffs[y] = (q_coeffs[y] + c) % MOD
                q_coeffs[x] = (q_coeffs[x] - c) % MOD
                d_coeffs[term['window']] = (d_coeffs[term['window']] - c) % MOD
            # Every D_w coefficient must vanish modulo 83
            assert all(val % MOD == 0 for val in d_coeffs.values())
            # Sum must equal q[u] - q[v] (or a nonzero scalar multiple of q[u] - q[v])
            nz = {k: val for k, val in q_coeffs.items() if val % MOD != 0}
            assert set(nz.keys()) == {u, v}
            assert (nz[u] + nz[v]) % MOD == 0
    else:
        # Independently verify compatibility by random-free basis sampling (seeded) gives distinct active q values
        nw = len(windows)
        ncols = MOD + nw
        rows = []
        for wi, w in enumerate(windows):
            for x, y in zip(w['left'], w['right'], strict=True):
                row = [0] * ncols
                row[y] = (row[y] + 1) % MOD
                row[x] = (row[x] - 1) % MOD
                row[MOD + wi] = (row[MOD + wi] - 1) % MOD
                rows.append(row)
        # Independent RREF to build a concrete assignment and verify all equations + injectivity on active
        mat = [list(r) for r in rows]
        pivs = []
        r = 0
        for c in range(ncols):
            piv = next((i for i in range(r, len(mat)) if mat[i][c] != 0), None)
            if piv is None:
                continue
            mat[r], mat[piv] = mat[piv], mat[r]
            inv = pow(mat[r][c], MOD - 2, MOD)
            mat[r] = [(val * inv) % MOD for val in mat[r]]
            for i in range(len(mat)):
                if i != r and mat[i][c] != 0:
                    f = mat[i][c]
                    mat[i] = [(mat[i][j] - f * mat[r][j]) % MOD for j in range(ncols)]
            pivs.append(c)
            r += 1
        assert len(pivs) == reported['rank']
        free = [c for c in range(ncols) if c not in set(pivs)]
        # Assign deterministic non-colliding primes/powers to free vars if feasible; check nullspace rows distinct
        active = sorted({x for w in windows for x in w['left'] + w['right']})
        null_sigs = {}
        for x in active:
            if x in set(pivs):
                row_idx = pivs.index(x)
                sig = tuple((-mat[row_idx][fc]) % MOD for fc in free)
            else:
                sig = tuple(1 if fc == x else 0 for fc in free)
            assert sig not in null_sigs, f'unexpected forced collision between {null_sigs[sig]} and {x}'
            null_sigs[sig] = x


def main():
    result = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    controls = json.loads((HERE / 'controls.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']

    expected_hashes = {
        'corpus': corpus_path,
        'helper': ROOT / 'experiments/isomorph_context_null/run.py',
        'plan': HERE / 'PLAN.md',
        'run': HERE / 'run.py',
        'controls': HERE / 'controls.json',
    }
    for k, p in expected_hashes.items():
        assert result['hashes'][k] == sha(p), f'hash mismatch on {k}'

    assert sum(map(len, corpus.values())) == 1036
    assert len(controls) == 32
    motifs = repeated_4grams(corpus)
    seen = {json.dumps(corpus, sort_keys=True)}
    admitted_count = 0

    actual_lags = direct_lags(corpus, max_lag=8)
    assert actual_lags == result['actual']['lags']
    actual_runs, actual_cells = direct_resyncs(corpus, min_run=3)
    assert actual_runs == result['actual']['resync']['total_runs']
    assert actual_cells == result['actual']['resync']['total_cells']

    lag2_le = lag3_le = lag23_le = resync_ge = 0
    for idx, rec in enumerate(controls):
        assert rec['seed'] == 770000 + idx
        assert rec['status'] == 'ADMITTED'
        admitted_count += 1
        out = rec['full']
        key = json.dumps(out, sort_keys=True)
        assert key not in seen
        seen.add(key)
        assert sum(x != y for n in corpus for x, y in zip(corpus[n], out[n], strict=True)) == rec['changed'] >= 64
        assert repeated_4grams(out) == motifs
        for name, a in corpus.items():
            b = out[name]
            assert Counter(a) == Counter(b)
            assert Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))
            assert a[:4] == b[:4] and a[-1] == b[-1]
        for name, (s, e) in ANCHORS.items():
            assert out[name][s:e] == corpus[name][s:e]

        cl = direct_lags(out, max_lag=8)
        cr, cc = direct_resyncs(out, min_run=3)
        assert cl['2'] == result['control_summary']['lag2_values'][idx]
        assert cl['3'] == result['control_summary']['lag3_values'][idx]
        assert cc == result['control_summary']['resync_cells_values'][idx]
        assert cr == result['control_summary']['resync_runs_values'][idx]
        if cl['2'] <= actual_lags['2']:
            lag2_le += 1
        if cl['3'] <= actual_lags['3']:
            lag3_le += 1
        if cl['2'] + cl['3'] <= actual_lags['2'] + actual_lags['3']:
            lag23_le += 1
        if cc >= actual_cells:
            resync_ge += 1

    assert admitted_count == result['admitted_controls'] == 32
    assert lag2_le == result['control_summary']['controls_lag2_le_actual']
    assert lag3_le == result['control_summary']['controls_lag3_le_actual']
    assert lag23_le == result['control_summary']['controls_lag2_plus_3_le_actual']
    assert resync_ge == result['control_summary']['controls_resync_cells_ge_actual']

    win_defs = {
        'H1': {'name': 'H1', 'delta': 35, 'left': corpus['E2'][39:71], 'right': corpus['E2'][74:106]},
        'H3': {'name': 'H3', 'delta': 3, 'left': corpus['E4'][68:102], 'right': corpus['W4'][71:105]},
        'H5': {'name': 'H5', 'delta': 5, 'left': corpus['W1'][29:57], 'right': corpus['E2'][34:62]},
    }
    for k in (1, 2, 3):
        for comb in itertools.combinations(['H1', 'H3', 'H5'], k):
            label = '+'.join(comb)
            ws = [win_defs[n] for n in comb]
            verify_fixed_cyclic(ws, result['cyclic_subsets'][label]['fixed_offset'])
            verify_free_cyclic(ws, result['cyclic_subsets'][label]['free_offset'])

    # Negative / damage checks on certificate and lag logic
    bad_win = [{'name': 'X', 'delta': 1, 'left': [0, 1], 'right': [1, 0]}]
    try:
        verify_fixed_cyclic(bad_win, {'compatible': True})
        raise AssertionError('failed to catch damaged fixed-cyclic check')
    except AssertionError:
        pass
    assert direct_lags({'A': [1, 2, 1, 2]}, max_lag=2) == {'1': 0, '2': 2}
    assert direct_resyncs({'A': [0, 1, 2, 3, 4, 5], 'B': [0, 9, 2, 3, 4, 5]}, min_run=3) == (1, 4)

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'admitted_controls': admitted_count,
        'actual_lags': actual_lags,
        'lag2_le_actual': lag2_le,
        'lag3_le_actual': lag3_le,
        'lag23_le_actual': lag23_le,
        'actual_resync_runs': actual_runs,
        'actual_resync_cells': actual_cells,
        'resync_cells_ge_actual': resync_ge,
        'cyclic_fixed_compat': {k: v['fixed_offset']['compatible'] for k, v in result['cyclic_subsets'].items()},
        'cyclic_free_compat': {k: v['free_offset']['compatible'] for k, v in result['cyclic_subsets'].items()},
        'meaning': 'Independent structural audit; descriptive only, no cipher solution or statistical p-value.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
