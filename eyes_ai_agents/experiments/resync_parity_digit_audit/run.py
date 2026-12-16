"""N1045: Re-sync breakage, four-way overlap, shift-parity scan, and base-5 digit audit.

Sole canonical corpus: data/corpus.json (1036 symbols; zero-based, header-inclusive,
half-open intervals). Retrospective descriptive/structural analysis only.
"""
from __future__ import annotations

import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')

WINDOWS = {
    'H3': ('E4', 68, 'W4', 71, 34),
    'H5': ('W1', 29, 'E2', 34, 28),
    'H1': ('E2', 39, 'E2', 74, 32),
    'H2': ('E4', 57, 'E5', 58, 33),
    'S':  ('E1', 33, 'W1', 33, 17),
}

RESYNC_RUNS = [
    ('E1', 'W1', 29, 33),
    ('E1', 'W1', 37, 50),
    ('E4', 'E5', 25, 28),
    ('E4', 'E5', 29, 32),
    ('E4', 'E5', 38, 41),
]

BURST_INTERVALS = [
    ('E1', 'W1', 25, 29),
    ('E1', 'W1', 33, 37),
    ('E4', 'E5', 21, 25),
    ('E4', 'E5', 28, 29),
    ('E4', 'E5', 32, 35),
    ('E4', 'E5', 36, 38),
]

PREFIX_BREAKS = [3, 6, 10, 21, 25]
BURST_BOUNDARIES = sorted({21, 25, 28, 29, 32, 33, 37, 38, 41, 50})


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def partial_bijection(seq_a: list[int], seq_b: list[int]) -> tuple[dict[int, int], dict[int, int]] | None:
    fwd: dict[int, int] = {}
    bwd: dict[int, int] = {}
    for a, b in zip(seq_a, seq_b):
        if (a in fwd and fwd[a] != b) or (b in bwd and bwd[b] != a):
            return None
        fwd[a] = b
        bwd[b] = a
    return fwd, bwd


def explain_conflict(a: int, b: int, fwd: dict[int, int], bwd: dict[int, int]) -> list[str]:
    reasons = []
    if a in fwd and fwd[a] != b:
        reasons.append(f'fwd:{a}->{fwd[a]}!= {b}')
    if b in bwd and bwd[b] != a:
        reasons.append(f'bwd:{bwd[b]}->{b} != {a}')
    return reasons


def flank_breakage_and_skip(
    seq_a: list[int],
    sa: int,
    seq_b: list[int],
    sb: int,
    length: int,
    max_look: int = 8,
) -> dict:
    """Audit exact left/right break reasons and 1-cell-skip continuation."""
    res = partial_bijection(seq_a[sa:sa + length], seq_b[sb:sb + length])
    assert res is not None, 'Core window is not a valid partial bijection'
    base_fwd, base_bwd = res
    base_d = len(base_fwd)
    base_r = length - base_d

    out = {
        'length': length,
        'distinct': base_d,
        'R': base_r,
        'fixed_points': sum(1 for k, v in base_fwd.items() if k == v),
        'shift': sb - sa,
        'shift_parity': 'odd' if (sb - sa) % 2 else 'even',
    }

    for side in ('left', 'right'):
        if side == 'left':
            break_pos_a, break_pos_b = sa - 1, sb - 1
            step = -1
        else:
            break_pos_a, break_pos_b = sa + length, sb + length
            step = 1

        if not (0 <= break_pos_a < len(seq_a) and 0 <= break_pos_b < len(seq_b)):
            out[side] = {'in_bounds': False}
            continue

        ba, bb = seq_a[break_pos_a], seq_b[break_pos_b]
        break_reasons = explain_conflict(ba, bb, base_fwd, base_bwd)

        # Skip the single breaking cell and extend greedily with a copy of the base map
        fwd = dict(base_fwd)
        bwd = dict(base_bwd)
        cont_cells = []
        delta_r = 0
        next_break = None
        for k in range(1, max_look + 1):
            pa = break_pos_a + step * k
            pb = break_pos_b + step * k
            if not (0 <= pa < len(seq_a) and 0 <= pb < len(seq_b)):
                next_break = {'pos_a': pa, 'pos_b': pb, 'reason': 'out_of_bounds'}
                break
            va, vb = seq_a[pa], seq_b[pb]
            conflicts = explain_conflict(va, vb, fwd, bwd)
            if conflicts:
                next_break = {'pos_a': pa, 'pos_b': pb, 'a': va, 'b': vb, 'reasons': conflicts}
                break
            is_repeat = (va in fwd)
            if is_repeat:
                delta_r += 1
            fwd[va] = vb
            bwd[vb] = va
            cont_cells.append({'pos_a': pa, 'pos_b': pb, 'a': va, 'b': vb, 'repeat_hit': is_repeat})

        out[side] = {
            'in_bounds': True,
            'break_pos_a': break_pos_a,
            'break_pos_b': break_pos_b,
            'break_pair': [ba, bb],
            'break_reasons': break_reasons,
            'skip1_continuation_len': len(cont_cells),
            'skip1_delta_R': delta_r,
            'skip1_cells': cont_cells,
            'skip1_next_break': next_break,
        }
    return out


def block_residue_check() -> dict:
    """Check modular alignment of prefix divergence and burst boundary indices."""
    res = {}
    for label, pts in [('prefix_breaks', PREFIX_BREAKS), ('burst_boundaries', BURST_BOUNDARIES), ('all_combined', sorted(set(PREFIX_BREAKS + BURST_BOUNDARIES)))]:
        by_mod = {}
        for m in (2, 3, 4, 5):
            raw_counts = Counter(p % m for p in pts)
            body_counts = Counter((p - 1) % m for p in pts)
            by_mod[str(m)] = {
                'raw_residues': {str(k): raw_counts[k] for k in range(m)},
                'body_residues': {str(k): body_counts[k] for k in range(m)},
                'raw_max_share': max(raw_counts.values()) / len(pts),
                'body_max_share': max(body_counts.values()) / len(pts),
            }
        res[label] = {'positions': pts, 'by_mod': by_mod}
    return res


def four_way_overlap_audit(corpus: dict[str, list[int]]) -> dict:
    """Audit E1[34:50), W1[34:57), E2[39:62), E2[74:97) overlap chain and extensions."""
    w1 = corpus['W1']
    e1 = corpus['E1']
    e2 = corpus['E2']

    # Core 23-cell overlap of H5 (W1[29:57)~E2[34:62)) and H1 (E2[39:71)~E2[74:106)):
    # W1[34:57) <-> E2[39:62) <-> E2[74:97)
    core_len = 23
    w1_core = w1[34:34 + core_len]
    e2a_core = e2[39:39 + core_len]
    e2b_core = e2[74:74 + core_len]

    comp = partial_bijection(w1_core, e2b_core)
    assert comp is not None, 'H1 o H5 must be a valid partial bijection on the 23-cell overlap'
    fwd, bwd = comp

    # Cycle/path decomposition of H1 o H5 on the 23-cell core
    fixed = sorted(k for k, v in fwd.items() if k == v)
    visited = set()
    cycles = []
    paths = []
    # Find pure cycles
    for node in sorted(fwd):
        if node in visited:
            continue
        cur = node
        seen_local = {}
        seq = []
        while cur in fwd and cur not in seen_local and cur not in visited:
            seen_local[cur] = len(seq)
            seq.append(cur)
            cur = fwd[cur]
        if cur in seen_local:
            cyc = seq[seen_local[cur]:]
            cycles.append(cyc)
            visited.update(cyc)
    # Find maximal directed paths not in cycles
    starts = sorted(k for k in fwd if k not in visited and k not in bwd)
    for st in starts:
        seq = [st]
        cur = st
        while cur in fwd:
            cur = fwd[cur]
            seq.append(cur)
        paths.append(seq)
        visited.update(seq)

    # Flank audit of W1[34:57) ~ E2[74:97) (shift +40, EVEN!)
    comp_flank = flank_breakage_and_skip(w1, 34, e2, 74, core_len, max_look=12)

    # Also check exact maximal extension of W1[34:57) ~ E2[74:97) leftward and rightward
    # (without skipping)
    ext_l = 0
    f_l, b_l = dict(fwd), dict(bwd)
    while 34 - ext_l - 1 >= 0 and 74 - ext_l - 1 >= 0:
        a = w1[34 - ext_l - 1]
        b = e2[74 - ext_l - 1]
        if (a in f_l and f_l[a] != b) or (b in b_l and b_l[b] != a):
            break
        f_l[a] = b
        b_l[b] = a
        ext_l += 1

    ext_r = 0
    f_r, b_r = dict(fwd), dict(bwd)
    while 34 + core_len + ext_r < len(w1) and 74 + core_len + ext_r < len(e2):
        a = w1[34 + core_len + ext_r]
        b = e2[74 + core_len + ext_r]
        if (a in f_r and f_r[a] != b) or (b in b_r and b_r[b] != a):
            break
        f_r[a] = b
        b_r[b] = a
        ext_r += 1

    # Four-way 16-cell slice: E1[34:50), W1[34:50), E2[39:55), E2[74:90)
    rows_4way = []
    for off in range(16):
        rows_4way.append({
            'offset': off,
            'E1_pos': 34 + off, 'E1': e1[34 + off],
            'W1_pos': 34 + off, 'W1': w1[34 + off],
            'E2a_pos': 39 + off, 'E2a': e2[39 + off],
            'E2b_pos': 74 + off, 'E2b': e2[74 + off],
            'E1_eq_W1': e1[34 + off] == w1[34 + off],
        })
    e1_to_e2b = partial_bijection(e1[34:50], e2[74:90])
    e1_flank = flank_breakage_and_skip(e1, 34, e2, 74, 16, max_look=10) if e1_to_e2b is not None else None

    return {
        'core_window': ['W1', 34, 'E2', 74, core_len],
        'shift': 40,
        'shift_parity': 'even',
        'distinct': len(fwd),
        'R': core_len - len(fwd),
        'fixed_points': fixed,
        'cycles': cycles,
        'paths': paths,
        'unskipped_left_ext': ext_l,
        'unskipped_right_ext': ext_r,
        'flank_audit': comp_flank,
        'e1_16cell_valid': e1_to_e2b is not None,
        'e1_16cell_R': (16 - len(e1_to_e2b[0])) if e1_to_e2b is not None else None,
        'e1_16cell_flank': e1_flank,
        'four_way_16_rows': rows_4way,
    }


def scan_shift_parity(
    corpus: dict[str, list[int]],
    min_start: int = 1,
    exclude_e4w4_diag: bool = False,
    mode: str = 'deranged',
) -> dict:
    """Exact O(L) sliding-window scan of maximal valid non-literal/deranged isomorphs by shift parity.

    mode='deranged': forbids any fixed point A[i]==B[j] inside the window (exact N759 criterion).
    mode='nonliteral': allows partial fixed points (like stutter), excluding windows that are 100% literal-equal.
    """
    best = {
        'even': {'max_R': -1, 'windows_R_ge_5': 0, 'windows_R_ge_6': 0, 'top': []},
        'odd': {'max_R': -1, 'windows_R_ge_5': 0, 'windows_R_ge_6': 0, 'top': []},
    }
    top_lists = {'even': [], 'odd': []}

    for idx_a in range(len(NAMES)):
        pa = NAMES[idx_a]
        seq_a = corpus[pa]
        len_a = len(seq_a)
        for idx_b in range(idx_a, len(NAMES)):
            pb = NAMES[idx_b]
            seq_b = corpus[pb]
            len_b = len(seq_b)
            same_panel = (idx_a == idx_b)

            d_min = 1 if same_panel else -(len_a - 1 - min_start)
            d_max = len_b - 1 - min_start
            for d in range(d_min, d_max + 1):
                if exclude_e4w4_diag and pa == 'E4' and pb == 'W4' and d == 3:
                    continue

                a0 = max(min_start, min_start - d)
                a_end = min(len_a, len_b - d)
                if a_end - a0 < 2:
                    continue

                parity = 'odd' if (d % 2) else 'even'
                last_a: dict[int, int] = {}
                last_b: dict[int, int] = {}
                l = a0
                non_eq_count = 0

                # Track distinct count inside [l, r] via active occurrence counts
                # Since [l, r] is always a bijection, distinct == number of keys in [l, r]
                # Even simpler: maintain counts of a-symbols in [l, r]
                cnt_a: dict[int, int] = {}
                distinct = 0

                # Record maximal windows: when window shrinks or ends at a_end-1
                prev_r_best_recorded = False
                for r in range(a0, a_end):
                    va = seq_a[r]
                    vb = seq_b[r + d]

                    new_l = l
                    if mode == 'deranged' and va == vb:
                        new_l = r + 1
                    else:
                        if va in last_a and last_a[va] >= new_l and seq_b[last_a[va] + d] != vb:
                            new_l = last_a[va] + 1
                        if vb in last_b and last_b[vb] >= new_l and seq_a[last_b[vb]] != va:
                            new_l = last_b[vb] + 1
                        if same_panel and r - new_l + 1 > d:
                            new_l = r - d + 1

                    # If l is about to advance, [l, r-1] was locally right-maximal
                    if new_l > l and r > l:
                        win_len = r - l
                        win_R = win_len - distinct
                        if (mode == 'deranged' or non_eq_count > 0) and win_R >= 1:
                            bkt = best[parity]
                            if win_R > bkt['max_R']:
                                bkt['max_R'] = win_R
                            if win_R >= 5:
                                bkt['windows_R_ge_5'] += 1
                            if win_R >= 6:
                                bkt['windows_R_ge_6'] += 1
                            if win_R >= 4:
                                top_lists[parity].append((win_R, win_len, pa, l, pb, l + d, d))

                    if mode == 'deranged' and va == vb:
                        cnt_a.clear()
                        distinct = 0
                        non_eq_count = 0
                        l = r + 1
                        last_a[va] = r
                        last_b[vb] = r
                        continue

                    while l < new_l:
                        old_va = seq_a[l]
                        old_vb = seq_b[l + d]
                        if old_va != old_vb:
                            non_eq_count -= 1
                        cnt_a[old_va] -= 1
                        if cnt_a[old_va] == 0:
                            del cnt_a[old_va]
                            distinct -= 1
                        l += 1

                    if va != vb:
                        non_eq_count += 1
                    if va not in cnt_a:
                        cnt_a[va] = 1
                        distinct += 1
                    else:
                        cnt_a[va] += 1
                    last_a[va] = r
                    last_b[vb] = r

                # Flush final window [l, a_end - 1]
                if a_end > l:
                    win_len = a_end - l
                    win_R = win_len - distinct
                    if (mode == 'deranged' or non_eq_count > 0) and win_R >= 1:
                        bkt = best[parity]
                        if win_R > bkt['max_R']:
                            bkt['max_R'] = win_R
                        if win_R >= 5:
                            bkt['windows_R_ge_5'] += 1
                        if win_R >= 6:
                            bkt['windows_R_ge_6'] += 1
                        if win_R >= 4:
                            top_lists[parity].append((win_R, win_len, pa, l, pb, l + d, d))

    for parity in ('even', 'odd'):
        top_lists[parity].sort(key=lambda t: (-t[0], -t[1], t[2], t[3], t[4], t[5]))
        best[parity]['top'] = [
            {'R': t[0], 'L': t[1], 'D': t[1] - t[0], 'panel_a': t[2], 'start_a': t[3], 'panel_b': t[4], 'start_b': t[5], 'shift': t[6]}
            for t in top_lists[parity][:15]
        ]
    return best


def orientation_histogram_tvd(corpus: dict[str, list[int]], min_start: int = 1) -> dict:
    """Compute even-index (upright) vs odd-index (inverted) histogram TVD & L1."""
    even_cnt = Counter()
    odd_cnt = Counter()
    for name in NAMES:
        seq = corpus[name]
        for pos in range(min_start, len(seq)):
            if pos % 2 == 0:
                even_cnt[seq[pos]] += 1
            else:
                odd_cnt[seq[pos]] += 1
    n_even = sum(even_cnt.values())
    n_odd = sum(odd_cnt.values())
    l1 = sum(abs(even_cnt[v] / n_even - odd_cnt[v] / n_odd) for v in range(83))
    tvd = 0.5 * l1
    # Also compute per-symbol max |even - odd| count difference
    max_diff = max(abs(even_cnt[v] - odd_cnt[v]) for v in range(83))
    return {'n_even': n_even, 'n_odd': n_odd, 'tvd': tvd, 'l1': l1, 'max_count_diff': max_diff}


def to_base5(v: int) -> tuple[int, int, int]:
    return (v // 25, (v // 5) % 5, v % 5)


def base5_pair_metrics(pairs: list[tuple[int, int]]) -> dict:
    """Compute base-5 digit divergence stats for a list of (a, b) pairs in 0..82."""
    n = len(pairs)
    assert n > 0
    hamming_sum = 0
    eq_pos = [0, 0, 0]
    diff_cnt = [Counter(), Counter(), Counter()]
    opp_flips = 0
    total_changed_digits = 0
    for a, b in pairs:
        da = to_base5(a)
        db = to_base5(b)
        for k in range(3):
            if da[k] == db[k]:
                eq_pos[k] += 1
            else:
                hamming_sum += 1
                total_changed_digits += 1
                if {da[k], db[k]} in ({1, 3}, {2, 4}):
                    opp_flips += 1
            diff_cnt[k][(db[k] - da[k]) % 5] += 1

    max_nonzero_shift = max(
        (cnt for k in range(3) for d, cnt in diff_cnt[k].items() if d != 0),
        default=0,
    )
    return {
        'n_pairs': n,
        'mean_hamming': hamming_sum / n,
        'eq_rates': [c / n for c in eq_pos],
        'eq_counts': eq_pos,
        'max_nonzero_shift_count': max_nonzero_shift,
        'opp_flip_rate_of_changed': (opp_flips / total_changed_digits) if total_changed_digits else 0.0,
        'diff_distributions': [{str(d): diff_cnt[k][d] for d in range(5)} for k in range(3)],
    }


def relabel_control_test(pairs: list[tuple[int, int]], n_controls: int = 1000, seed: int = 104500) -> dict:
    """Compare actual base-5 metrics on pairs against global random bijections of 0..82."""
    actual = base5_pair_metrics(pairs)
    rng = random.Random(seed)
    labels = list(range(83))

    hammings = []
    eq0, eq1, eq2 = [], [], []
    max_shifts = []
    opp_rates = []

    for _ in range(n_controls):
        perm = labels[:]
        rng.shuffle(perm)
        mapped = [(perm[a], perm[b]) for a, b in pairs]
        m = base5_pair_metrics(mapped)
        hammings.append(m['mean_hamming'])
        eq0.append(m['eq_rates'][0])
        eq1.append(m['eq_rates'][1])
        eq2.append(m['eq_rates'][2])
        max_shifts.append(m['max_nonzero_shift_count'])
        opp_rates.append(m['opp_flip_rate_of_changed'])

    def rank_summary(val: float, dist: list[float]) -> dict:
        s = sorted(dist)
        return {
            'actual': val,
            'ctrl_min': s[0],
            'ctrl_median': s[len(s) // 2],
            'ctrl_max': s[-1],
            'ctrl_le_actual': sum(1 for x in s if x <= val),
            'ctrl_ge_actual': sum(1 for x in s if x >= val),
        }

    return {
        'actual': actual,
        'n_controls': n_controls,
        'seed': seed,
        'mean_hamming': rank_summary(actual['mean_hamming'], hammings),
        'eq_d0': rank_summary(actual['eq_rates'][0], eq0),
        'eq_d1': rank_summary(actual['eq_rates'][1], eq1),
        'eq_d2': rank_summary(actual['eq_rates'][2], eq2),
        'max_nonzero_shift_count': rank_summary(actual['max_nonzero_shift_count'], max_shifts),
        'opp_flip_rate_of_changed': rank_summary(actual['opp_flip_rate_of_changed'], opp_rates),
    }


def run_calibrations() -> dict:
    """Synthetic positive/negative calibrations for Parts A, B, C, and D."""
    # Calibration A: 1-cell glitch flank vs true desync flank
    seq_a = [10, 20, 30, 10, 20, 40, 50, 10, 20, 30, 40, 50, 10, 20]
    # Core [0:5) maps x -> x+1; pos 5 is a 1-cell glitch (40->99? use 82, breaking 40->41? wait: 40 not yet seen! Use 10 at pos 5!)
    seq_a = [10, 20, 30, 10, 20, 10, 30, 10, 20, 30, 10, 20]
    seq_b = [11, 21, 31, 11, 21, 77, 31, 11, 21, 31, 11, 21]  # pos 5 glitches 10->77 instead of 11; pos 6..11 resume!
    cal_a_glitch = flank_breakage_and_skip(seq_a, 0, seq_b, 0, 5, max_look=8)
    seq_b_desync = [11, 21, 31, 11, 21, 77, 78, 79, 80, 81, 82, 0]  # pos 5 breaks 10->77, pos 6 breaks 30->78
    cal_a_desync = flank_breakage_and_skip(seq_a, 0, seq_b_desync, 0, 5, max_look=8)
    assert cal_a_glitch['right']['skip1_continuation_len'] == 6 and cal_a_glitch['right']['skip1_delta_R'] == 6
    assert cal_a_desync['right']['skip1_continuation_len'] == 0 and cal_a_desync['right']['skip1_delta_R'] == 0

    # Calibration B: synthetic 3-panel chain
    c_w1 = [0] * 34 + [1, 2, 3, 1, 2, 3, 4, 5, 6, 4, 5, 6, 7, 8, 9, 7, 8, 9, 10, 11, 12, 10, 11]
    c_e2_a = [v + 20 for v in c_w1[34:]]
    c_e2_b = [v + 40 for v in c_w1[34:]]
    comp = partial_bijection(c_w1[34:], c_e2_b)
    assert comp is not None and len(comp[0]) == 12 and (23 - len(comp[0])) == 11

    # Calibration C: alternating two-orientation alphabet vs single alphabet
    rng = random.Random(104501)
    # 9 synthetic panels of length 100: even positions draw from 0..41, odd positions draw from 42..82
    syn_alt = {}
    for name in NAMES:
        arr = [rng.randrange(83)]
        for pos in range(1, 100):
            arr.append(rng.randrange(0, 42) if pos % 2 == 0 else rng.randrange(42, 83))
        syn_alt[name] = arr
    # Plant a 24-cell repeated plaintext phrase over 6 chars at E1[10:34) and W1[12:36) (even shift +2)
    phrase = [rng.randrange(6) for _ in range(24)]
    for i, ch in enumerate(phrase):
        syn_alt['E1'][10 + i] = ch if (10 + i) % 2 == 0 else (42 + ch)
        syn_alt['W1'][12 + i] = (ch + 16) if (12 + i) % 2 == 0 else (42 + ch + 16)
    cal_c_tvd = orientation_histogram_tvd(syn_alt, min_start=1)
    cal_c_scan = scan_shift_parity(syn_alt, min_start=1, exclude_e4w4_diag=False, mode='deranged')
    assert cal_c_tvd['tvd'] > 0.99
    assert cal_c_scan['even']['max_R'] >= 12 and cal_c_scan['even']['max_R'] > cal_c_scan['odd']['max_R']

    # Calibration D: synthetic single-base-5-digit edit pairs
    syn_pairs = []
    for v in range(18):
        d0, d1, d2 = to_base5(v)
        b = 25 * d0 + 5 * d1 + ((d2 + 1) % 5)
        syn_pairs.append((v, b))
    cal_d = relabel_control_test(syn_pairs, n_controls=1000, seed=104502)
    assert cal_d['actual']['mean_hamming'] == 1.0
    assert cal_d['mean_hamming']['ctrl_le_actual'] == 0

    return {
        'part_a_glitch_vs_desync_pass': True,
        'part_a_glitch_cont_len': cal_a_glitch['right']['skip1_continuation_len'],
        'part_a_glitch_delta_R': cal_a_glitch['right']['skip1_delta_R'],
        'part_a_desync_cont_len': cal_a_desync['right']['skip1_continuation_len'],
        'part_b_chain_pass': True,
        'part_c_alt_tvd': cal_c_tvd['tvd'],
        'part_c_alt_even_max_R': cal_c_scan['even']['max_R'],
        'part_c_alt_odd_max_R': cal_c_scan['odd']['max_R'],
        'part_c_pass': True,
        'part_d_syn_mean_hamming': cal_d['actual']['mean_hamming'],
        'part_d_ctrl_le_actual': cal_d['mean_hamming']['ctrl_le_actual'],
        'part_d_pass': True,
    }


def main() -> None:
    t0 = time.perf_counter()
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    controls = json.loads(CONTROLS_PATH.read_text(encoding='utf-8'))
    assert len(controls) == 32

    calibrations = run_calibrations()

    # Part A: Flank breakage & 1-cell skip on H3, H5, H1, H2, S, plus block residues
    part_a_windows = {}
    for wname, (pa, sa, pb, sb, ln) in WINDOWS.items():
        part_a_windows[wname] = flank_breakage_and_skip(corpus[pa], sa, corpus[pb], sb, ln, max_look=8)

    part_a_resync_flanks = []
    for pa, pb, s, e in RESYNC_RUNS:
        # Check literal match flanking cells
        left_pair = [corpus[pa][s - 1], corpus[pb][s - 1]] if s > 0 else None
        right_pair = [corpus[pa][e], corpus[pb][e]] if e < min(len(corpus[pa]), len(corpus[pb])) else None
        part_a_resync_flanks.append({
            'panels': [pa, pb],
            'interval': [s, e],
            'length': e - s,
            'left_break_pos': s - 1,
            'left_pair': left_pair,
            'right_break_pos': e,
            'right_pair': right_pair,
        })

    part_a = {
        'isomorph_flanks': part_a_windows,
        'resync_flanks': part_a_resync_flanks,
        'block_residues': block_residue_check(),
    }

    # Part B: Four-way overlap chain E1 / W1 / E2(early) / E2(late)
    part_b = four_way_overlap_audit(corpus)

    # Part C: Shift-parity scan (deranged & nonliteral; body start=1 & full start=0; all & excl E4/W4 diag)
    # Plus orientation histogram TVD against 32 N770 controls
    actual_scans = {
        'body_deranged_all': scan_shift_parity(corpus, min_start=1, exclude_e4w4_diag=False, mode='deranged'),
        'body_deranged_excl_e4w4': scan_shift_parity(corpus, min_start=1, exclude_e4w4_diag=True, mode='deranged'),
        'body_nonliteral_excl_e4w4': scan_shift_parity(corpus, min_start=1, exclude_e4w4_diag=True, mode='nonliteral'),
        'full_deranged_excl_e4w4': scan_shift_parity(corpus, min_start=0, exclude_e4w4_diag=True, mode='deranged'),
    }
    actual_tvd_body = orientation_histogram_tvd(corpus, min_start=1)
    actual_tvd_full = orientation_histogram_tvd(corpus, min_start=0)

    ctrl_body_der_excl = []
    ctrl_body_nonlit_excl = []
    ctrl_tvds_body = []
    for c in controls:
        cf = c['full']
        sc_d = scan_shift_parity(cf, min_start=1, exclude_e4w4_diag=True, mode='deranged')
        sc_n = scan_shift_parity(cf, min_start=1, exclude_e4w4_diag=True, mode='nonliteral')
        tvd_b = orientation_histogram_tvd(cf, min_start=1)
        ctrl_body_der_excl.append({
            'seed': c['seed'],
            'even_max_R': sc_d['even']['max_R'],
            'odd_max_R': sc_d['odd']['max_R'],
            'even_ge5': sc_d['even']['windows_R_ge_5'],
            'odd_ge5': sc_d['odd']['windows_R_ge_5'],
        })
        ctrl_body_nonlit_excl.append({
            'seed': c['seed'],
            'even_max_R': sc_n['even']['max_R'],
            'odd_max_R': sc_n['odd']['max_R'],
        })
        ctrl_tvds_body.append(tvd_b['tvd'])

    part_c = {
        'actual_scans': actual_scans,
        'actual_orientation_tvd_body': actual_tvd_body,
        'actual_orientation_tvd_full': actual_tvd_full,
        'controls_deranged_excl_e4w4': {
            'even_max_R_dist': sorted(x['even_max_R'] for x in ctrl_body_der_excl),
            'odd_max_R_dist': sorted(x['odd_max_R'] for x in ctrl_body_der_excl),
            'even_ge_actual': sum(1 for x in ctrl_body_der_excl if x['even_max_R'] >= actual_scans['body_deranged_excl_e4w4']['even']['max_R']),
            'odd_ge_actual': sum(1 for x in ctrl_body_der_excl if x['odd_max_R'] >= actual_scans['body_deranged_excl_e4w4']['odd']['max_R']),
            'odd_minus_even_dist': sorted(x['odd_max_R'] - x['even_max_R'] for x in ctrl_body_der_excl),
            'actual_odd_minus_even': actual_scans['body_deranged_excl_e4w4']['odd']['max_R'] - actual_scans['body_deranged_excl_e4w4']['even']['max_R'],
            'per_control': ctrl_body_der_excl,
        },
        'controls_nonliteral_excl_e4w4': {
            'even_max_R_dist': sorted(x['even_max_R'] for x in ctrl_body_nonlit_excl),
            'odd_max_R_dist': sorted(x['odd_max_R'] for x in ctrl_body_nonlit_excl),
            'even_ge_actual': sum(1 for x in ctrl_body_nonlit_excl if x['even_max_R'] >= actual_scans['body_nonliteral_excl_e4w4']['even']['max_R']),
            'odd_ge_actual': sum(1 for x in ctrl_body_nonlit_excl if x['odd_max_R'] >= actual_scans['body_nonliteral_excl_e4w4']['odd']['max_R']),
        },
        'controls_orientation_tvd_body': {
            'min': min(ctrl_tvds_body),
            'median': sorted(ctrl_tvds_body)[16],
            'max': max(ctrl_tvds_body),
            'ge_actual': sum(1 for x in ctrl_tvds_body if x >= actual_tvd_body['tvd']),
        },
    }

    # Part D: Base-5 quinary digit-level divergence anatomy
    burst_pairs = []
    for pa, pb, s, e in BURST_INTERVALS:
        for pos in range(s, e):
            a, b = corpus[pa][pos], corpus[pb][pos]
            assert a != b, f'Expected differing burst cell at {pa}/{pb}[{pos}]'
            burst_pairs.append((a, b))
    assert len(burst_pairs) == 18

    iso_pairs = {}
    pooled_set = set()
    for wname in ('H3', 'H5', 'H1'):
        pa, sa, pb, sb, ln = WINDOWS[wname]
        fwd, _ = partial_bijection(corpus[pa][sa:sa + ln], corpus[pb][sb:sb + ln])
        plist = sorted(fwd.items())
        iso_pairs[wname] = plist
        pooled_set.update(plist)
    pooled_pairs = sorted(pooled_set)

    part_d = {
        'burst_18_pairs': [[a, b] for a, b in burst_pairs],
        'burst_18_audit': relabel_control_test(burst_pairs, n_controls=1000, seed=104500),
        'H3_edges_audit': relabel_control_test(iso_pairs['H3'], n_controls=1000, seed=104510),
        'H5_edges_audit': relabel_control_test(iso_pairs['H5'], n_controls=1000, seed=104520),
        'H1_edges_audit': relabel_control_test(iso_pairs['H1'], n_controls=1000, seed=104530),
        'pooled_H3_H5_H1_audit': relabel_control_test(pooled_pairs, n_controls=1000, seed=104540),
    }

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1045',
        'schema': 'resync-parity-digit-audit-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'n770_controls_json': sha256_file(CONTROLS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'calibrations': calibrations,
        'part_a_breakage': part_a,
        'part_b_four_way_overlap': part_b,
        'part_c_shift_parity': part_c,
        'part_d_base5_digits': part_d,
    }

    out_path = EXP_DIR / 'result.json'
    out_path.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'N1045 complete in {elapsed:.2f}s -> {out_path}')


if __name__ == '__main__':
    main()
