"""N1059: Calibration of relabeling-invariant bigram metrics (R2_uniq, MI2_uniq, Hcond_uniq)
for flat-IC 83-symbol homophonic inner layers, plus gated screen on data/corpus.json.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = {'E1': 99, 'W1': 103, 'E2': 118, 'W2': 102, 'E3': 137, 'W3': 124, 'E4': 119, 'W4': 120, 'E5': 114}
HEADERS = {'E1': 50, 'W1': 80, 'E2': 36, 'W2': 76, 'E3': 63, 'W3': 34, 'E4': 27, 'W4': 77, 'E5': 33}

ALPHA_27 = ' abcdefghijklmnopqrstuvwxyz'
ALPHA_37 = ' abcdefghijklmnopqrstuvwxyz0123456789'

# Proportional 83-homophone pool sizes over 27 English chars (sum = 83, flat unigram IC ~ 0.012!)
PROP_27_SIZES = {
    ' ': 14, 'e': 10, 't': 7, 'a': 6, 'o': 6, 'i': 5, 'n': 5, 's': 5, 'h': 4, 'r': 4,
    'd': 3, 'l': 3, 'u': 2, 'c': 1, 'm': 1, 'w': 1, 'f': 1, 'g': 1, 'y': 1, 'p': 1,
    'b': 1, 'v': 1, 'k': 0, 'j': 0, 'x': 0, 'q': 0, 'z': 0,
}
# Make every single char >= 1 (so 100% of 27 chars have >= 1 symbol, sum = 83!)
PROP_27_SIZES = {
    ' ': 13, 'e': 9, 't': 6, 'a': 6, 'o': 5, 'i': 5, 'n': 5, 's': 5, 'h': 4, 'r': 4,
    'd': 3, 'l': 2, 'u': 2, 'c': 1, 'm': 1, 'w': 1, 'f': 1, 'g': 1, 'y': 1, 'p': 1,
    'b': 1, 'v': 1, 'k': 1, 'j': 1, 'x': 1, 'q': 1, 'z': 1,
}
assert sum(PROP_27_SIZES.values()) == 83

WPOS_37_SIZES = {c: 2 for c in ALPHA_37}
WPOS_37_SIZES[' '] = 4
for _c in 'etaoins':
    WPOS_37_SIZES[_c] = 3
assert sum(WPOS_37_SIZES.values()) == 83

WORDS_27 = [
    'the', 'and', 'of', 'to', 'in', 'is', 'it', 'that', 'was', 'for', 'on', 'with',
    'as', 'at', 'by', 'this', 'from', 'or', 'are', 'not', 'be', 'have', 'one', 'all',
    'they', 'were', 'we', 'there', 'can', 'an', 'each', 'which', 'their', 'if', 'will',
    'more', 'when', 'time', 'only', 'into', 'over', 'such', 'after', 'first', 'would',
    'about', 'other', 'these', 'could', 'state', 'light', 'stone', 'water', 'north',
    'south', 'river', 'field', 'house', 'table', 'clock', 'wheel', 'glass', 'paper',
]
WORDS_37 = WORDS_27 + ['12', '45', '89', '03', '67']

# Exact unique prefix-tree start transition index per panel body (0-based in body = canonical - 1):
# Shared body prefixes in data/corpus.json:
#   E1: keep all [0..97) (0..96 transitions)
#   W1: shares E1[0:24) -> skip transitions starting at 0..22 (23 dups), keep from body idx 23 onward
#   E2: shares E1[0:24) -> skip 0..22 (23 dups), keep from 23
#   W2: shares E1[0:2) -> skip 0 (1 dup), keep from 1
#   E3: shares W2[0:5) -> skip 0..3 (4 dups), keep from 4
#   W3: shares W2[0:5) -> skip 0..3 (4 dups), keep from 4
#   E4: shares E3[0:9) -> skip 0..7 (8 dups), keep from 8
#   W4: shares E4[0:20) -> skip 0..18 (19 dups), keep from 19
#   E5: shares E4[0:20) -> skip 0..18 (19 dups), keep from 19
# Total skipped = 23+23+1+4+4+8+19+19 = 101 -> unique transitions = 1018 - 101 = 917!
UNIQ_START = {
    'E1': 0, 'W1': 23, 'E2': 23,
    'W2': 1, 'E3': 4, 'W3': 4,
    'E4': 8, 'W4': 19, 'E5': 19,
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_uniq_tree_on_corpus(corpus: dict[str, list[int]]) -> int:
    """Verify every skipped body transition is an exact duplicate of an earlier panel's transition."""
    seen_prefixes: set[tuple[int, ...]] = set()
    kept = 0
    for nm in NAMES:
        b = corpus[nm][1:]
        st = UNIQ_START[nm]
        for i in range(len(b) - 1):
            pref = tuple(b[:i + 2])
            if i < st:
                assert pref in seen_prefixes, f'Non-duplicate prefix skipped at {nm}[{i}]'
            else:
                kept += 1
            seen_prefixes.add(pref)
    return kept


def bigram_metrics_fast(dec_panels: dict[str, list[int]], mod: int = 83) -> tuple[int, float, float, float]:
    """Return (R2_uniq, MI2_uniq, Hcond_uniq, unigram_IC_all) on the 917 unique prefix-tree transitions."""
    bg: dict[int, int] = {}
    u1 = [0] * mod
    u2 = [0] * mod
    nb = 0
    for nm in NAMES:
        s = dec_panels[nm]
        st = UNIQ_START[nm]
        for i in range(st, len(s) - 1):
            a = s[i]
            b = s[i + 1]
            key = a * mod + b
            bg[key] = bg.get(key, 0) + 1
            u1[a] += 1
            u2[b] += 1
            nb += 1
    r2 = nb - len(bg)
    inv_nb = 1.0 / nb
    h_joint = 0.0
    for c in bg.values():
        p = c * inv_nb
        h_joint -= p * math.log2(p)
    h1 = 0.0
    h2 = 0.0
    for c in u1:
        if c:
            p = c * inv_nb
            h1 -= p * math.log2(p)
    for c in u2:
        if c:
            p = c * inv_nb
            h2 -= p * math.log2(p)
    h_cond = h_joint - h1
    mi2 = h1 + h2 - h_joint

    # Full unigram IC across all 1027 body cells
    uc = [0] * mod
    nt = 0
    for nm in NAMES:
        for v in dec_panels[nm]:
            uc[v] += 1
            nt += 1
    ic = sum(c * (c - 1) for c in uc if c > 1) / (nt * (nt - 1))
    return r2, mi2, h_cond, ic


def gen_homophonic_bodies(rng: random.Random, mode: str, mod: int = 83) -> dict[str, list[int]]:
    """Generate 9 flat-IC homophonic body streams (matching actual shared opening tree)."""
    if mode in ('H_PROP_RAND', 'H_PROP_RR'):
        alpha, wlist, psizes = ALPHA_27, WORDS_27, PROP_27_SIZES
    else:
        alpha, wlist, psizes = ALPHA_37, WORDS_37, WPOS_37_SIZES

    # If mod == 82 (for F3 stationary-spare), reduce space pool by 1 so sum = 82
    ps = dict(psizes)
    if mod == 82:
        ps[' '] -= 1
    assert sum(ps.values()) == mod

    syms = list(range(mod))
    rng.shuffle(syms)
    pools: dict[str, list[int]] = {}
    idx = 0
    for ch in alpha:
        sz = ps[ch]
        pools[ch] = syms[idx:idx + sz]
        idx += sz

    def make_prose(n: int) -> str:
        parts = []
        cur = 0
        while cur < n:
            w = rng.choice(wlist)
            if parts:
                parts.append(' ')
                cur += 1
            parts.append(w)
            cur += len(w)
        return ''.join(parts)[:n]

    # Build 9 English texts with the exact shared opening prefix tree
    texts = {nm: list(make_prose(LENGTHS[nm] - 1)) for nm in NAMES}
    c02 = list(make_prose(2))
    ga = c02 + list(make_prose(22))
    for nm in ('E1', 'W1', 'E2'):
        texts[nm][:24] = ga[:]
    gb = c02 + list(make_prose(3))
    for nm in ('W2', 'E3', 'W3', 'E4', 'W4', 'E5'):
        texts[nm][:5] = gb[:]
    gb2 = gb + list(make_prose(4))
    for nm in ('E3', 'E4', 'W4', 'E5'):
        texts[nm][:9] = gb2[:]
    gb3 = gb2 + list(make_prose(11))
    for nm in ('E4', 'W4', 'E5'):
        texts[nm][:20] = gb3[:]

    # Encode texts to flat-IC homophone symbols u_t (preserving shared opening exact equality!)
    bodies: dict[str, list[int]] = {}
    # For H_PROP_RAND, share random draws on the shared prefix tree so openings match literally!
    prefix_draw: dict[tuple[str, ...], int] = {}
    for nm in NAMES:
        txt = texts[nm]
        rr = {ch: 0 for ch in alpha}
        w_pos = 0
        prev_u = -1
        u_arr = []
        for t, ch in enumerate(txt):
            pl = pools[ch]
            if mode == 'H_PROP_RAND':
                key = tuple(txt[:t + 1])
                if key in prefix_draw:
                    u = prefix_draw[key]
                else:
                    cands = [v for v in pl if v != prev_u] or pl
                    u = rng.choice(cands)
                    prefix_draw[key] = u
            elif mode == 'H_PROP_RR':
                u = pl[rr[ch] % len(pl)]
                rr[ch] += 1
                if u == prev_u and len(pl) > 1:
                    u = pl[rr[ch] % len(pl)]
                    rr[ch] += 1
            else:  # H_WPOS_37
                i_sel = w_pos % len(pl)
                u = pl[i_sel]
                if u == prev_u and len(pl) > 1:
                    u = pl[(i_sel + 1) % len(pl)]
                w_pos = 0 if ch == ' ' else (w_pos + 1)
            u_arr.append(u)
            prev_u = u
        bodies[nm] = u_arr
    return bodies


# ---------------- Outer Family Evaluators (Full 917-edge Bigram Scan!) ----------------

def eval_f1a_bigram(corpus: dict[str, list[int]], true_key: tuple[int, int] | None = None) -> dict:
    """Exhaust all 82 * 84 = 6,888 F1A keys using fast R2_uniq, full-scoring top & true_key."""
    # Pre-extract bodies and headers
    hdrs = [corpus[nm][0] for nm in NAMES]
    bods = [corpus[nm][1:] for nm in NAMES]
    starts = [UNIQ_START[nm] for nm in NAMES]

    best_r2 = (-1, None)
    best_mi = (-1.0, None)
    best_hc = (99.0, None)
    true_stats = None
    r2_ge_true = 0
    mi_ge_true = 0
    hc_le_true = 0

    # First pass: compute exact R2_uniq for ALL 6,888 keys; keep all keys for exact rank if true_key given
    all_r2: list[tuple[int, int, int]] = []
    for a in range(1, 83):
        for mode in range(84):
            seen_bg = set()
            for pi in range(9):
                prev = hdrs[pi] if mode == 83 else mode
                st = starts[pi]
                seq = bods[pi]
                # Decode panel
                prev_p = prev
                for idx, c in enumerate(seq):
                    p = (c - a * prev_p) % 83
                    if idx > st:
                        seen_bg.add(prev_p * 83 + p)
                    prev_p = p
            r2 = 917 - len(seen_bg)
            all_r2.append((r2, a, mode))
            if r2 > best_r2[0]:
                best_r2 = (r2, (a, mode))

    # Compute exact MI2 & Hcond on top-30 by R2_uniq (+ true_key if provided)
    all_r2.sort(key=lambda x: -x[0])
    to_score = {(a, m) for _, a, m in all_r2[:30]}
    if true_key is not None:
        to_score.add(true_key)

    def dec_full(a: int, mode: int) -> dict[str, list[int]]:
        out = {}
        for pi, nm in enumerate(NAMES):
            prev_p = hdrs[pi] if mode == 83 else mode
            arr = []
            for c in bods[pi]:
                p = (c - a * prev_p) % 83
                arr.append(p)
                prev_p = p
            out[nm] = arr
        return out

    scored = {}
    for a, m in to_score:
        r2, mi2, hc, ic = bigram_metrics_fast(dec_full(a, m), 83)
        rec = {'a': a, 'p_init': 'hdr' if m == 83 else m, 'R2_uniq': r2, 'MI2_uniq': mi2, 'Hcond_uniq': hc, 'ic': ic}
        scored[(a, m)] = rec
        if mi2 > best_mi[0]:
            best_mi = (mi2, rec)
        if hc < best_hc[0]:
            best_hc = (hc, rec)

    res = {
        'total_keys': 6888,
        'best_R2': scored[best_r2[1]],
        'best_MI2_top30': best_mi[1],
        'best_Hcond_top30': best_hc[1],
        'second_best_R2': all_r2[1][0],
    }
    if true_key is not None:
        tr = scored[true_key]
        res['true_stats'] = tr
        res['true_R2_rank'] = 1 + sum(1 for r2, a, m in all_r2 if r2 > tr['R2_uniq'])
        res['true_R2_ties'] = sum(1 for r2, a, m in all_r2 if r2 == tr['R2_uniq'])
        res['max_wrong_R2'] = max(r2 for r2, a, m in all_r2 if (a, m) != true_key)
    return res


def eval_f2_bigram(corpus: dict[str, list[int]], true_key: tuple[int, int] | None = None) -> dict:
    """Exhaust all 83 * 83 = 6,889 2-element mod-83 RC4 keys using fast R2_uniq."""
    bods = [corpus[nm][1:] for nm in NAMES]
    starts = [UNIQ_START[nm] for nm in NAMES]
    base_S = list(range(83))

    all_r2: list[tuple[int, int, int]] = []
    best_r2 = (-1, None)
    for k0 in range(83):
        for k1 in range(83):
            S = base_S[:]
            j = 0
            for i in range(83):
                j = (j + S[i] + (k1 if (i & 1) else k0)) % 83
                S[i], S[j] = S[j], S[i]
            ks = [0] * 136
            i = j = 0
            for t in range(136):
                i = (i + 1) % 83
                j = (j + S[i]) % 83
                S[i], S[j] = S[j], S[i]
                ks[t] = S[(S[i] + S[j]) % 83]
            seen_bg = set()
            for pi in range(9):
                seq = bods[pi]
                st = starts[pi]
                prev_p = (seq[st] - ks[st]) % 83
                for idx in range(st + 1, len(seq)):
                    p = (seq[idx] - ks[idx]) % 83
                    seen_bg.add(prev_p * 83 + p)
                    prev_p = p
            r2 = 917 - len(seen_bg)
            all_r2.append((r2, k0, k1))
            if r2 > best_r2[0]:
                best_r2 = (r2, (k0, k1))

    all_r2.sort(key=lambda x: -x[0])
    to_score = {(k0, k1) for _, k0, k1 in all_r2[:30]}
    if true_key is not None:
        to_score.add(true_key)

    def dec_full(k0: int, k1: int) -> dict[str, list[int]]:
        S = base_S[:]
        j = 0
        for i in range(83):
            j = (j + S[i] + (k1 if (i & 1) else k0)) % 83
            S[i], S[j] = S[j], S[i]
        ks = []
        i = j = 0
        for _ in range(136):
            i = (i + 1) % 83
            j = (j + S[i]) % 83
            S[i], S[j] = S[j], S[i]
            ks.append(S[(S[i] + S[j]) % 83])
        return {nm: [(c - ks[t]) % 83 for t, c in enumerate(corpus[nm][1:])] for nm in NAMES}

    scored = {}
    best_mi = (-1.0, None)
    best_hc = (99.0, None)
    for k0, k1 in to_score:
        r2, mi2, hc, ic = bigram_metrics_fast(dec_full(k0, k1), 83)
        rec = {'k0': k0, 'k1': k1, 'R2_uniq': r2, 'MI2_uniq': mi2, 'Hcond_uniq': hc, 'ic': ic}
        scored[(k0, k1)] = rec
        if mi2 > best_mi[0]:
            best_mi = (mi2, rec)
        if hc < best_hc[0]:
            best_hc = (hc, rec)

    res = {
        'total_keys': 6889,
        'best_R2': scored[best_r2[1]],
        'best_MI2_top30': best_mi[1],
        'best_Hcond_top30': best_hc[1],
        'second_best_R2': all_r2[1][0],
    }
    if true_key is not None:
        tr = scored[true_key]
        res['true_stats'] = tr
        res['true_R2_rank'] = 1 + sum(1 for r2, a, b in all_r2 if r2 > tr['R2_uniq'])
        res['true_R2_ties'] = sum(1 for r2, a, b in all_r2 if r2 == tr['R2_uniq'])
        res['max_wrong_R2'] = max(r2 for r2, a, b in all_r2 if (a, b) != true_key)
    return res


def spare_token_trace(corpus: dict[str, list[int]], init_spare: int) -> list[list[int]] | None:
    non_spare = [v for v in range(83) if v != init_spare]
    init_tok = {v: idx for idx, v in enumerate(non_spare)}
    out = []
    for nm in NAMES:
        body = corpus[nm][1:]
        if body[0] == init_spare:
            return None
        lbl_tok = dict(init_tok)
        cur_sp = init_spare
        toks = []
        for c in body:
            tok = lbl_tok.get(c, -1)
            if tok == -1:
                return None
            toks.append(tok)
            lbl_tok[cur_sp] = tok
            lbl_tok[c] = -1
            cur_sp = c
        out.append(toks)
    return out


def eval_f3_bigram(corpus: dict[str, list[int]], true_key: tuple[int, int] | None = None) -> dict:
    """Exhaust all feasible H x 82 rotations (covering all 22M affine reserve orders!) using R2_uniq."""
    starts = [UNIQ_START[nm] for nm in NAMES]
    all_r2: list[tuple[int, int, int]] = []
    best_r2 = (-1, None)
    traces = {}

    for H in range(83):
        tr = spare_token_trace(corpus, H)
        if tr is None:
            continue
        traces[H] = tr
        for s in range(82):
            seen_bg = set()
            for pi in range(9):
                tseq = tr[pi]
                st = starts[pi]
                prev_p = (tseq[st] + s * st) % 82
                for idx in range(st + 1, len(tseq)):
                    p = (tseq[idx] + s * idx) % 82
                    seen_bg.add(prev_p * 82 + p)
                    prev_p = p
            r2 = 917 - len(seen_bg)
            all_r2.append((r2, H, s))
            if r2 > best_r2[0]:
                best_r2 = (r2, (H, s))

    all_r2.sort(key=lambda x: -x[0])
    to_score = {(H, s) for _, H, s in all_r2[:30]}
    if true_key is not None:
        to_score.add(true_key)

    def dec_full(H: int, s: int) -> dict[str, list[int]]:
        tr = traces[H]
        return {nm: [(tok + s * t) % 82 for t, tok in enumerate(tr[pi])] for pi, nm in enumerate(NAMES)}

    scored = {}
    best_mi = (-1.0, None)
    best_hc = (99.0, None)
    for H, s in to_score:
        r2, mi2, hc, ic = bigram_metrics_fast(dec_full(H, s), 82)
        rec = {'H': H, 's_norm': s, 'R2_uniq': r2, 'MI2_uniq': mi2, 'Hcond_uniq': hc, 'ic': ic}
        scored[(H, s)] = rec
        if mi2 > best_mi[0]:
            best_mi = (mi2, rec)
        if hc < best_hc[0]:
            best_hc = (hc, rec)

    res = {
        'quotient_pairs': len(all_r2),
        'equivalent_affine_keys': len(all_r2) * 40 * 82,
        'best_R2': scored[best_r2[1]],
        'best_MI2_top30': best_mi[1],
        'best_Hcond_top30': best_hc[1],
        'second_best_R2': all_r2[1][0],
    }
    if true_key is not None:
        tr = scored[true_key]
        res['true_stats'] = tr
        res['true_R2_rank'] = 1 + sum(1 for r2, H, s in all_r2 if r2 > tr['R2_uniq'])
        res['true_R2_ties'] = sum(1 for r2, H, s in all_r2 if r2 == tr['R2_uniq'])
        res['max_wrong_R2'] = max(r2 for r2, H, s in all_r2 if (H, s) != true_key)
    return res


def run_calibrations() -> dict:
    """9 planted flat-IC homophonic calibrations (3 inner layers x 3 outer families)."""
    modes = ('H_PROP_RAND', 'H_PROP_RR', 'H_WPOS_37')
    results = {}
    seed_i = 105900

    for mode in modes:
        # F1A
        rng = random.Random(seed_i); seed_i += 1
        u_bodies = gen_homophonic_bodies(rng, mode, 83)
        a_true, p_init_true = 23, 41
        ct_f1a = {}
        for nm in NAMES:
            prev = p_init_true
            arr = [HEADERS[nm]]
            for u in u_bodies[nm]:
                arr.append((u + a_true * prev) % 83)
                prev = u
            ct_f1a[nm] = arr
        ev1 = eval_f1a_bigram(ct_f1a, true_key=(a_true, p_init_true))
        results[f'{mode}_F1A'] = {
            'true_rank': ev1['true_R2_rank'], 'ties': ev1['true_R2_ties'],
            'true_R2': ev1['true_stats']['R2_uniq'], 'max_wrong_R2': ev1['max_wrong_R2'],
            'true_ic': ev1['true_stats']['ic'], 'true_MI2': ev1['true_stats']['MI2_uniq'],
            'pass_rank1': ev1['true_R2_rank'] == 1 and ev1['true_R2_ties'] == 1,
        }

        # F2 RC4
        rng = random.Random(seed_i); seed_i += 1
        u_bodies = gen_homophonic_bodies(rng, mode, 83)
        k0_t, k1_t = 19, 64
        S = list(range(83))
        j = 0
        for i in range(83):
            j = (j + S[i] + (k1_t if (i & 1) else k0_t)) % 83
            S[i], S[j] = S[j], S[i]
        ks = []
        i = j = 0
        for _ in range(136):
            i = (i + 1) % 83
            j = (j + S[i]) % 83
            S[i], S[j] = S[j], S[i]
            ks.append(S[(S[i] + S[j]) % 83])
        ct_f2 = {nm: [HEADERS[nm]] + [(u + ks[t]) % 83 for t, u in enumerate(u_bodies[nm])] for nm in NAMES}
        ev2 = eval_f2_bigram(ct_f2, true_key=(k0_t, k1_t))
        results[f'{mode}_F2'] = {
            'true_rank': ev2['true_R2_rank'], 'ties': ev2['true_R2_ties'],
            'true_R2': ev2['true_stats']['R2_uniq'], 'max_wrong_R2': ev2['max_wrong_R2'],
            'true_ic': ev2['true_stats']['ic'], 'true_MI2': ev2['true_stats']['MI2_uniq'],
            'pass_rank1': ev2['true_R2_rank'] == 1 and ev2['true_R2_ties'] == 1,
        }

        # F3 Stationary-spare + rotation (mod 82!)
        rng = random.Random(seed_i); seed_i += 1
        u_bodies = gen_homophonic_bodies(rng, mode, 82)
        H_true, s_true, a_res, b_res = 22, 31, 7, 11
        non_sp = [v for v in range(83) if v != H_true]
        init_res = [0] * 82
        for tok, lbl in enumerate(non_sp):
            init_res[(a_res * tok + b_res) % 82] = lbl
        ct_f3 = {}
        for nm in NAMES:
            arr_res = init_res[:]
            sp = H_true
            out = [HEADERS[nm]]
            for u in u_bodies[nm]:
                c = arr_res[u]
                out.append(c)
                arr_res[u], sp = sp, c
                arr_res = [arr_res[(idx - s_true) % 82] for idx in range(82)]
            ct_f3[nm] = out
        exp_s = (pow(a_res, -1, 82) * s_true) % 82
        ev3 = eval_f3_bigram(ct_f3, true_key=(H_true, exp_s))
        results[f'{mode}_F3'] = {
            'true_rank': ev3['true_R2_rank'], 'ties': ev3['true_R2_ties'],
            'true_R2': ev3['true_stats']['R2_uniq'], 'max_wrong_R2': ev3['max_wrong_R2'],
            'true_ic': ev3['true_stats']['ic'], 'true_MI2': ev3['true_stats']['MI2_uniq'],
            'pass_rank1': ev3['true_R2_rank'] == 1 and ev3['true_R2_ties'] == 1,
        }

    return results


def main() -> None:
    t0 = time.perf_counter()
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    uniq_edges = verify_uniq_tree_on_corpus(corpus)
    assert uniq_edges == 917

    cal = run_calibrations()

    # Check which outer families passed calibration on >= 1 flat-IC homophonic inner layer
    passed = {
        'F1A': any(cal[f'{m}_F1A']['pass_rank1'] for m in ('H_PROP_RAND', 'H_PROP_RR', 'H_WPOS_37')),
        'F2':  any(cal[f'{m}_F2']['pass_rank1'] for m in ('H_PROP_RAND', 'H_PROP_RR', 'H_WPOS_37')),
        'F3':  any(cal[f'{m}_F3']['pass_rank1'] for m in ('H_PROP_RAND', 'H_PROP_RR', 'H_WPOS_37')),
    }

    # Gated Part B target + 4 matched global-relabeling controls
    actual_res = {}
    ctrl_res = {'F1A': [], 'F2': [], 'F3': []}
    rng_c = random.Random(105950)
    ctrl_corpora = []
    for _ in range(4):
        perm = list(range(83))
        rng_c.shuffle(perm)
        ctrl_corpora.append({nm: [perm[v] for v in corpus[nm]] for nm in NAMES})

    if passed['F1A']:
        actual_res['F1A'] = eval_f1a_bigram(corpus)
        for cc in ctrl_corpora:
            ctrl_res['F1A'].append(eval_f1a_bigram(cc)['best_R2']['R2_uniq'])
    if passed['F2']:
        actual_res['F2'] = eval_f2_bigram(corpus)
        for cc in ctrl_corpora:
            ctrl_res['F2'].append(eval_f2_bigram(cc)['best_R2']['R2_uniq'])
    if passed['F3']:
        actual_res['F3'] = eval_f3_bigram(corpus)
        for cc in ctrl_corpora:
            ctrl_res['F3'].append(eval_f3_bigram(cc)['best_R2']['R2_uniq'])

    # Also record actual corpus's own raw R2_uniq, MI2_uniq, Hcond_uniq for baseline context
    raw_r2, raw_mi2, raw_hc, raw_ic = bigram_metrics_fast({nm: corpus[nm][1:] for nm in NAMES}, 83)

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1059',
        'schema': 'homophonic-bigram-gate-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'unique_prefix_tree_transitions': uniq_edges,
        'actual_raw_bigram_baseline': {'R2_uniq': raw_r2, 'MI2_uniq': raw_mi2, 'Hcond_uniq': raw_hc, 'ic': raw_ic},
        'part_a_calibration': cal,
        'calibration_passed_by_family': passed,
        'part_b_actual_gated': actual_res,
        'part_b_controls_4_max_R2': ctrl_res,
    }
    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'N1059 DONE in {elapsed:.2f}s')


if __name__ == '__main__':
    main()
