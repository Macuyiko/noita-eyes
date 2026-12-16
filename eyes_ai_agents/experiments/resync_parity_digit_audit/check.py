"""Independent auditor for N1045 (does NOT import run.py)."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'
RUN_PATH = EXP_DIR / 'run.py'
RESULT_PATH = EXP_DIR / 'result.json'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_window_bijection(a: list[int], b: list[int]) -> tuple[bool, int, int, int]:
    """Return (valid, D, R, fixed_count)."""
    if len(a) != len(b):
        return False, 0, 0, 0
    m1: dict[int, int] = {}
    m2: dict[int, int] = {}
    for x, y in zip(a, b):
        if x in m1 and m1[x] != y:
            return False, 0, 0, 0
        if y in m2 and m2[y] != x:
            return False, 0, 0, 0
        m1[x] = y
        m2[y] = x
    d = len(m1)
    r = len(a) - d
    fx = sum(1 for k, v in m1.items() if k == v)
    return True, d, r, fx


def independent_flank_skip(seq_a: list[int], sa: int, seq_b: list[int], sb: int, ln: int, side: str, max_look: int = 8) -> tuple[int, int]:
    """Independently compute (continuation_len, delta_R) after skipping 1 flank cell."""
    m1: dict[int, int] = {}
    m2: dict[int, int] = {}
    for i in range(ln):
        x, y = seq_a[sa + i], seq_b[sb + i]
        assert m1.get(x, y) == y and m2.get(y, x) == x
        m1[x] = y
        m2[y] = x

    if side == 'left':
        bp_a, bp_b, step = sa - 1, sb - 1, -1
    else:
        bp_a, bp_b, step = sa + ln, sb + ln, 1

    cont = 0
    dr = 0
    for k in range(1, max_look + 1):
        pa = bp_a + step * k
        pb = bp_b + step * k
        if pa < 0 or pb < 0 or pa >= len(seq_a) or pb >= len(seq_b):
            break
        x, y = seq_a[pa], seq_b[pb]
        if (x in m1 and m1[x] != y) or (y in m2 and m2[y] != x):
            break
        if x in m1:
            dr += 1
        m1[x] = y
        m2[y] = x
        cont += 1
    return cont, dr


def independent_max_R_by_parity(corpus: dict[str, list[int]], min_start: int, exclude_e4w4: bool, deranged_only: bool) -> dict[str, int]:
    """Independent brute-left-pointer-reset verification of max R by shift parity."""
    ans = {'even': -1, 'odd': -1}
    for i in range(len(NAMES)):
        pa = NAMES[i]
        A = corpus[pa]
        la = len(A)
        for j in range(i, len(NAMES)):
            pb = NAMES[j]
            B = corpus[pb]
            lb = len(B)
            same = (i == j)
            d_lo = 1 if same else -(la - 1 - min_start)
            d_hi = lb - 1 - min_start
            for d in range(d_lo, d_hi + 1):
                if exclude_e4w4 and pa == 'E4' and pb == 'W4' and d == 3:
                    continue
                parity = 'odd' if (d & 1) else 'even'
                start = max(min_start, min_start - d)
                end = min(la, lb - d)
                if end - start < 2:
                    continue
                # Track active map directly via forward/backward position tables
                pos_a: dict[int, int] = {}
                pos_b: dict[int, int] = {}
                left = start
                for right in range(start, end):
                    va = A[right]
                    vb = B[right + d]
                    if deranged_only and va == vb:
                        left = right + 1
                        pos_a[va] = right
                        pos_b[vb] = right
                        continue
                    p1 = pos_a.get(va, -1)
                    if p1 >= left and B[p1 + d] != vb:
                        left = p1 + 1
                    p2 = pos_b.get(vb, -1)
                    if p2 >= left and A[p2] != va:
                        left = p2 + 1
                    if same and right - left + 1 > d:
                        left = right - d + 1
                    pos_a[va] = right
                    pos_b[vb] = right
                    # Evaluate current maximal suffix [left..right] if it can beat ans[parity]
                    wlen = right - left + 1
                    if wlen >= ans[parity] + 2:
                        # Compute distinct count directly on slice only when potentially competitive
                        # (actually only check when wlen > 3 to stay fast, exact because R >= 1 needs wlen >= 2)
                        seen = set()
                        non_eq = False
                        for t in range(left, right + 1):
                            seen.add(A[t])
                            if A[t] != B[t + d]:
                                non_eq = True
                        r_val = wlen - len(seen)
                        if (deranged_only or non_eq) and r_val > ans[parity]:
                            ans[parity] = r_val
    return ans


def digits_base5_str(v: int) -> tuple[int, int, int]:
    """Independent base-5 conversion via repeated divmod."""
    d2 = v % 5
    q = v // 5
    d1 = q % 5
    d0 = q // 5
    assert 0 <= d0 <= 3 and 0 <= d1 <= 4 and 0 <= d2 <= 4 and 25 * d0 + 5 * d1 + d2 == v
    return d0, d1, d2


def independent_base5_hamming(pairs: list[tuple[int, int]]) -> tuple[float, list[int]]:
    h = 0
    eq = [0, 0, 0]
    for a, b in pairs:
        da = digits_base5_str(a)
        db = digits_base5_str(b)
        for k in range(3):
            if da[k] == db[k]:
                eq[k] += 1
            else:
                h += 1
    return h / len(pairs), eq


def main() -> None:
    res = json.loads(RESULT_PATH.read_text(encoding='utf-8'))
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    controls = json.loads(CONTROLS_PATH.read_text(encoding='utf-8'))

    # 1. Hashes
    assert res['hashes']['corpus_json'] == file_sha(CORPUS_PATH)
    assert res['hashes']['n770_controls_json'] == file_sha(CONTROLS_PATH)
    assert res['hashes']['plan_md'] == file_sha(PLAN_PATH)
    assert res['hashes']['run_py'] == file_sha(RUN_PATH)

    # 2. Verify Part A flanks & 1-cell skips independently
    win_defs = {
        'H3': ('E4', 68, 'W4', 71, 34),
        'H5': ('W1', 29, 'E2', 34, 28),
        'H1': ('E2', 39, 'E2', 74, 32),
        'H2': ('E4', 57, 'E5', 58, 33),
        'S':  ('E1', 33, 'W1', 33, 17),
    }
    for wn, (pa, sa, pb, sb, ln) in win_defs.items():
        valid, d, r, fx = check_window_bijection(corpus[pa][sa:sa + ln], corpus[pb][sb:sb + ln])
        assert valid
        rec = res['part_a_breakage']['isomorph_flanks'][wn]
        assert rec['distinct'] == d and rec['R'] == r and rec['fixed_points'] == fx
        for side in ('left', 'right'):
            c_len, c_dr = independent_flank_skip(corpus[pa], sa, corpus[pb], sb, ln, side)
            assert rec[side]['skip1_continuation_len'] == c_len, f'{wn} {side} len mismatch'
            assert rec[side]['skip1_delta_R'] == c_dr, f'{wn} {side} delta_R mismatch'

    # Verify H2 left-skip 40-of-41 span explicitly
    e4_49_90 = corpus['E4'][49:56] + corpus['E4'][57:90]
    e5_50_91 = corpus['E5'][50:57] + corpus['E5'][58:91]
    ok_h2g, d_h2g, r_h2g, fx_h2g = check_window_bijection(e4_49_90, e5_50_91)
    assert ok_h2g and len(e4_49_90) == 40 and r_h2g == 6 and fx_h2g == 0

    # 3. Verify Part B four-way overlap
    ok_b, d_b, r_b, fx_b = check_window_bijection(corpus['W1'][34:57], corpus['E2'][74:97])
    assert ok_b and d_b == 18 and r_b == 5 and fx_b == 0
    assert res['part_b_four_way_overlap']['distinct'] == d_b and res['part_b_four_way_overlap']['R'] == r_b
    ok_b_ext, d_b_ext, r_b_ext, _ = check_window_bijection(corpus['W1'][32:57], corpus['E2'][72:97])
    assert ok_b_ext and r_b_ext == 5
    ok_b_fail, _, _, _ = check_window_bijection(corpus['W1'][31:57], corpus['E2'][71:97])
    assert not ok_b_fail

    # 4. Verify Part C independently on actual corpus AND all 32 N770 controls
    for mode_key, min_start, excl, der in [
        ('body_deranged_all', 1, False, True),
        ('body_deranged_excl_e4w4', 1, True, True),
        ('body_nonliteral_excl_e4w4', 1, True, False),
        ('full_deranged_excl_e4w4', 0, True, True),
    ]:
        ind = independent_max_R_by_parity(corpus, min_start, excl, der)
        rep = res['part_c_shift_parity']['actual_scans'][mode_key]
        assert ind['even'] == rep['even']['max_R'], f'{mode_key} even mismatch: {ind} vs {rep}'
        assert ind['odd'] == rep['odd']['max_R'], f'{mode_key} odd mismatch: {ind} vs {rep}'
        # Also verify every reported top window is a genuine valid bijection with exact R
        for parity in ('even', 'odd'):
            for tw in rep[parity]['top']:
                pa, sa, pb, sb, ln = tw['panel_a'], tw['start_a'], tw['panel_b'], tw['start_b'], tw['L']
                ok_tw, d_tw, r_tw, fx_tw = check_window_bijection(corpus[pa][sa:sa + ln], corpus[pb][sb:sb + ln])
                assert ok_tw and d_tw == tw['D'] and r_tw == tw['R']
                assert (sb - sa) == tw['shift']
                assert ((sb - sa) % 2 == 1) == (parity == 'odd')
                if der:
                    assert fx_tw == 0

    # Independently check ALL 32 N770 controls (deranged excl E4/W4 + orientation TVD)
    ctrl_tvds = []
    for idx, c in enumerate(controls):
        ind_c = independent_max_R_by_parity(c['full'], 1, True, True)
        rep_c = res['part_c_shift_parity']['controls_deranged_excl_e4w4']['per_control'][idx]
        assert ind_c['even'] == rep_c['even_max_R'] and ind_c['odd'] == rep_c['odd_max_R']
        # Orientation TVD
        ev = [0] * 83
        od = [0] * 83
        for name in NAMES:
            seq = c['full'][name]
            for pos in range(1, len(seq)):
                if pos % 2 == 0:
                    ev[seq[pos]] += 1
                else:
                    od[seq[pos]] += 1
        ne, no = sum(ev), sum(od)
        tvd = 0.5 * sum(abs(ev[v] / ne - od[v] / no) for v in range(83))
        ctrl_tvds.append(tvd)

    # Actual TVD
    ev = [0] * 83
    od = [0] * 83
    for name in NAMES:
        seq = corpus[name]
        for pos in range(1, len(seq)):
            if pos % 2 == 0:
                ev[seq[pos]] += 1
            else:
                od[seq[pos]] += 1
    ne, no = sum(ev), sum(od)
    act_tvd = 0.5 * sum(abs(ev[v] / ne - od[v] / no) for v in range(83))
    assert abs(act_tvd - res['part_c_shift_parity']['actual_orientation_tvd_body']['tvd']) < 1e-12
    assert sum(1 for x in ctrl_tvds if x >= act_tvd) == res['part_c_shift_parity']['controls_orientation_tvd_body']['ge_actual']

    # 5. Verify Part D burst pairs, H3/H5/H1 edges, and 1,000 relabelings independently
    burst_pairs = [(a, b) for a, b in res['part_d_base5_digits']['burst_18_pairs']]
    assert len(burst_pairs) == 18
    hm, eqc = independent_base5_hamming(burst_pairs)
    assert abs(hm - res['part_d_base5_digits']['burst_18_audit']['actual']['mean_hamming']) < 1e-12
    assert eqc == res['part_d_base5_digits']['burst_18_audit']['actual']['eq_counts']

    # Re-run exact seed=104500 global relabeling check independently
    rng = random.Random(104500)
    labels = list(range(83))
    le_cnt = 0
    for _ in range(1000):
        perm = labels[:]
        rng.shuffle(perm)
        m_hm, _ = independent_base5_hamming([(perm[a], perm[b]) for a, b in burst_pairs])
        if m_hm <= hm:
            le_cnt += 1
    assert le_cnt == res['part_d_base5_digits']['burst_18_audit']['mean_hamming']['ctrl_le_actual']

    # Verify pooled H3/H5/H1 edges independently
    pooled = set()
    for wn in ('H3', 'H5', 'H1'):
        pa, sa, pb, sb, ln = win_defs[wn]
        pairs = sorted(set(zip(corpus[pa][sa:sa + ln], corpus[pb][sb:sb + ln])))
        p_hm, p_eq = independent_base5_hamming(pairs)
        rec = res['part_d_base5_digits'][f'{wn}_edges_audit']['actual']
        assert abs(p_hm - rec['mean_hamming']) < 1e-12 and p_eq == rec['eq_counts']
        pooled.update(pairs)
    pl_hm, pl_eq = independent_base5_hamming(sorted(pooled))
    rec_pl = res['part_d_base5_digits']['pooled_H3_H5_H1_audit']['actual']
    assert len(pooled) == rec_pl['n_pairs'] == 74
    assert abs(pl_hm - rec_pl['mean_hamming']) < 1e-12 and pl_eq == rec_pl['eq_counts']

    # 6. Negative mutation checks (ensure bad inputs would be caught)
    bad_ok, _, _, _ = check_window_bijection(corpus['E4'][67:102], corpus['W4'][70:105])
    assert not bad_ok
    bad_ok2, _, _, _ = check_window_bijection(corpus['E4'][56:90], corpus['E5'][57:91])
    assert not bad_ok2

    audit = {
        'experiment_id': 'N1045',
        'status': 'PASS',
        'result_sha256': file_sha(RESULT_PATH),
        'checker_sha256': file_sha(Path(__file__)),
        'checks': {
            'hashes_verified': True,
            'part_a_flanks_and_skips_verified': True,
            'h2_40of41_gapped_R6_verified': True,
            'part_b_four_way_overlap_verified': True,
            'part_c_actual_4modes_and_32_controls_verified': True,
            'part_c_orientation_tvd_verified': True,
            'part_d_base5_burst_and_isomorph_edges_verified': True,
            'negative_mutations_rejected': True,
        },
    }
    audit_path = EXP_DIR / 'audit.json'
    audit_path.write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print('N1045 INDEPENDENT AUDIT PASS ->', audit_path)
    print('AuditSHA256=', file_sha(audit_path))
    print('ResultSHA256=', file_sha(RESULT_PATH))


if __name__ == '__main__':
    main()
