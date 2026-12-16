import hashlib
import importlib.util
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER = ROOT / 'experiments/isomorph_context_null/run.py'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
ANCHORS = {'E4': (68, 102), 'W4': (71, 105)}
MOD = 83

spec = importlib.util.spec_from_file_location('frozen_euler', HELPER)
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def occurrences(seq, pat):
    k = len(pat)
    return sum(seq[i:i + k] == pat for i in range(len(seq) - k + 1))


def lag_counts(data, max_lag=8):
    counts = {k: 0 for k in range(1, max_lag + 1)}
    for seq in data.values():
        n = len(seq)
        for k in range(1, max_lag + 1):
            counts[k] += sum(seq[i] == seq[i + k] for i in range(n - k))
    return counts


def resync_runs(data, min_run=3):
    names = list(data.keys())
    total_cells = 0
    total_runs = 0
    witnesses = []
    for i, na in enumerate(names):
        a = data[na]
        for nb in names[i + 1:]:
            b = data[nb]
            m = min(len(a), len(b))
            first_diff = None
            for idx in range(1, m):
                if a[idx] != b[idx]:
                    first_diff = idx
                    break
            if first_diff is None:
                continue
            pos = first_diff + 1
            while pos < m:
                if a[pos] == b[pos]:
                    start = pos
                    while pos < m and a[pos] == b[pos]:
                        pos += 1
                    length = pos - start
                    if length >= min_run:
                        total_runs += 1
                        total_cells += length
                        witnesses.append({
                            'panels': [na, nb],
                            'first_diff': first_diff,
                            'start': start,
                            'end': pos,
                            'length': length,
                            'values': a[start:pos],
                        })
                else:
                    pos += 1
    return {
        'total_runs': total_runs,
        'total_cells': total_cells,
        'witnesses': witnesses,
    }


def check_fixed_offset_cyclic(windows):
    """Test q(y) - q(x) = delta (mod 83) via component BFS."""
    adj = {}
    for w in windows:
        delta = w['delta'] % MOD
        for x, y in zip(w['left'], w['right'], strict=True):
            adj.setdefault(x, []).append((y, delta, w['name']))
            adj.setdefault(y, []).append((x, (-delta) % MOD, w['name']))
    seen = {}
    cycle_conflicts = []
    within_comp_collisions = []
    comps = []
    for root in sorted(adj):
        if root in seen:
            continue
        seen[root] = 0
        stack = [root]
        comp = []
        while stack:
            u = stack.pop()
            comp.append(u)
            for nx, dv, wname in adj[u]:
                nv = (seen[u] + dv) % MOD
                if nx in seen:
                    if seen[nx] != nv:
                        cycle_conflicts.append({
                            'u': u, 'v': nx,
                            'expected': seen[nx], 'got': nv,
                            'window': wname,
                        })
                else:
                    seen[nx] = nv
                    stack.append(nx)
        comps.append(comp)
        by_val = {}
        for x in comp:
            by_val.setdefault(seen[x], []).append(x)
        for val, xs in by_val.items():
            if len(xs) > 1:
                within_comp_collisions.append({'value_offset': val, 'labels': sorted(xs)})
    compatible = (not cycle_conflicts) and (not within_comp_collisions)
    return {
        'compatible': compatible,
        'nodes': len(seen),
        'components': len(comps),
        'component_sizes': sorted([len(c) for c in comps], reverse=True),
        'cycle_conflicts': cycle_conflicts[:10],
        'within_comp_collisions': within_comp_collisions[:10],
    }


def rref_mod_83(rows, ncols):
    """Exact RREF over GF(83) tracking row-combination coefficients."""
    mat = [[v % MOD for v in r] for r in rows]
    m = len(mat)
    combos = [[1 if i == j else 0 for j in range(m)] for i in range(m)]
    pivots = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, m):
            if mat[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        combos[r], combos[piv] = combos[piv], combos[r]
        inv = pow(mat[r][c], MOD - 2, MOD)
        mat[r] = [(v * inv) % MOD for v in mat[r]]
        combos[r] = [(v * inv) % MOD for v in combos[r]]
        for i in range(m):
            if i != r and mat[i][c] != 0:
                factor = mat[i][c]
                mat[i] = [(mat[i][j] - factor * mat[r][j]) % MOD for j in range(ncols)]
                combos[i] = [(combos[i][j] - factor * combos[r][j]) % MOD for j in range(m)]
        pivots.append(c)
        r += 1
    return mat, combos, pivots


def check_free_offset_cyclic(windows):
    """Test q(y) - q(x) - D_w = 0 (mod 83) with free D_w per window."""
    nw = len(windows)
    ncols = MOD + nw
    active = sorted({x for w in windows for x in w['left'] + w['right']})
    rows = []
    eq_meta = []
    for wi, w in enumerate(windows):
        seen_pairs = set()
        for pos, (x, y) in enumerate(zip(w['left'], w['right'], strict=True)):
            if (x, y) in seen_pairs:
                continue
            seen_pairs.add((x, y))
            row = [0] * ncols
            row[y] = (row[y] + 1) % MOD
            row[x] = (row[x] - 1) % MOD
            row[MOD + wi] = (row[MOD + wi] - 1) % MOD
            rows.append(row)
            eq_meta.append({'window': w['name'], 'rel_pos': pos, 'left': x, 'right': y})

    mat, combos, pivots = rref_mod_83(rows, ncols)
    rank = len(pivots)
    pivot_set = set(pivots)
    free_cols = [c for c in range(ncols) if c not in pivot_set]
    null_dim = len(free_cols)

    # Nullspace basis: rows are variables 0..ncols-1, cols are free_cols
    null_rows = {c: [0] * null_dim for c in range(ncols)}
    for idx, fc in enumerate(free_cols):
        null_rows[fc][idx] = 1
    for prow_idx, pc in enumerate(pivots):
        for idx, fc in enumerate(free_cols):
            null_rows[pc][idx] = (-mat[prow_idx][fc]) % MOD

    sig_to_labels = {}
    for x in active:
        sig = tuple(null_rows[x])
        sig_to_labels.setdefault(sig, []).append(x)

    forced_collisions = []
    for sig, labels in sig_to_labels.items():
        if len(labels) > 1:
            u, v = labels[0], labels[1]
            # Extract exact certificate for q[u] - q[v] = 0
            target = [0] * ncols
            target[u] = 1
            target[v] = MOD - 1
            cert_coeffs = [0] * len(rows)
            for prow_idx, pc in enumerate(pivots):
                if target[pc] != 0:
                    factor = target[pc]
                    for j in range(ncols):
                        target[j] = (target[j] - factor * mat[prow_idx][j]) % MOD
                    for j in range(len(rows)):
                        cert_coeffs[j] = (cert_coeffs[j] + factor * combos[prow_idx][j]) % MOD
            assert all(val == 0 for val in target)
            terms = [
                {'coeff': c, **eq_meta[j]}
                for j, c in enumerate(cert_coeffs) if c != 0
            ]
            forced_collisions.append({'labels': sorted(labels), 'certificate_terms': terms})

    return {
        'compatible': len(forced_collisions) == 0,
        'active_labels': len(active),
        'unique_equations': len(rows),
        'rank': rank,
        'null_dim': null_dim,
        'forced_collisions': forced_collisions[:10],
    }


def run_calibration():
    # 1. Cooldown sequence vs Euler shuffle
    seq_a = [i % 10 for i in range(60)]
    lags_a = lag_counts({'P0': seq_a}, max_lag=4)
    assert lags_a[1] == 0 and lags_a[2] == 0 and lags_a[3] == 0

    # 2. Re-sync calibration: 1-cell diff at 28 followed by 5-cell match
    base = list(range(40))
    alt = list(base)
    alt[28] = 80
    rs = resync_runs({'A': base, 'B': alt}, min_run=3)
    assert rs['total_runs'] == 1 and rs['total_cells'] == 11  # [29:40)

    # 3. Cyclic calibration: valid vs conflicting
    q = [(17 * i + 5) % MOD for i in range(MOD)]
    inv_q = [0] * MOD
    for idx, val in enumerate(q):
        inv_q[val] = idx
    s_word = [10, 22, 31, 10, 45, 22, 10, 5, 19, 31]
    w_valid = [
        {
            'name': 'W_a',
            'delta': 3,
            'left': [inv_q[(s + i) % MOD] for i, s in enumerate(s_word)],
            'right': [inv_q[(s + i + 3) % MOD] for i, s in enumerate(s_word)],
        },
        {
            'name': 'W_b',
            'delta': 5,
            'left': [inv_q[(s + i + 10) % MOD] for i, s in enumerate(s_word)],
            'right': [inv_q[(s + i + 15) % MOD] for i, s in enumerate(s_word)],
        },
    ]
    assert check_fixed_offset_cyclic(w_valid)['compatible']
    assert check_free_offset_cyclic(w_valid)['compatible']

    w_bad_fixed = [
        {'name': 'B1', 'delta': 3, 'left': [0, 1], 'right': [1, 2]},
        {'name': 'B2', 'delta': 5, 'left': [0], 'right': [2]},
    ]
    assert not check_fixed_offset_cyclic(w_bad_fixed)['compatible']
    w_bad_free = [
        {'name': 'F1', 'delta': 1, 'left': [0, 2], 'right': [1, 3]},
        {'name': 'F2', 'delta': 2, 'left': [0, 2], 'right': [3, 1]},
    ]
    assert not check_free_offset_cyclic(w_bad_free)['compatible']
    return {'lag_cal': lags_a, 'resync_cal': rs, 'cyclic_valid': True, 'cyclic_bad_rejected': True}


def main():
    t0 = time.monotonic()
    cal = run_calibration()

    corpus_path = ROOT / 'data/corpus.json'
    raw = corpus_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']
    assert sum(map(len, c.values())) == 1036

    protected = H.repeated(c)
    paths = {name: [p for p in H.atoms(a, protected) if len(p) >= 4] for name, a in c.items()}
    controls = []
    seen = {json.dumps(c, sort_keys=True)}

    for seed in range(770000, 770032):
        rng = random.Random(seed)
        record = {'seed': seed, 'status': 'UNKNOWN_ADMISSION', 'attempts': 0}
        for attempt in range(32):
            out = {}
            for name, a in c.items():
                if name in ANCHORS:
                    s, e = ANCHORS[name]
                    left = H.trail(a[:s + 1], rng, protected)
                    right = H.trail(a[e - 1:], rng, protected)
                    out[name] = left[:-1] + a[s:e] + right[1:]
                else:
                    out[name] = H.trail(a, rng, protected)
            record['attempts'] = attempt + 1
            changed = sum(x != y for name in c for x, y in zip(c[name], out[name], strict=True))
            key = json.dumps(out, sort_keys=True)
            if changed < 64 or key in seen or H.repeated(out) != protected:
                continue
            if any(occurrences(out[name], p) != occurrences(c[name], p) for name in c for p in paths[name]):
                continue
            for name, a in c.items():
                b = out[name]
                assert Counter(a) == Counter(b) and Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))
                assert a[:4] == b[:4] and a[-1] == b[-1]
            for name, (s, e) in ANCHORS.items():
                assert out[name][s:e] == c[name][s:e]
            seen.add(key)
            record.update(status='ADMITTED', changed=changed, full=out)
            break
        controls.append(record)

    (HERE / 'controls.json').write_text(json.dumps(controls, indent=2) + '\n', encoding='utf-8')

    actual_lags = lag_counts(c, max_lag=8)
    actual_resync = resync_runs(c, min_run=3)

    ctrl_eval = []
    for rec in controls:
        assert time.monotonic() - t0 < 60, 'Budget exceeded'
        if rec['status'] != 'ADMITTED':
            continue
        lc = lag_counts(rec['full'], max_lag=8)
        rs = resync_runs(rec['full'], min_run=3)
        ctrl_eval.append({
            'seed': rec['seed'],
            'lags': lc,
            'lag2_plus_lag3': lc[2] + lc[3],
            'resync_runs': rs['total_runs'],
            'resync_cells': rs['total_cells'],
        })

    # Pairwise cyclic compatibility on H1, H3, H5
    win_defs = {
        'H1': {'name': 'H1', 'delta': 35, 'left': c['E2'][39:71], 'right': c['E2'][74:106]},
        'H3': {'name': 'H3', 'delta': 3, 'left': c['E4'][68:102], 'right': c['W4'][71:105]},
        'H5': {'name': 'H5', 'delta': 5, 'left': c['W1'][29:57], 'right': c['E2'][34:62]},
    }
    cyclic_subsets = {}
    for k in (1, 2, 3):
        for comb in itertools.combinations(['H1', 'H3', 'H5'], k):
            label = '+'.join(comb)
            ws = [win_defs[name] for name in comb]
            cyclic_subsets[label] = {
                'fixed_offset': check_fixed_offset_cyclic(ws),
                'free_offset': check_free_offset_cyclic(ws),
            }

    lag2_le = sum(x['lags'][2] <= actual_lags[2] for x in ctrl_eval)
    lag3_le = sum(x['lags'][3] <= actual_lags[3] for x in ctrl_eval)
    lag23_le = sum(x['lag2_plus_lag3'] <= (actual_lags[2] + actual_lags[3]) for x in ctrl_eval)
    resync_ge = sum(x['resync_cells'] >= actual_resync['total_cells'] for x in ctrl_eval)

    result = {
        'schema': 'n770-short-lag-resync-cyclic-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'calibration': cal,
        'admitted_controls': len(ctrl_eval),
        'actual': {
            'lags': actual_lags,
            'lag2_plus_lag3': actual_lags[2] + actual_lags[3],
            'resync': actual_resync,
        },
        'control_summary': {
            'lag2_values': [x['lags'][2] for x in ctrl_eval],
            'lag3_values': [x['lags'][3] for x in ctrl_eval],
            'lag2_plus_lag3_values': [x['lag2_plus_lag3'] for x in ctrl_eval],
            'resync_cells_values': [x['resync_cells'] for x in ctrl_eval],
            'resync_runs_values': [x['resync_runs'] for x in ctrl_eval],
            'controls_lag2_le_actual': lag2_le,
            'controls_lag3_le_actual': lag3_le,
            'controls_lag2_plus_3_le_actual': lag23_le,
            'controls_resync_cells_ge_actual': resync_ge,
        },
        'cyclic_subsets': cyclic_subsets,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(corpus_path),
            'helper': sha(HELPER),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
            'controls': sha(HERE / 'controls.json'),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'admitted': len(ctrl_eval),
        'actual_lags': actual_lags,
        'lag2_le': lag2_le,
        'lag3_le': lag3_le,
        'lag23_le': lag23_le,
        'actual_resync_cells': actual_resync['total_cells'],
        'actual_resync_runs': actual_resync['total_runs'],
        'resync_ge': resync_ge,
        'cyclic_fixed': {k: v['fixed_offset']['compatible'] for k, v in cyclic_subsets.items()},
        'cyclic_free': {k: v['free_offset']['compatible'] for k, v in cyclic_subsets.items()},
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
