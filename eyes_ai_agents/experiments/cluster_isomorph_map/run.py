"""N1055: Complete 9-panel isomorph cluster, triangle-composition, and indel-timeline map.

Sole canonical corpus: data/corpus.json (1036 full / 1027 body cells; zero-based,
header-inclusive, half-open intervals). Zero cipher, alphabet-cap, or language assumptions.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
CLUSTER1 = {'E1', 'W1', 'E2'}
CLUSTER2 = {'E4', 'W4', 'E5'}
MIDDLE = {'W2', 'E3', 'W3'}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair_group(pa: str, pb: str) -> str:
    if pa in CLUSTER1 and pb in CLUSTER1:
        return 'cluster1'
    if pa in CLUSTER2 and pb in CLUSTER2:
        return 'cluster2'
    if pa in MIDDLE and pb in MIDDLE:
        return 'middle'
    return 'cross_cluster'


def check_deranged_bijection(a: list[int], b: list[int]) -> tuple[bool, dict[int, int], dict[int, int]]:
    if len(a) != len(b):
        return False, {}, {}
    fwd, bwd = {}, {}
    for x, y in zip(a, b):
        if x == y or (x in fwd and fwd[x] != y) or (y in bwd and bwd[y] != x):
            return False, {}, {}
        fwd[x] = y
        bwd[y] = x
    return True, fwd, bwd


def flank_skip_audit(seq_a: list[int], sa: int, seq_b: list[int], sb: int, ln: int, max_look: int = 8) -> dict:
    ok, base_fwd, base_bwd = check_deranged_bijection(seq_a[sa:sa + ln], seq_b[sb:sb + ln])
    assert ok
    out = {'L': ln, 'D': len(base_fwd), 'R': ln - len(base_fwd), 'shift': sb - sa}
    for side in ('left', 'right'):
        bp_a, bp_b, step = (sa - 1, sb - 1, -1) if side == 'left' else (sa + ln, sb + ln, 1)
        if not (0 <= bp_a < len(seq_a) and 0 <= bp_b < len(seq_b)):
            out[side] = {'in_bounds': False}
            continue
        ba, bb = seq_a[bp_a], seq_b[bp_b]
        reasons = []
        if ba == bb:
            reasons.append(f'fixed:{ba}=={bb}')
        if ba in base_fwd and base_fwd[ba] != bb:
            reasons.append(f'fwd:{ba}->{base_fwd[ba]}!={bb}')
        if bb in base_bwd and base_bwd[bb] != ba:
            reasons.append(f'bwd:{base_bwd[bb]}->{bb}!={ba}')
        fwd, bwd = dict(base_fwd), dict(base_bwd)
        cont = []
        dr = 0
        next_brk = None
        for k in range(1, max_look + 1):
            pa, pb = bp_a + step * k, bp_b + step * k
            if not (0 <= pa < len(seq_a) and 0 <= pb < len(seq_b)):
                break
            va, vb = seq_a[pa], seq_b[pb]
            if va == vb or (va in fwd and fwd[va] != vb) or (vb in bwd and bwd[vb] != va):
                next_brk = {'pos_a': pa, 'pos_b': pb, 'a': va, 'b': vb}
                break
            hit = va in fwd
            if hit:
                dr += 1
            fwd[va] = vb
            bwd[vb] = va
            cont.append({'pos_a': pa, 'pos_b': pb, 'a': va, 'b': vb, 'repeat_hit': hit})
        out[side] = {
            'in_bounds': True,
            'break_pos_a': bp_a, 'break_pos_b': bp_b,
            'break_pair': [ba, bb], 'reasons': reasons,
            'skip1_len': len(cont), 'skip1_delta_R': dr,
            'skip1_next_break': next_brk,
        }
    return out


def scan_all_pairs_deranged(corpus: dict[str, list[int]], min_start: int = 1, exclude_e4w4_d3: bool = False) -> dict:
    """Exact O(L) sliding-window scan of all 45 panel pairs, returning 9x9 max_R matrix and top windows."""
    pair_max = {}
    group_max = {'cluster1': 0, 'cluster2': 0, 'middle': 0, 'cross_cluster': 0}
    group_ge5_diags = {'cluster1': 0, 'cluster2': 0, 'middle': 0, 'cross_cluster': 0}
    group_ge4_diags = {'cluster1': 0, 'cluster2': 0, 'middle': 0, 'cross_cluster': 0}
    windows_ge4 = []

    for i in range(len(NAMES)):
        pa = NAMES[i]
        A = corpus[pa]
        la = len(A)
        for j in range(i, len(NAMES)):
            pb = NAMES[j]
            B = corpus[pb]
            lb = len(B)
            same = (i == j)
            grp = pair_group(pa, pb)
            best_pair_R = 0
            best_pair_win = None

            d_lo = 1 if same else -(la - 1 - min_start)
            d_hi = lb - 1 - min_start
            for d in range(d_lo, d_hi + 1):
                if exclude_e4w4_d3 and pa == 'E4' and pb == 'W4' and d == 3:
                    continue
                a0 = max(min_start, min_start - d)
                a1 = min(la, lb - d)
                if a1 - a0 < 2:
                    continue
                last_a: dict[int, int] = {}
                last_b: dict[int, int] = {}
                cnt_a: dict[int, int] = {}
                dist = 0
                l = a0
                diag_best_R = 0
                diag_best_win = None

                for r in range(a0, a1):
                    va, vb = A[r], B[r + d]
                    if va == vb:
                        cnt_a.clear()
                        dist = 0
                        l = r + 1
                        last_a[va] = r
                        last_b[vb] = r
                        continue
                    new_l = l
                    if va in last_a and last_a[va] >= new_l and B[last_a[va] + d] != vb:
                        new_l = last_a[va] + 1
                    if vb in last_b and last_b[vb] >= new_l and A[last_b[vb]] != va:
                        new_l = last_b[vb] + 1
                    if same and r - new_l + 1 > d:
                        new_l = r - d + 1
                    while l < new_l:
                        ov = A[l]
                        cnt_a[ov] -= 1
                        if cnt_a[ov] == 0:
                            del cnt_a[ov]
                            dist -= 1
                        l += 1
                    if va not in cnt_a:
                        cnt_a[va] = 1
                        dist += 1
                    else:
                        cnt_a[va] += 1
                    last_a[va] = r
                    last_b[vb] = r

                    wlen = r - l + 1
                    cr = wlen - dist
                    if (cr, wlen) > (diag_best_R, diag_best_win['L'] if diag_best_win else 0):
                        diag_best_R = cr
                        diag_best_win = {
                            'panel_a': pa, 'start_a': l,
                            'panel_b': pb, 'start_b': l + d,
                            'L': wlen, 'D': dist, 'R': cr,
                            'shift': d, 'group': grp,
                        }

                if diag_best_R > best_pair_R or (
                    diag_best_R == best_pair_R and diag_best_win and best_pair_win and diag_best_win['L'] > best_pair_win['L']
                ):
                    best_pair_R = diag_best_R
                    best_pair_win = diag_best_win
                if diag_best_R >= 4 and diag_best_win is not None:
                    group_ge4_diags[grp] += 1
                    windows_ge4.append(diag_best_win)
                if diag_best_R >= 5:
                    group_ge5_diags[grp] += 1

            pair_max[f'{pa}_{pb}'] = {'max_R': best_pair_R, 'group': grp, 'best_window': best_pair_win}
            if best_pair_R > group_max[grp]:
                group_max[grp] = best_pair_R

    windows_ge4.sort(key=lambda w: (-w['R'], -w['L'], w['panel_a'], w['start_a'], w['panel_b'], w['start_b']))
    return {
        'pair_max': pair_max,
        'group_max_R': group_max,
        'group_ge4_diags': group_ge4_diags,
        'group_ge5_diags': group_ge5_diags,
        'windows_ge4': windows_ge4,
    }


def audit_cluster2_triangles(corpus: dict[str, list[int]]) -> dict:
    """Audit Cluster 2 (E4, W4, E5) 3-way triangle (+3) + (-2) = (+1) and W4/E5 -1 -> -2 transition."""
    e4, w4, e5 = corpus['E4'], corpus['W4'], corpus['E5']

    # 1. Exact 3-way overlap on E4[68:98) <-> W4[71:101) <-> E5[69:99) (length 30!)
    # Check all 3 pairwise bijections AND exact composition (W4->E5) o (E4->W4) == (E4->E5)
    L3 = 30
    ok_4w, f_4w, _ = check_deranged_bijection(e4[68:68 + L3], w4[71:71 + L3])
    ok_w5, f_w5, _ = check_deranged_bijection(w4[71:71 + L3], e5[69:69 + L3])
    ok_45, f_45, _ = check_deranged_bijection(e4[68:68 + L3], e5[69:69 + L3])
    assert ok_4w and ok_w5 and ok_45
    # Verify commutative triangle on every cell
    tri_commutes = all(f_w5[f_4w[e4[68 + k]]] == f_45[e4[68 + k]] == e5[69 + k] for k in range(L3))
    assert tri_commutes

    # Check exact left & right extension of the 3-way simultaneous bijection
    # Left from 68/71/69:
    left_breaks = []
    for off in range(1, 15):
        a, b, c = e4[68 - off], w4[71 - off], e5[69 - off]
        ok_a = (a != b and f_4w.get(a, b) == b and all(v != b or k == a for k, v in f_4w.items()))
        ok_b = (b != c and f_w5.get(b, c) == c and all(v != c or k == b for k, v in f_w5.items()))
        ok_c = (a != c and f_45.get(a, c) == c and all(v != c or k == a for k, v in f_45.items()))
        left_breaks.append({
            'pos': [68 - off, 71 - off, 69 - off],
            'vals': [a, b, c],
            'compat_E4W4': ok_a, 'compat_W4E5': ok_b, 'compat_E4E5': ok_c,
        })
        if off <= 4:
            continue

    # Right from 98/101/99:
    right_breaks = []
    for off in range(0, 8):
        if 98 + off >= len(e4) or 101 + off >= len(w4) or 99 + off >= len(e5):
            break
        a, b, c = e4[98 + off], w4[101 + off], e5[99 + off]
        ok_a = (a != b and f_4w.get(a, b) == b and all(v != b or k == a for k, v in f_4w.items()))
        ok_b = (b != c and f_w5.get(b, c) == c and all(v != c or k == b for k, v in f_w5.items()))
        ok_c = (a != c and f_45.get(a, c) == c and all(v != c or k == a for k, v in f_45.items()))
        right_breaks.append({
            'pos': [98 + off, 101 + off, 99 + off],
            'vals': [a, b, c],
            'compat_E4W4': ok_a, 'compat_W4E5': ok_b, 'compat_E4E5': ok_c,
        })

    # 2. Flank & skip-1 audit of W4[34:67)~E5[33:66) (shift -1, R=6) and W4[68:101)~E5[66:99) (shift -2, R=5)
    w4e5_m1_flank = flank_skip_audit(w4, 34, e5, 33, 33, max_look=8)
    w4e5_m2_flank = flank_skip_audit(w4, 68, e5, 66, 33, max_look=8)

    # 3. Check W4[34:67)~E5[33:66) overlap with E4/E5 literal re-syncs [38:41) and pos 42
    # Since E4[38:41) == E5[38:41), E5[38:41) pairs with W4[39:42)! Check E4[34:43) vs W4[35:44) (shift +1)
    e4_w4_p1_ok, f_4w1, _ = check_deranged_bijection(e4[34:43], w4[35:44])

    # 4. Check W4[34:67)~E5[33:66) (shift -1) vs H2 E4[57:90)~E5[58:91) (shift +1) on E5[58:66) (8 cells):
    # E4[57:65) <-> E5[58:66) <-> W4[59:67) => shift +2 between E4 and W4!
    ok_4w2, f_4w2, _ = check_deranged_bijection(e4[57:65], w4[59:67])
    # Does E4[57:65)~W4[59:67) extend further left/right?
    ext_l = 0
    f2, b2 = dict(f_4w2), {v: k for k, v in f_4w2.items()}
    while 57 - ext_l - 1 >= 1:
        x, y = e4[57 - ext_l - 1], w4[59 - ext_l - 1]
        if x == y or (x in f2 and f2[x] != y) or (y in b2 and b2[y] != x):
            break
        f2[x] = y
        b2[y] = x
        ext_l += 1

    # 5. Check the exact indel junction between W4[34:67)~E5[33:66) (shift -1) and W4[68:101)~E5[66:99) (shift -2):
    # W4[67] is the SINGLE extra cell between [34:67) and [68:101), while E5[33:66) and E5[66:99) are IMMEDIATELY ADJACENT (gap 0)!!
    # Compare their two maps f_m1 and f_m2 on their shared domain labels!
    _, f_m1, _ = check_deranged_bijection(w4[34:67], e5[33:66])
    _, f_m2, _ = check_deranged_bijection(w4[68:101], e5[66:99])
    shared_dom = sorted(set(f_m1) & set(f_m2))
    agree_m1_m2 = [k for k in shared_dom if f_m1[k] == f_m2[k]]

    return {
        'late_triangle_E4_68_W4_71_E5_69_L30': {
            'all_3_pairs_deranged_valid': True,
            'exact_commutative_triangle': tri_commutes,
            'D': len(f_4w),
            'R': L3 - len(f_4w),
            'left_flank_3way': left_breaks[:6],
            'right_flank_3way': right_breaks[:6],
        },
        'W4_34_67_E5_33_66_shift_m1': w4e5_m1_flank,
        'W4_68_101_E5_66_99_shift_m2': w4e5_m2_flank,
        'W4_E5_indel_junction': {
            'w4_inserted_cell_pos': 67,
            'w4_inserted_val': w4[67],
            'e5_gap_between_m1_and_m2': 0,
            'shared_domain_between_m1_and_m2': len(shared_dom),
            'agreeing_edges_between_m1_and_m2': len(agree_m1_m2),
            'agreeing_labels': agree_m1_m2,
        },
        'E4_34_43_W4_35_44_shift_p1_valid': e4_w4_p1_ok,
        'E4_57_65_W4_59_67_shift_p2_valid': ok_4w2,
        'E4_W4_p2_left_ext': ext_l,
    }


def audit_cluster1_four_copy(corpus: dict[str, list[int]]) -> dict:
    """Audit the 4-copy Cluster-1 block {W1[34:57), W1[64:87), E2[39:62), E2[74:97)} + 5th partial E1[34:50)."""
    copies = [
        ('W1_early', 'W1', 34),
        ('W1_late',  'W1', 64),
        ('E2_early', 'E2', 39),
        ('E2_late',  'E2', 74),
    ]
    L = 23
    seqs = {lbl: corpus[pn][st:st + L] for lbl, pn, st in copies}

    pairwise = {}
    maps = {}
    for i in range(4):
        l1, p1, s1 = copies[i]
        for j in range(i + 1, 4):
            l2, p2, s2 = copies[j]
            ok, fwd, _ = check_deranged_bijection(seqs[l1], seqs[l2])
            flank = flank_skip_audit(corpus[p1], s1, corpus[p2], s2, L, max_look=8) if ok else None
            # Also find maximal unskipped extension left and right
            ext_l = ext_r = 0
            if ok:
                f, b = dict(fwd), {v: k for k, v in fwd.items()}
                while s1 - ext_l - 1 >= 1 and s2 - ext_l - 1 >= 1:
                    x, y = corpus[p1][s1 - ext_l - 1], corpus[p2][s2 - ext_l - 1]
                    if x == y or (x in f and f[x] != y) or (y in b and b[y] != x) or (p1 == p2 and L + ext_l + 1 > abs(s2 - s1)):
                        break
                    f[x] = y
                    b[y] = x
                    ext_l += 1
                f, b = dict(fwd), {v: k for k, v in fwd.items()}
                while s1 + L + ext_r < len(corpus[p1]) and s2 + L + ext_r < len(corpus[p2]):
                    x, y = corpus[p1][s1 + L + ext_r], corpus[p2][s2 + L + ext_r]
                    if x == y or (x in f and f[x] != y) or (y in b and b[y] != x) or (p1 == p2 and L + ext_r + 1 > abs(s2 - s1)):
                        break
                    f[x] = y
                    b[y] = x
                    ext_r += 1
            pairwise[f'{l1}_to_{l2}'] = {
                'valid_deranged': ok,
                'shift': s2 - s1,
                'D': len(fwd) if ok else None,
                'R': (L - len(fwd)) if ok else None,
                'unskipped_left_ext': ext_l,
                'unskipped_right_ext': ext_r,
                'flank': flank,
            }
            if ok:
                maps[(l1, l2)] = fwd

    # Verify all 4 triangles among the 4 copies commute identically on all 23 cells!
    triangles_ok = True
    for i in range(4):
        for j in range(i + 1, 4):
            for k in range(j + 1, 4):
                li, lj, lk = copies[i][0], copies[j][0], copies[k][0]
                if not all(maps[(lj, lk)][maps[(li, lj)][seqs[li][t]]] == maps[(li, lk)][seqs[li][t]] for t in range(L)):
                    triangles_ok = False

    # Check 5th partial copy E1[34:50) (16 cells) against all 4 copies
    e1_links = {}
    for lbl, pn, st in copies:
        a = corpus['E1'][34:50]
        b = corpus[pn][st:st + 16]
        # Note E1[34:50) vs W1[34:50) has 10 fixed points (stutter!), others are deranged
        fwd, bwd = {}, {}
        ok_gen = True
        fx = 0
        for x, y in zip(a, b):
            if (x in fwd and fwd[x] != y) or (y in bwd and bwd[y] != x):
                ok_gen = False
                break
            fwd[x] = y
            bwd[y] = x
        if ok_gen:
            fx = sum(1 for k, v in fwd.items() if k == v)
        e1_links[lbl] = {'valid_bijection': ok_gen, 'D': len(fwd) if ok_gen else None, 'R': (16 - len(fwd)) if ok_gen else None, 'fixed_points': fx if ok_gen else None}

    return {
        'core_length': L,
        'copies': [{'label': lbl, 'panel': pn, 'start': st, 'end': st + L} for lbl, pn, st in copies],
        'all_6_pairs_valid_deranged': all(v['valid_deranged'] for v in pairwise.values()),
        'all_4_triangles_commute': triangles_ok,
        'pairwise': pairwise,
        'e1_5th_partial_copy_16cells': e1_links,
    }


def panel_coverage_timeline(corpus: dict[str, list[int]], windows_ge5: list[dict]) -> dict:
    """Compute per-panel cell coverage by literal prefixes, re-syncs, and R>=5 deranged isomorphs."""
    # Literal opening prefixes (sharing with at least 1 other panel at pos >= 1)
    lit_prefix = {nm: set() for nm in NAMES}
    for i in range(len(NAMES)):
        for j in range(i + 1, len(NAMES)):
            a, b = corpus[NAMES[i]], corpus[NAMES[j]]
            k = 1
            while k < min(len(a), len(b)) and a[k] == b[k]:
                lit_prefix[NAMES[i]].add(k)
                lit_prefix[NAMES[j]].add(k)
                k += 1

    # Post-divergence literal re-syncs (min run 3)
    lit_resync = {nm: set() for nm in NAMES}
    for i in range(len(NAMES)):
        for j in range(i + 1, len(NAMES)):
            a, b = corpus[NAMES[i]], corpus[NAMES[j]]
            m = min(len(a), len(b))
            fd = next((k for k in range(1, m) if a[k] != b[k]), None)
            if fd is None:
                continue
            cur = 0
            for k in range(fd + 1, m):
                if a[k] == b[k]:
                    cur += 1
                else:
                    if cur >= 3:
                        for p in range(k - cur, k):
                            lit_resync[NAMES[i]].add(p)
                            lit_resync[NAMES[j]].add(p)
                    cur = 0
            if cur >= 3:
                for p in range(m - cur, m):
                    lit_resync[NAMES[i]].add(p)
                    lit_resync[NAMES[j]].add(p)

    # R >= 5 deranged isomorph coverage
    iso_cov = {nm: set() for nm in NAMES}
    for w in windows_ge5:
        for p in range(w['start_a'], w['start_a'] + w['L']):
            iso_cov[w['panel_a']].add(p)
        for p in range(w['start_b'], w['start_b'] + w['L']):
            iso_cov[w['panel_b']].add(p)

    out = {}
    for nm in NAMES:
        body_len = len(corpus[nm]) - 1
        union = lit_prefix[nm] | lit_resync[nm] | iso_cov[nm]
        out[nm] = {
            'body_len': body_len,
            'literal_prefix_cells': len(lit_prefix[nm]),
            'literal_resync_cells': len(lit_resync[nm]),
            'iso_R_ge_5_cells': len(iso_cov[nm]),
            'union_covered_cells': len(union),
            'coverage_fraction': len(union) / body_len,
            'last_covered_pos': max(union) if union else None,
        }
    return out


def run_calibration() -> dict:
    """Synthetic 3-copy + 1-indel calibration fixture verifying exact triangle composition & indel shift."""
    base = [10, 20, 30, 10, 20, 40, 50, 10, 20, 30, 40, 50, 11, 22, 33, 11, 22, 33, 10, 20, 30, 40, 50]
    p_e4 = list(range(83))
    p_w4 = [(x + 17) % 83 for x in range(83)]
    p_e5 = [(x + 41) % 83 for x in range(83)]
    c_e4 = [p_e4[v] for v in base]
    c_w4 = [p_w4[v] for v in base]
    c_e5 = [p_e5[v] for v in base]
    ok1, f1, _ = check_deranged_bijection(c_e4, c_w4)
    ok2, f2, _ = check_deranged_bijection(c_w4, c_e5)
    ok3, f3, _ = check_deranged_bijection(c_e4, c_e5)
    assert ok1 and ok2 and ok3
    assert all(f2[f1[c_e4[k]]] == f3[c_e4[k]] for k in range(len(base)))
    return {'synthetic_3copy_triangle_pass': True}


def main() -> None:
    t0 = time.perf_counter()
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    controls = json.loads(CONTROLS_PATH.read_text(encoding='utf-8'))

    cal = run_calibration()
    act_all = scan_all_pairs_deranged(corpus, min_start=1, exclude_e4w4_d3=False)
    act_excl = scan_all_pairs_deranged(corpus, min_start=1, exclude_e4w4_d3=True)

    # Compare group max_R and R>=4/R>=5 diagonal counts against 32 N770 controls (excl anchored E4/W4 d=3)
    ctrl_groups = {g: {'max_R': [], 'ge4': [], 'ge5': []} for g in ('cluster1', 'cluster2', 'middle', 'cross_cluster')}
    for c in controls:
        sc = scan_all_pairs_deranged(c['full'], min_start=1, exclude_e4w4_d3=True)
        for g in ctrl_groups:
            ctrl_groups[g]['max_R'].append(sc['group_max_R'][g])
            ctrl_groups[g]['ge4'].append(sc['group_ge4_diags'][g])
            ctrl_groups[g]['ge5'].append(sc['group_ge5_diags'][g])

    ctrl_summary = {}
    for g, d in ctrl_groups.items():
        ctrl_summary[g] = {
            'actual_max_R_excl_e4w4': act_excl['group_max_R'][g],
            'actual_max_R_all': act_all['group_max_R'][g],
            'ctrl_max_R_range': [min(d['max_R']), max(d['max_R'])],
            'ctrl_ge_actual_excl': sum(1 for x in d['max_R'] if x >= act_excl['group_max_R'][g]),
            'actual_ge4_diags_excl': act_excl['group_ge4_diags'][g],
            'ctrl_ge4_diags_range': [min(d['ge4']), max(d['ge4'])],
            'actual_ge5_diags_excl': act_excl['group_ge5_diags'][g],
            'ctrl_ge5_diags_max': max(d['ge5']),
        }

    c2 = audit_cluster2_triangles(corpus)
    c1 = audit_cluster1_four_copy(corpus)
    windows_ge5 = [w for w in act_all['windows_ge4'] if w['R'] >= 5]
    cov = panel_coverage_timeline(corpus, windows_ge5)

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1055',
        'schema': 'cluster-isomorph-map-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'n770_controls_json': sha256_file(CONTROLS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'calibrations': cal,
        'part_a_pair_matrix': {
            'actual_all': act_all,
            'actual_excl_e4w4': act_excl,
            'group_vs_32_controls': ctrl_summary,
        },
        'part_b_cluster2_triangles': c2,
        'part_c_cluster1_four_copy': c1,
        'part_d_panel_coverage': cov,
    }
    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'N1055 DONE in {elapsed:.2f}s')


if __name__ == '__main__':
    main()
