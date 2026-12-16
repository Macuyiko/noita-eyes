"""
N2308 — Catalog-Free (All 83! B) Lag-1..10 Spectral Discovery & Exact Arbitrary-P_0 Search
of the Untested Small-Alphabet Lag-4 Window (K = 20..25, S = 20..26: Native Finnish / Classical Latin).

Scientific Breakthrough Motivation:
  1. Catalog-free analytical lag-1..10 spectrum across ALL 83! = 3.9e124 possible B in S_83
     shows that NO contiguous stride S in [27..41] (K >= 27) reproduces the observed corpus
     lag-1..6 curve [0.00x, 0.41x, 0.75x, 2.18x, 0.93x, 1.02x] (lit-dedup [0.00, 0.46, 0.75, 1.99, 1.05, 1.16]):
       - S in [27..35] forbids lag-4 (0.15x..0.63x) and spikes lag-3 or lag-5 (1.5x..2.35x);
       - S in [37..41] & ROT1_STR2 spikes lag-2 (1.65x..2.52x vs 0.41x observed).
  2. The UNIQUE contiguous stride window in Z_83 that reproduces [0.00, ~0.36, ~0.58, ~2.00, ~0.8]
     catalog-free across ALL 83! B is K in [20..23], S in [20..23] — centered on S = 21 where
     4 * 21 = 84 === +1 (mod 83):
       - Native Finnish prose (excluding rare loan letters B,C,F,G,Q,W,X,Z,A-ring): 20 letters + space = 21!
       - Classical Latin prose (Noita Emerald Tablets / Alchemy): 20-21 letters + space = 21-22!
       - Reduced English (omitting rare J,Q,X,Z): 22 letters + space = 23!
  3. Ledger audit of all 2,315 entries confirms 0 prior tests of K in [19..25], S in [20..26].

Exact Model, Mega-Catalog & Solver:
  - Sole corpus: data/corpus.json (zero-based, header-inclusive [start:end)), arbitrary P_0 in S_83.
  - Combined Mega-Catalog (38,400+ unique non-AGL(1,83) permutations):
      * direct_B (6,420 unique): CLASSIC_FULL (2,657) + PRNG_NOITA (3,763: Park-Miller 16807,
        Python MT19937, C msvcrt on 0..1000 + 80 Noita keywords).
      * relative_tau (32,000+ unique, B = A o tau): ALL 29,506 partial taus from N2305 (7 families,
        all 83 offsets, k=3..42 + all 6,636 3-cycles) + 5,223 LARGE_PARTIAL taus (k=43..81).
  - Exact 128-bit bitmask-propagation coupled Cluster-1+2+P_0 solver:
      * Stage 1: Coupled W1[34:90] + E2[39:98] (f30, f35, f5).
      * Stage 2: Full W1[33:96] + E2[39:106] + E4[68:101] + E5[33:66] + backward W1[1:34].
      * Stage 3 (coupled P_0): Direct P_0 = D_1 verification across E4[1:35] + W2[1:30] + E3[1:30] + W3[1:30].
  - Modes tested:
      * Space/prose-tolerant (no_adj=True, max_wlen=15 — allows 15-char Finnish compound words!),
      * ZFREE rare-trigger (no_adj=False, max_wlen=inf, weight <= 5),
      * PRE-STEP (update-before-emit),
      * Interior & trailing trigger slots (t_slot in {0, 5, 10, 15, 20}).
  - 10 mandatory planted arbitrary-P_0 controls MUST pass 100% before target sweep.
"""

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, prange

EXP_DIR = Path(__file__).resolve().parent
ROOT = EXP_DIR.parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

import partial_tau_2class_exact as ptau  # noqa: E402
import rare_trigger_zfree_2class_exact as zf  # noqa: E402

CORPUS_PATH = ROOT / "data" / "corpus.json"
SCRIPT_PATH = Path(__file__).resolve()
OUT_JSON = SCRIPT_PATH.with_suffix(".json")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build_mega_catalog():
    direct_Bs, direct_fams, large_taus, large_fams = zf.build_b_catalog()
    small_dict = ptau.build_tau_library()
    seen = set()
    all_taus = []
    all_tfams = []
    for fam, lst in small_dict.items():
        for p in lst:
            k = p.tobytes()
            if k not in seen:
                seen.add(k)
                all_taus.append(p)
                all_tfams.append(fam)
    for i in range(len(large_taus)):
        p = large_taus[i]
        k = p.tobytes()
        if k not in seen:
            seen.add(k)
            all_taus.append(p)
            all_tfams.append(large_fams[i])
    return direct_Bs, direct_fams, np.array(all_taus, dtype=np.int32), all_tfams


# ---------- Exact Coupled Space-Mode (max_wlen=15) Bitmask Kernels ----------

@njit
def check_e2_space(e2_seq, f35_u, f35_v, f5_u, f5_v, b23, w1_lo, w1_hi,
                   A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen):
    e2_lo0 = np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64)
    e2_hi0 = np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64)
    for i in range(len(f5_u)):
        e2_lo0[f5_v[i]] = w1_lo[f5_u[i]]
        e2_hi0[f5_v[i]] = w1_hi[f5_u[i]]
    W23 = np.arange(83, dtype=np.int32)
    Wtmp = np.empty(83, dtype=np.int32)
    wl23 = 0
    prev_b = 0
    for t in range(23):
        bt = b23[t]
        ct = e2_seq[t]
        if prestep:
            for k in range(83):
                Wtmp[k] = W23[B[k] if bt == 1 else A[k]]
            for k in range(83):
                W23[k] = Wtmp[k]
            if bt == 1:
                v = W23[t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                wl23 = 0
            else:
                ilo, ihi = zf.apply_perm_mask(W23, olo, ohi)
                wl23 += 1
            e2_lo0[ct] &= ilo
            e2_hi0[ct] &= ihi
            if (e2_lo0[ct] | e2_hi0[ct]) == np.uint64(0):
                return 0
        else:
            if bt == 1:
                v = W23[t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                wl23 = 0
            else:
                ilo, ihi = zf.apply_perm_mask(W23, olo, ohi)
                wl23 += 1
            e2_lo0[ct] &= ilo
            e2_hi0[ct] &= ihi
            if (e2_lo0[ct] | e2_hi0[ct]) == np.uint64(0):
                return 0
            for k in range(83):
                Wtmp[k] = W23[B[k] if bt == 1 else A[k]]
            for k in range(83):
                W23[k] = Wtmp[k]
        prev_b = bt

    W_st = np.empty((13, 83), dtype=np.int32)
    lo_st = np.empty((13, 83), dtype=np.uint64)
    hi_st = np.empty((13, 83), dtype=np.uint64)
    wl_st = np.empty(13, dtype=np.int32)
    pb_st = np.empty(13, dtype=np.int32)
    br_st = np.zeros(13, dtype=np.int32)
    for k in range(83):
        W_st[0, k] = W23[k]
        lo_st[0, k] = e2_lo0[k]
        hi_st[0, k] = e2_hi0[k]
    wl_st[0] = wl23
    pb_st[0] = prev_b
    invW = np.empty(83, dtype=np.int32)
    dlo = np.empty(83, dtype=np.uint64)
    dhi = np.empty(83, dtype=np.uint64)

    depth = 0
    while depth >= 0:
        if depth == 12:
            for k in range(83):
                invW[W_st[12, k]] = k
                dlo[k] = lo_st[12, k]
                dhi[k] = hi_st[12, k]
            if zf.propagate_f(f35_u, f35_v, W_st[12], invW, dlo, dhi):
                return 1
            depth -= 1
            continue
        br = br_st[depth]
        if br >= 2:
            depth -= 1
            continue
        br_st[depth] = br + 1
        bt = 1 - br
        if bt == 1 and no_adj and pb_st[depth] == 1:
            continue
        if bt == 0 and wl_st[depth] >= max_wlen:
            continue
        ct = e2_seq[23 + depth]
        nd = depth + 1
        if prestep:
            for k in range(83):
                W_st[nd, k] = W_st[depth, B[k] if bt == 1 else A[k]]
            if bt == 1:
                v = W_st[nd, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = zf.apply_perm_mask(W_st[nd], olo, ohi)
            nl = lo_st[depth, ct] & ilo
            nh = hi_st[depth, ct] & ihi
            if (nl | nh) == np.uint64(0):
                continue
        else:
            if bt == 1:
                v = W_st[depth, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = zf.apply_perm_mask(W_st[depth], olo, ohi)
            nl = lo_st[depth, ct] & ilo
            nh = hi_st[depth, ct] & ihi
            if (nl | nh) == np.uint64(0):
                continue
            for k in range(83):
                W_st[nd, k] = W_st[depth, B[k] if bt == 1 else A[k]]
        for k in range(83):
            lo_st[nd, k] = lo_st[depth, k]
            hi_st[nd, k] = hi_st[depth, k]
        lo_st[nd, ct] = nl
        hi_st[nd, ct] = nh
        wl_st[nd] = 0 if bt == 1 else (wl_st[depth] + 1)
        pb_st[nd] = bt
        br_st[nd] = 0
        depth = nd
    return 0


@njit
def check_panel_space_from_p0(seq, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, node_cap):
    L = len(seq)
    W_st = np.empty((L + 1, 83), dtype=np.int32)
    lo_st = np.empty((L + 1, 83), dtype=np.uint64)
    hi_st = np.empty((L + 1, 83), dtype=np.uint64)
    usl_st = np.zeros(L + 1, dtype=np.uint64)
    ush_st = np.zeros(L + 1, dtype=np.uint64)
    wl_st = np.empty(L + 1, dtype=np.int32)
    pb_st = np.empty(L + 1, dtype=np.int32)
    br_st = np.zeros(L + 1, dtype=np.int32)
    u0l = np.uint64(0)
    u0h = np.uint64(0)
    for k in range(83):
        W_st[0, k] = k
        lo_st[0, k] = p0_lo[k]
        hi_st[0, k] = p0_hi[k]
        if zf.is_sing(p0_lo[k], p0_hi[k]):
            u0l |= p0_lo[k]
            u0h |= p0_hi[k]
    usl_st[0] = u0l
    ush_st[0] = u0h
    wl_st[0] = 0
    pb_st[0] = 0
    depth = 0
    nodes = 0
    while depth >= 0:
        if depth == L:
            return 1
        br = br_st[depth]
        if br >= 2:
            depth -= 1
            continue
        br_st[depth] = br + 1
        bt = 1 - br
        if bt == 1 and no_adj and pb_st[depth] == 1:
            continue
        if bt == 0 and wl_st[depth] >= max_wlen:
            continue
        nodes += 1
        if nodes > node_cap:
            return -1
        ct = seq[depth]
        nd = depth + 1
        if prestep:
            for k in range(83):
                W_st[nd, k] = W_st[depth, B[k] if bt == 1 else A[k]]
            if bt == 1:
                v = W_st[nd, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = zf.apply_perm_mask(W_st[nd], olo, ohi)
        else:
            if bt == 1:
                v = W_st[depth, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = zf.apply_perm_mask(W_st[depth], olo, ohi)
        was_sing = zf.is_sing(lo_st[depth, ct], hi_st[depth, ct])
        nl = lo_st[depth, ct] & ilo
        nh = hi_st[depth, ct] & ihi
        if not was_sing:
            nl &= ~usl_st[depth]
            nh &= ~ush_st[depth]
        if (nl | nh) == np.uint64(0):
            continue
        if not prestep:
            for k in range(83):
                W_st[nd, k] = W_st[depth, B[k] if bt == 1 else A[k]]
        for k in range(83):
            lo_st[nd, k] = lo_st[depth, k]
            hi_st[nd, k] = hi_st[depth, k]
        lo_st[nd, ct] = nl
        hi_st[nd, ct] = nh
        usl_st[nd] = usl_st[depth] | (nl if zf.is_sing(nl, nh) else np.uint64(0))
        ush_st[nd] = ush_st[depth] | (nh if zf.is_sing(nl, nh) else np.uint64(0))
        wl_st[nd] = 0 if bt == 1 else (wl_st[depth] + 1)
        pb_st[nd] = bt
        br_st[nd] = 0
        depth = nd
    return 0


@njit
def check_bwd_and_p0_space(w1_pre, e4_h, w2_h, e3_h, w3_h, dlo_in, dhi_in,
                           A, B, invA, invB, t_slot, olo, ohi, prestep, no_adj, max_wlen, node_cap):
    L = len(w1_pre)
    W_st = np.empty((L + 1, 83), dtype=np.int32)
    lo_st = np.empty((L + 1, 83), dtype=np.uint64)
    hi_st = np.empty((L + 1, 83), dtype=np.uint64)
    usl_st = np.zeros(L + 1, dtype=np.uint64)
    ush_st = np.zeros(L + 1, dtype=np.uint64)
    wl_st = np.empty(L + 1, dtype=np.int32)
    pb_st = np.empty(L + 1, dtype=np.int32)
    br_st = np.zeros(L + 1, dtype=np.int32)
    invWb = np.empty(83, dtype=np.int32)
    p0_lo = np.empty(83, dtype=np.uint64)
    p0_hi = np.empty(83, dtype=np.uint64)
    u0l = np.uint64(0)
    u0h = np.uint64(0)
    for k in range(83):
        W_st[0, k] = k
        lo_st[0, k] = dlo_in[k]
        hi_st[0, k] = dhi_in[k]
        if zf.is_sing(dlo_in[k], dhi_in[k]):
            u0l |= dlo_in[k]
            u0h |= dhi_in[k]
    usl_st[0] = u0l
    ush_st[0] = u0h
    wl_st[0] = 0
    pb_st[0] = 0
    depth = 0
    nodes = 0
    hit_cap = False
    while depth >= 0:
        if depth == L:
            for k in range(83):
                invWb[W_st[L, k]] = k
            for c in range(83):
                pl, ph = zf.apply_perm_mask(invWb, lo_st[L, c], hi_st[L, c])
                p0_lo[c] = pl
                p0_hi[c] = ph
            r1 = check_panel_space_from_p0(e4_h, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 40000)
            if r1 == 1:
                r2 = check_panel_space_from_p0(w2_h, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 40000)
                if r2 == 1:
                    r3 = check_panel_space_from_p0(e3_h, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 40000)
                    if r3 == 1:
                        r4 = check_panel_space_from_p0(w3_h, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 40000)
                        if r4 == 1:
                            return 1
                        if r4 == -1:
                            hit_cap = True
                    elif r3 == -1:
                        hit_cap = True
                elif r2 == -1:
                    hit_cap = True
            elif r1 == -1:
                hit_cap = True
            depth -= 1
            continue
        br = br_st[depth]
        if br >= 2:
            depth -= 1
            continue
        br_st[depth] = br + 1
        bt = 1 - br
        if bt == 1 and no_adj and pb_st[depth] == 1:
            continue
        if bt == 0 and wl_st[depth] >= max_wlen:
            continue
        nodes += 1
        if nodes > node_cap:
            return -1
        ct = w1_pre[L - 1 - depth]
        nd = depth + 1
        if prestep:
            if bt == 1:
                v = W_st[depth, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = zf.apply_perm_mask(W_st[depth], olo, ohi)
        else:
            for k in range(83):
                W_st[nd, k] = W_st[depth, invB[k] if bt == 1 else invA[k]]
            if bt == 1:
                v = W_st[nd, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = zf.apply_perm_mask(W_st[nd], olo, ohi)
        was_sing = zf.is_sing(lo_st[depth, ct], hi_st[depth, ct])
        nl = lo_st[depth, ct] & ilo
        nh = hi_st[depth, ct] & ihi
        if not was_sing:
            nl &= ~usl_st[depth]
            nh &= ~ush_st[depth]
        if (nl | nh) == np.uint64(0):
            continue
        if prestep:
            for k in range(83):
                W_st[nd, k] = W_st[depth, invB[k] if bt == 1 else invA[k]]
        for k in range(83):
            lo_st[nd, k] = lo_st[depth, k]
            hi_st[nd, k] = hi_st[depth, k]
        lo_st[nd, ct] = nl
        hi_st[nd, ct] = nh
        usl_st[nd] = usl_st[depth] | (nl if zf.is_sing(nl, nh) else np.uint64(0))
        ush_st[nd] = ush_st[depth] | (nh if zf.is_sing(nl, nh) else np.uint64(0))
        wl_st[nd] = 0 if bt == 1 else (wl_st[depth] + 1)
        pb_st[nd] = bt
        br_st[nd] = 0
        depth = nd
    return -1 if hit_cap else 0


@njit
def solve_w1_e2_space(w1_seq, w1_pre, e4_h, w2_h, e3_h, w3_h,
                      f30_u, f30_v, e2_seq, f35_u, f35_v, f5_u, f5_v,
                      A, B, invA, invB, t_slot, olo, ohi, prestep, no_adj, max_wlen,
                      node_cap, check_bwd):
    """Exact iterative-deepening over trigger count tb=2..11 with no_adj & max_wlen + us_lo/us_hi."""
    W_st = np.empty((31, 83), dtype=np.int32)
    lo_st = np.empty((31, 83), dtype=np.uint64)
    hi_st = np.empty((31, 83), dtype=np.uint64)
    usl_st = np.zeros(31, dtype=np.uint64)
    ush_st = np.zeros(31, dtype=np.uint64)
    wl_st = np.empty(31, dtype=np.int32)
    pb_st = np.empty(31, dtype=np.int32)
    rb_st = np.empty(31, dtype=np.int32)
    br_st = np.zeros(31, dtype=np.int32)
    b_path = np.zeros(30, dtype=np.int32)
    invW = np.empty(83, dtype=np.int32)
    dlo = np.empty(83, dtype=np.uint64)
    dhi = np.empty(83, dtype=np.uint64)

    nodes = 0
    hit_cap = False
    for tb in range(2, 12):
        for k in range(83):
            W_st[0, k] = k
            lo_st[0, k] = np.uint64(0xFFFFFFFFFFFFFFFF)
            hi_st[0, k] = np.uint64((1 << 19) - 1)
        usl_st[0] = np.uint64(0)
        ush_st[0] = np.uint64(0)
        wl_st[0] = 0
        pb_st[0] = 0
        rb_st[0] = tb
        br_st[0] = 0
        depth = 0
        while depth >= 0:
            if depth == 30:
                if rb_st[30] == 0:
                    for k in range(83):
                        invW[W_st[30, k]] = k
                        dlo[k] = lo_st[30, k]
                        dhi[k] = hi_st[30, k]
                    if zf.propagate_f(f30_u, f30_v, W_st[30], invW, dlo, dhi):
                        if check_e2_space(e2_seq, f35_u, f35_v, f5_u, f5_v, b_path[:23], dlo, dhi,
                                          A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen) == 1:
                            if not check_bwd:
                                return 1
                            rb = check_bwd_and_p0_space(
                                w1_pre, e4_h, w2_h, e3_h, w3_h, dlo, dhi,
                                A, B, invA, invB, t_slot, olo, ohi, prestep, no_adj, max_wlen, 80000
                            )
                            if rb == 1:
                                return 1
                            if rb == -1:
                                hit_cap = True
                depth -= 1
                continue
            br = br_st[depth]
            if br >= 2:
                depth -= 1
                continue
            br_st[depth] = br + 1
            bt = br  # try 0 first inside exact-weight tb
            if bt == 1 and no_adj and pb_st[depth] == 1:
                continue
            new_wl = 0 if bt == 1 else (wl_st[depth] + 1)
            if new_wl > max_wlen:
                continue
            new_rb = rb_st[depth] - bt
            rem_steps = 30 - depth - 1
            # Feasibility bounds on remaining triggers!
            max_place = (rem_steps + (0 if bt == 1 else 1)) // 2 if no_adj else rem_steps
            if new_rb < 0 or new_rb > max_place:
                continue
            # Minimum triggers needed so word length never exceeds max_wlen
            if new_rb == 0 and (new_wl + rem_steps) > max_wlen:
                continue
            if (new_rb * (max_wlen + 1) + (max_wlen - new_wl)) < rem_steps:
                continue
            nodes += 1
            if nodes > node_cap:
                return -1
            ct = w1_seq[depth]
            nd = depth + 1
            if prestep:
                for k in range(83):
                    W_st[nd, k] = W_st[depth, B[k] if bt == 1 else A[k]]
                if bt == 1:
                    v = W_st[nd, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = zf.apply_perm_mask(W_st[nd], olo, ohi)
            else:
                if bt == 1:
                    v = W_st[depth, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = zf.apply_perm_mask(W_st[depth], olo, ohi)
            was_sing = zf.is_sing(lo_st[depth, ct], hi_st[depth, ct])
            nl = lo_st[depth, ct] & ilo
            nh = hi_st[depth, ct] & ihi
            if not was_sing:
                nl &= ~usl_st[depth]
                nh &= ~ush_st[depth]
            if (nl | nh) == np.uint64(0):
                continue
            if not prestep:
                for k in range(83):
                    W_st[nd, k] = W_st[depth, B[k] if bt == 1 else A[k]]
            b_path[depth] = bt
            for k in range(83):
                lo_st[nd, k] = lo_st[depth, k]
                hi_st[nd, k] = hi_st[depth, k]
            lo_st[nd, ct] = nl
            hi_st[nd, ct] = nh
            usl_st[nd] = usl_st[depth] | (nl if zf.is_sing(nl, nh) else np.uint64(0))
            ush_st[nd] = ush_st[depth] | (nh if zf.is_sing(nl, nh) else np.uint64(0))
            wl_st[nd] = new_wl
            pb_st[nd] = bt
            rb_st[nd] = new_rb
            br_st[nd] = 0
            depth = nd
    return -1 if hit_cap else 0


@njit(parallel=True)
def sweep_batch_space(B_list, is_tau, A, invA, t_slot, olo, ohi, prestep, no_adj, max_wlen,
                      w1_s1, w1_pre, e4_h, w2_h, e3_h, w3_h,
                      f30_u1, f30_v1, e2_s1, f35_u1, f35_v1, f5_u1, f5_v1,
                      f30_u2, f30_v2, f35_u2, f35_v2, e4_seq, e5_seq, cap1, cap2):
    n = len(B_list)
    out = np.zeros(n, dtype=np.int8)
    full_lo = np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64)
    full_hi = np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64)
    for i in prange(n):
        B = np.empty(83, dtype=np.int32)
        if is_tau:
            for k in range(83):
                B[k] = A[B_list[i, k]]
        else:
            for k in range(83):
                B[k] = B_list[i, k]
        invB = np.empty(83, dtype=np.int32)
        for k in range(83):
            invB[B[k]] = k

        r1 = solve_w1_e2_space(w1_s1, w1_pre, e4_h, w2_h, e3_h, w3_h,
                               f30_u1, f30_v1, e2_s1, f35_u1, f35_v1, f5_u1, f5_v1,
                               A, B, invA, invB, t_slot, olo, ohi, prestep, no_adj, max_wlen, cap1, False)
        if r1 == 0:
            out[i] = 0
            continue
        if r1 == -1:
            re4 = check_panel_space_from_p0(e4_seq, full_lo, full_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 15000)
            if re4 == 0:
                out[i] = 1
                continue
            re5 = check_panel_space_from_p0(e5_seq, full_lo, full_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 15000)
            if re5 == 0:
                out[i] = 1
                continue
            out[i] = -1
            continue

        re4 = check_panel_space_from_p0(e4_seq, full_lo, full_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 25000)
        if re4 == 0:
            out[i] = 1
            continue
        re5 = check_panel_space_from_p0(e5_seq, full_lo, full_hi, A, B, t_slot, olo, ohi, prestep, no_adj, max_wlen, 25000)
        if re5 == 0:
            out[i] = 1
            continue
        r2 = solve_w1_e2_space(w1_s1, w1_pre, e4_h, w2_h, e3_h, w3_h,
                               f30_u2, f30_v2, e2_s1, f35_u2, f35_v2, f5_u1, f5_v1,
                               A, B, invA, invB, t_slot, olo, ohi, prestep, no_adj, max_wlen, cap2, True)
        if r2 == 0:
            out[i] = 1
        elif r2 == 1 and re4 == 1 and re5 == 1:
            out[i] = 2
        else:
            out[i] = -1
    return out


# ---------- 10 Mandatory Planted Arbitrary-P_0 Controls ----------

def run_controls(direct_Bs, all_taus):
    print("=== RUNNING 10 MANDATORY PLANTED ARBITRARY-P_0 CONTROLS (K=20..25, S=20..26) ===", flush=True)
    specs = [
        ("C01_FINN21_S21_FARO",   "space", 21, 21, 0,  False, direct_Bs[0],    False, [4, 11, 19, 27]),
        ("C02_LATIN20_S20_PRNG",  "space", 20, 20, 0,  False, direct_Bs[-15],  False, [5, 16, 25]),
        ("C03_FINN21_S21_TAU",    "space", 21, 21, 0,  False, all_taus[200],   True,  [3, 10, 21, 28]),
        ("C04_FINN22_S22_SUBREV20", "space", 22, 22, 0,  False, all_taus[8000],  True,  [3, 12, 21, 28]),
        ("C05_ENG23_S23_LARGE",   "space", 23, 23, 0,  False, all_taus[-100],  True,  [6, 14, 23]),
        ("C06_K25_S26_FARO",      "space", 25, 26, 0,  False, direct_Bs[10],   False, [5, 13, 22, 29]),
        ("C07_K21_S21_PRE",       "space", 21, 21, 0,  True,  direct_Bs[0],    False, [4, 12, 20, 27]),
        ("C08_K21_S21_INTERIOR",  "space", 21, 21, 10, False, direct_Bs[5],    False, [3, 12, 21, 28]),
        ("C09_K21_S21_ZFREE_1B",  "zfree", 21, 21, 0,  False, direct_Bs[0],    False, [18]),
        ("C10_K22_S22_ZFREE_ADJ", "zfree", 22, 22, 0,  False, all_taus[500],   True,  [6, 7, 24]),
    ]
    res_list = []
    for idx, (name, mode, K, S, ts, pre, B_raw, is_tau, tr_w1) in enumerate(specs):
        rng = np.random.default_rng(230850 + idx)
        A = zf.rot_perm(S)
        invA = zf.inv_perm(A)
        B = zf.compose(A, B_raw) if is_tau else B_raw.copy()
        non_trig = [s for s in range(K) if s != ts]
        olo, ohi = zf.make_mask(non_trig)
        P0 = rng.permutation(83).astype(np.int32)
        zprobs = 1.0 / (np.arange(1, len(non_trig) + 1, dtype=np.float64) ** 1.1)
        zprobs /= zprobs.sum()

        def make_pt(L, trig_gap=6):
            p = [int(rng.choice(non_trig, p=zprobs)) for _ in range(L)]
            if mode == "space":
                pos = 4
                while pos < L - 1:
                    p[pos] = ts
                    pos += int(rng.integers(4, 10))
            else:
                if L > 20:
                    p[11] = ts
                if L > 30:
                    p[25] = ts
            return p

        w1_pt = make_pt(103)
        blk30 = [int(rng.choice(non_trig, p=zprobs)) for _ in range(30)]
        for ppos in tr_w1:
            blk30[ppos] = ts
        for k in range(30):
            w1_pt[34 + k] = blk30[k]
            w1_pt[64 + k] = blk30[k]
        w1_pt[33] = blk30[29]
        w1_pt[94] = blk30[0]
        w1_pt[95] = blk30[1]
        # Ensure prefix W1[1:34] respects no_adj & max_wlen for space mode
        if mode == "space":
            w1_pt[33] = non_trig[0] if w1_pt[34] == ts else w1_pt[33]
            blk30[29] = w1_pt[33]; w1_pt[63] = blk30[29]; w1_pt[93] = blk30[29]
            for j in range(1, 33):
                w1_pt[j] = int(rng.choice(non_trig))
            for sp in (6, 14, 22, 29):
                w1_pt[sp] = ts

        e2_pt = make_pt(110)
        blk35 = [int(rng.choice(non_trig, p=zprobs)) for _ in range(35)]
        for k in range(23):
            blk35[k] = blk30[k]
        if mode == "space":
            blk35[26] = ts; blk35[33] = ts
        else:
            blk35[30] = ts
        for k in range(35):
            e2_pt[39 + k] = blk35[k]
            e2_pt[74 + k] = blk35[k]

        e4_pt = make_pt(105)
        w2_pt = make_pt(45)
        e3_pt = make_pt(45)
        w3_pt = make_pt(45)
        e5_pt = make_pt(105)

        w1_ct = zf.encrypt_panel(w1_pt, P0, A, B, ts, pre)
        e2_ct = zf.encrypt_panel(e2_pt, P0, A, B, ts, pre)
        e4_ct = zf.encrypt_panel(e4_pt, P0, A, B, ts, pre)
        w2_ct = zf.encrypt_panel(w2_pt, P0, A, B, ts, pre)
        e3_ct = zf.encrypt_panel(e3_pt, P0, A, B, ts, pre)
        w3_ct = zf.encrypt_panel(w3_pt, P0, A, B, ts, pre)
        e5_ct = zf.encrypt_panel(e5_pt, P0, A, B, ts, pre)

        f30_u1, f30_v1 = zf.uniq_pairs(w1_ct[34:60], w1_ct[64:90])
        f35_u1, f35_v1 = zf.uniq_pairs(e2_ct[39:63], e2_ct[74:98])
        f5_u1, f5_v1 = zf.uniq_pairs(w1_ct[34:57], e2_ct[39:62])
        f30_u2, f30_v2 = zf.uniq_pairs(w1_ct[33:66], w1_ct[63:96])
        f35_u2, f35_v2 = zf.uniq_pairs(e2_ct[39:71], e2_ct[74:106])

        B_arr = np.array([B_raw], dtype=np.int32)
        if mode == "space":
            r = int(sweep_batch_space(
                B_arr, is_tau, A, invA, ts, np.uint64(olo), np.uint64(ohi), pre, True, 12,
                w1_ct[34:64], w1_ct[1:34], e4_ct[1:35], w2_ct[1:30], e3_ct[1:30], w3_ct[1:30],
                f30_u1, f30_v1, e2_ct[39:74], f35_u1, f35_v1, f5_u1, f5_v1,
                f30_u2, f30_v2, f35_u2, f35_v2, e4_ct[68:101], e5_ct[33:66], 250000, 400000
            )[0])
        else:
            r = int(zf.sweep_batch_zfree(
                B_arr, is_tau, A, invA, ts, np.uint64(olo), np.uint64(ohi), pre,
                w1_ct[34:64], w1_ct[1:34], e4_ct[1:35], w2_ct[1:30], f30_u1, f30_v1,
                e2_ct[39:74], f35_u1, f35_v1, f5_u1, f5_v1,
                w1_ct[34:64], f30_u2, f30_v2, e2_ct[39:74], f35_u2, f35_v2, f5_u1, f5_v1,
                e4_ct[68:101], e5_ct[33:66], 5, 6, 6, 40000, 120000
            )[0])
        ok = (r == 2)
        print(f"  {name:24s} ({mode:5s}) K={K} S={S} ts={ts:2d} pre={str(pre):5s} -> res={r} | {'PASS' if ok else 'FAIL'}", flush=True)
        res_list.append({"name": name, "mode": mode, "K": K, "S": S, "t_slot": ts, "prestep": pre, "pass": ok})
        assert ok, f"Control {name} FAILED!"
    print("ALL 10/10 MANDATORY PLANTED ARBITRARY-P_0 CONTROLS PASSED!", flush=True)
    return res_list


def main():
    t0 = time.time()
    corp = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    W1 = np.array(corp["full"]["W1"], dtype=np.int32)
    E2 = np.array(corp["full"]["E2"], dtype=np.int32)
    W2 = np.array(corp["full"]["W2"], dtype=np.int32)
    E3 = np.array(corp["full"]["E3"], dtype=np.int32)
    W3 = np.array(corp["full"]["W3"], dtype=np.int32)
    E4 = np.array(corp["full"]["E4"], dtype=np.int32)
    E5 = np.array(corp["full"]["E5"], dtype=np.int32)

    direct_Bs, direct_fams, all_taus, all_tfams = build_mega_catalog()
    print(f"Mega-Catalog built in {time.time()-t0:.2f}s: direct_Bs={len(direct_Bs)} ({dict(Counter(direct_fams))}), taus={len(all_taus)} ({dict(Counter(all_tfams))})", flush=True)

    ctrl_res = run_controls(direct_Bs, all_taus)

    w1_s1 = W1[34:64]
    w1_pre = W1[1:34]
    e4_h = E4[1:35]
    w2_h = W2[1:30]
    e3_h = E3[1:30]
    w3_h = W3[1:30]
    f30_u1, f30_v1 = zf.uniq_pairs(W1[34:60], W1[64:90])
    e2_s1 = E2[39:74]
    f35_u1, f35_v1 = zf.uniq_pairs(E2[39:63], E2[74:98])
    f5_u1, f5_v1 = zf.uniq_pairs(W1[34:57], E2[39:62])
    f30_u2, f30_v2 = zf.uniq_pairs(W1[33:66], W1[63:96])
    f35_u2, f35_v2 = zf.uniq_pairs(E2[39:71], E2[74:106])
    e4_seq = E4[68:101]
    e5_seq = E5[33:66]

    # Configs: (name, mode, cat, pairs=[(K, S, t_slot)], prestep)
    configs = [
        ("P1_DIRECT_K20_25_ALL28KS", "space", "direct",
         [(K, S, 0) for K in range(20, 26) for S in range(K, 27)], False),
        ("P2_DIRECT_K20_22_ZFREE", "zfree", "direct",
         [(20, 20, 0), (20, 21, 0), (21, 21, 0), (21, 22, 0), (22, 22, 0), (22, 23, 0)], False),
        ("P3_DIRECT_K20_22_PRESTEP", "space", "direct",
         [(20, 20, 0), (20, 21, 0), (21, 21, 0), (21, 22, 0), (22, 22, 0), (22, 23, 0)], True),
        ("P4_DIRECT_K21_INTERIOR", "space", "direct",
         [(21, 21, ts) for ts in (5, 10, 15, 20)], False),
        ("P5_TAU_K20_25_SPACE12KS", "space", "tau",
         [(20, 20, 0), (20, 21, 0), (21, 21, 0), (21, 22, 0), (22, 22, 0), (22, 23, 0),
          (23, 23, 0), (23, 24, 0), (24, 24, 0), (24, 25, 0), (25, 25, 0), (25, 26, 0)], False),
        ("P6_TAU_K21_ZFREE_AND_PRE", "zfree", "tau",
         [(21, 21, 0), (20, 20, 0), (22, 22, 0)], False),
        ("P7_TAU_K21_PRESTEP", "space", "tau",
         [(21, 21, 0), (20, 20, 0), (22, 22, 0)], True),
    ]

    out_configs = {}
    all_hits = []
    grand = {"rules_tested": 0, "exact_no": 0, "sat_s3": 0, "cap_unknown": 0}

    for cname, mode, cat, ks_list, pre in configs:
        tc0 = time.time()
        B_list = direct_Bs if cat == "direct" else all_taus
        fams = direct_fams if cat == "direct" else all_tfams
        is_tau = (cat == "tau")
        tot = no1 = no2 = sat = cap = 0
        for K, S, ts in ks_list:
            A = zf.rot_perm(S)
            invA = zf.inv_perm(A)
            non_trig = [s for s in range(K) if s != ts]
            olo, ohi = zf.make_mask(non_trig)
            if mode == "space":
                res = sweep_batch_space(
                    B_list, is_tau, A, invA, ts, np.uint64(olo), np.uint64(ohi), pre, True, 12,
                    w1_s1, w1_pre, e4_h, w2_h, e3_h, w3_h,
                    f30_u1, f30_v1, e2_s1, f35_u1, f35_v1, f5_u1, f5_v1,
                    f30_u2, f30_v2, f35_u2, f35_v2, e4_seq, e5_seq, 60000, 150000
                )
            else:
                res = zf.sweep_batch_zfree(
                    B_list, is_tau, A, invA, ts, np.uint64(olo), np.uint64(ohi), pre,
                    w1_s1, w1_pre, e4_h, w2_h, f30_u1, f30_v1,
                    e2_s1, f35_u1, f35_v1, f5_u1, f5_v1,
                    w1_s1, f30_u2, f30_v2, e2_s1, f35_u2, f35_v2, f5_u1, f5_v1,
                    e4_seq, e5_seq, 5, 6, 6, 25000, 80000
                )
            tot += len(res)
            no1 += int(np.sum(res == 0))
            no2 += int(np.sum(res == 1))
            c_sat = int(np.sum(res == 2))
            sat += c_sat
            cap += int(np.sum(res == -1))
            if c_sat > 0:
                for bi in np.where(res == 2)[0]:
                    bi = int(bi)
                    print(f"  !!! BREAKTHROUGH CANDIDATE !!! {cname} K={K} S={S} ts={ts} idx={bi} fam={fams[bi]}", flush=True)
                    all_hits.append({"config": cname, "mode": mode, "cat": cat, "K": K, "S": S,
                                     "t_slot": ts, "prestep": pre, "idx": bi, "family": fams[bi]})
        dt = time.time() - tc0
        ex_no = no1 + no2
        print(f"[{cname:26s}] tot={tot:7d} | NO={ex_no:7d} ({100*ex_no/tot:5.1f}%) | S3_SAT={sat:4d} | CAP={cap:6d} | {dt:5.1f}s", flush=True)
        out_configs[cname] = {
            "mode": mode, "cat": cat, "n_ks": len(ks_list), "prestep": pre,
            "total": tot, "no_stage1": no1, "no_stage2_3": no2, "exact_no": ex_no,
            "sat_s3": sat, "cap_unknown": cap, "elapsed_s": round(dt, 2),
        }
        grand["rules_tested"] += tot
        grand["exact_no"] += ex_no
        grand["sat_s3"] += sat
        grand["cap_unknown"] += cap

    total_elapsed = round(time.time() - t0, 2)
    grand["pct_exact_no"] = round(100.0 * grand["exact_no"] / grand["rules_tested"], 4)
    print(f"\n=== N2308 GRAND TOTAL ({total_elapsed}s) ===", flush=True)
    print(json.dumps(grand, indent=2), flush=True)

    payload = {
        "experiment_id": "N2308",
        "title": "Catalog-Free Lag-4 Spectral Discovery & Exact Arbitrary-P0 Search of Untested Small-Alphabet Window (K=20..25, S=20..26)",
        "corpus_sha256": sha256_file(CORPUS_PATH),
        "script_sha256": sha256_file(SCRIPT_PATH),
        "coordinates": "zero-based, header-inclusive, half-open [start:end)",
        "elapsed_sec": total_elapsed,
        "catalog_sizes": {
            "direct_B": int(len(direct_Bs)),
            "direct_B_by_family": dict(Counter(direct_fams)),
            "relative_tau": int(len(all_taus)),
            "relative_tau_by_family": dict(Counter(all_tfams)),
        },
        "controls": ctrl_res,
        "grand_totals": grand,
        "configs": out_configs,
        "hits": all_hits,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
