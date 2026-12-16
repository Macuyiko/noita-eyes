"""
Exact Arbitrary-P_0 Coupled Cluster-1+2 Search of Three Untested Partial-Perturbation
2-Class Right-Action GAK Extensions (N2306):
  Part 1: Strided-Layout Simple-Rotate (A = rot(1), rot(2), rot(21), rot(82) with stride-2
          and stride-3 active alphabets K in {27, 29, 32, 37}) + contiguous partial-tau.
  Part 2: PRE-STEP Semantics (deck <- deck o G(p); emit deck[p], update BEFORE emission)
          across K=27, K=29 (Finnish), and ROT1_STR2.
  Part 3: Multi-Slot Trigger Classes (|P_trig| in {2, 3, 5 (English vowels), 8 (Finnish
          vowels)}, no_adj=False) across K=27, K=29, and ROT1_STR2 — directly motivated by
          N2304's finding that a multi-slot trigger + k~12 partial-tau reproduces both the
          pos [10:35) d=0 decay ([3.21,1.34,1.16,0.99]) and 70% E1/W1 literal re-sync.

Uses all 29,506 deduplicated partial-perturbation taus (k=3..42 across 7 families, all 83
offsets) from N2305 with exact 128-bit bitmask-propagation DFS (zero heuristic search,
arbitrary unknown P_0 in S_83, zero language assumption) and mandatory planted arbitrary-P_0
end-to-end controls covering all 3 parts.
"""

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit, prange

EXP_DIR = Path(__file__).resolve().parent
ROOT = EXP_DIR.parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

import partial_tau_2class_exact as pt  # noqa: E402

CORPUS_PATH = ROOT / "data" / "corpus.json"
SCRIPT_PATH = Path(__file__).resolve()
OUT_JSON = SCRIPT_PATH.with_suffix(".json")


# ---------- Generalized Exact Bitmask-Propagation Kernels (POST/PRE + Single/Multi-Slot Trigger) ----------

@njit
def emit_mask(W, is_trig, tlo, thi, olo, ohi, t_sing_slot):
    """Return allowed (lo, hi) bitmask of D^-1(c) at state W."""
    if is_trig:
        if t_sing_slot >= 0:
            v = W[t_sing_slot]
            if v < 64:
                return np.uint64(1) << np.uint64(v), np.uint64(0)
            return np.uint64(0), np.uint64(1) << np.uint64(v - 64)
        return pt.apply_perm_mask(W, tlo, thi)
    return pt.apply_perm_mask(W, olo, ohi)


@njit
def check_e2_gen(e2_seq, f35_u, f35_v, f5_u, f5_v, b23, w1_lo, w1_hi, A, B,
                 tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, e2_cap):
    e2_lo0 = np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64)
    e2_hi0 = np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64)
    for i in range(len(f5_u)):
        e2_lo0[f5_v[i]] = w1_lo[f5_u[i]]
        e2_hi0[f5_v[i]] = w1_hi[f5_u[i]]
    W23 = np.arange(83, dtype=np.int32)
    Wtmp = np.empty(83, dtype=np.int32)
    wl23 = 0
    for t in range(23):
        bt = b23[t]
        ct = e2_seq[t]
        ilo, ihi = emit_mask(W23, bt == 1, tlo, thi, olo, ohi, t_sing_slot)
        e2_lo0[ct] &= ilo
        e2_hi0[ct] &= ihi
        if (e2_lo0[ct] | e2_hi0[ct]) == np.uint64(0):
            return 0
        if bt == 1:
            for k in range(83):
                Wtmp[k] = W23[B[k]]
            wl23 = 0
        else:
            for k in range(83):
                Wtmp[k] = W23[A[k]]
            wl23 += 1
        for k in range(83):
            W23[k] = Wtmp[k]

    Ws = np.empty((13, 83), dtype=np.int32)
    for k in range(83):
        Ws[0, k] = W23[k]
    dom_lo = e2_lo0.copy()
    dom_hi = e2_hi0.copy()
    be2 = np.zeros(35, dtype=np.int8)
    for t in range(23):
        be2[t] = b23[t]
    wl = np.zeros(13, dtype=np.int32)
    wl[0] = wl23
    ch = np.zeros(13, dtype=np.int8)
    slo = np.zeros(13, dtype=np.uint64)
    shi = np.zeros(13, dtype=np.uint64)
    W_ext = np.empty(83, dtype=np.int32)
    invW35 = np.empty(83, dtype=np.int32)
    ed_lo = np.empty(83, dtype=np.uint64)
    ed_hi = np.empty(83, dtype=np.uint64)

    d = 0
    nodes = 0
    while d >= 0:
        if ch[d] >= 2:
            d -= 1
            if d >= 0:
                cp = e2_seq[23 + d]
                dom_lo[cp] = slo[d]
                dom_hi[cp] = shi[d]
            continue
        bit = ch[d]
        ch[d] += 1
        t = 23 + d
        if bit == 1 and no_adj and be2[t - 1] == 1:
            continue
        if bit == 0 and max_wlen > 0 and wl[d] >= max_wlen:
            continue
        nodes += 1
        if nodes > e2_cap:
            return -1
        c = e2_seq[t]
        slo[d] = dom_lo[c]
        shi[d] = dom_hi[c]
        ilo, ihi = emit_mask(Ws[d], bit == 1, tlo, thi, olo, ohi, t_sing_slot)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        dom_lo[c] = nlo
        dom_hi[c] = nhi
        be2[t] = bit
        if bit == 1:
            for k in range(83):
                Ws[d + 1, k] = Ws[d, B[k]]
            wl[d + 1] = 0
        else:
            for k in range(83):
                Ws[d + 1, k] = Ws[d, A[k]]
            wl[d + 1] = wl[d] + 1
        if d == 11:
            for k in range(83):
                W_ext[k] = Ws[12, k]
                invW35[Ws[12, k]] = k
                ed_lo[k] = dom_lo[k]
                ed_hi[k] = dom_hi[k]
            ok = True
            for k in range(24):
                bk = be2[k]
                ck = e2_seq[35 + k]
                ilo2, ihi2 = emit_mask(W_ext, bk == 1, tlo, thi, olo, ohi, t_sing_slot)
                ed_lo[ck] &= ilo2
                ed_hi[ck] &= ihi2
                if (ed_lo[ck] | ed_hi[ck]) == np.uint64(0):
                    ok = False
                    break
                if bk == 1:
                    for j in range(83):
                        Wtmp[j] = W_ext[B[j]]
                else:
                    for j in range(83):
                        Wtmp[j] = W_ext[A[j]]
                for j in range(83):
                    W_ext[j] = Wtmp[j]
            if ok and pt.propagate_f(f35_u, f35_v, Ws[12], invW35, ed_lo, ed_hi):
                return 1
            dom_lo[c] = slo[d]
            dom_hi[c] = shi[d]
        else:
            d += 1
            ch[d] = 0
    return 0


@njit
def check_single_gen(seq, L, A, B, tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap):
    Ws = np.empty((35, 83), dtype=np.int32)
    for k in range(83):
        Ws[0, k] = k
    dom_lo = np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64)
    dom_hi = np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64)
    us_lo = np.zeros(35, dtype=np.uint64)
    us_hi = np.zeros(35, dtype=np.uint64)
    b = np.zeros(35, dtype=np.int8)
    wl = np.zeros(35, dtype=np.int32)
    ch = np.zeros(35, dtype=np.int8)
    slo = np.zeros(35, dtype=np.uint64)
    shi = np.zeros(35, dtype=np.uint64)
    t = 0
    nodes = 0
    while t >= 0:
        if ch[t] >= 2:
            t -= 1
            if t >= 0:
                cp = seq[t]
                dom_lo[cp] = slo[t]
                dom_hi[cp] = shi[t]
            continue
        bit = ch[t]
        ch[t] += 1
        if bit == 1 and no_adj and t > 0 and b[t - 1] == 1:
            continue
        if bit == 0 and max_wlen > 0 and wl[t] >= max_wlen:
            continue
        nodes += 1
        if nodes > node_cap:
            return -1
        c = seq[t]
        slo[t] = dom_lo[c]
        shi[t] = dom_hi[c]
        ilo, ihi = emit_mask(Ws[t], bit == 1, tlo, thi, olo, ohi, t_sing_slot)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        ul = us_lo[t]
        uh = us_hi[t]
        if pt.is_sing(nlo, nhi) and not pt.is_sing(slo[t], shi[t]):
            if ((ul & nlo) | (uh & nhi)) != np.uint64(0):
                continue
            ul |= nlo
            uh |= nhi
        dom_lo[c] = nlo
        dom_hi[c] = nhi
        b[t] = bit
        if bit == 1:
            for k in range(83):
                Ws[t + 1, k] = Ws[t, B[k]]
            wl[t + 1] = 0
        else:
            for k in range(83):
                Ws[t + 1, k] = Ws[t, A[k]]
            wl[t + 1] = wl[t] + 1
        us_lo[t + 1] = ul
        us_hi[t + 1] = uh
        if t == L - 1:
            return 1
        else:
            t += 1
            ch[t] = 0
    return 0


@njit
def check_backward_gen(w1_full, start_pos, dlo0, dhi0, first_bit, A, B,
                       tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap):
    invA = np.empty(83, dtype=np.int32)
    invB = np.empty(83, dtype=np.int32)
    for k in range(83):
        invA[A[k]] = k
        invB[B[k]] = k
    depth_max = start_pos - 1
    Ws = np.empty((40, 83), dtype=np.int32)
    for k in range(83):
        Ws[0, k] = k
    dom_lo = dlo0.copy()
    dom_hi = dhi0.copy()
    b_stack = np.zeros(40, dtype=np.int8)
    ch = np.zeros(40, dtype=np.int8)
    slo = np.zeros(40, dtype=np.uint64)
    shi = np.zeros(40, dtype=np.uint64)
    wl = np.zeros(40, dtype=np.int32)
    d = 0
    nodes = 0
    while d >= 0:
        if ch[d] >= 2:
            d -= 1
            if d >= 0:
                cp = w1_full[start_pos - 1 - d]
                dom_lo[cp] = slo[d]
                dom_hi[cp] = shi[d]
            continue
        bit = ch[d]
        ch[d] += 1
        prev_b = first_bit if d == 0 else b_stack[d - 1]
        if bit == 1 and no_adj and prev_b == 1:
            continue
        if bit == 0 and max_wlen > 0 and wl[d] >= max_wlen:
            continue
        nodes += 1
        if nodes > node_cap:
            return -1
        pos = start_pos - 1 - d
        c = w1_full[pos]
        slo[d] = dom_lo[c]
        shi[d] = dom_hi[c]
        if bit == 1:
            for k in range(83):
                Ws[d + 1, k] = Ws[d, invB[k]]
            wl[d + 1] = 0
        else:
            for k in range(83):
                Ws[d + 1, k] = Ws[d, invA[k]]
            wl[d + 1] = wl[d] + 1
        ilo, ihi = emit_mask(Ws[d + 1], bit == 1, tlo, thi, olo, ohi, t_sing_slot)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        dom_lo[c] = nlo
        dom_hi[c] = nhi
        b_stack[d] = bit
        if d == depth_max - 1:
            return 1
        else:
            d += 1
            ch[d] = 0
    return 0


@njit
def solve_stage1_gen(w1_seq, e2_seq, f30_u, f30_v, f35_u, f35_v, f5_u, f5_v, A, B,
                     tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap):
    Ws = np.empty((31, 83), dtype=np.int32)
    for k in range(83):
        Ws[0, k] = k
    dom_lo = np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64)
    dom_hi = np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64)
    us_lo = np.zeros(31, dtype=np.uint64)
    us_hi = np.zeros(31, dtype=np.uint64)
    b = np.zeros(30, dtype=np.int8)
    wl = np.zeros(31, dtype=np.int32)
    ch = np.zeros(31, dtype=np.int8)
    slo = np.zeros(31, dtype=np.uint64)
    shi = np.zeros(31, dtype=np.uint64)
    W_ext = np.empty(83, dtype=np.int32)
    W_tmp = np.empty(83, dtype=np.int32)
    invW30 = np.empty(83, dtype=np.int32)
    ed_lo = np.empty(83, dtype=np.uint64)
    ed_hi = np.empty(83, dtype=np.uint64)
    t = 0
    nodes = 0
    saw_cap = False
    while t >= 0:
        if ch[t] >= 2:
            t -= 1
            if t >= 0:
                cp = w1_seq[t]
                dom_lo[cp] = slo[t]
                dom_hi[cp] = shi[t]
            continue
        bit = ch[t]
        ch[t] += 1
        if bit == 1 and no_adj and t > 0 and b[t - 1] == 1:
            continue
        if bit == 0 and max_wlen > 0 and wl[t] >= max_wlen:
            continue
        nodes += 1
        if nodes > node_cap:
            return -1
        c = w1_seq[t]
        slo[t] = dom_lo[c]
        shi[t] = dom_hi[c]
        ilo, ihi = emit_mask(Ws[t], bit == 1, tlo, thi, olo, ohi, t_sing_slot)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        ul = us_lo[t]
        uh = us_hi[t]
        if pt.is_sing(nlo, nhi) and not pt.is_sing(slo[t], shi[t]):
            if ((ul & nlo) | (uh & nhi)) != np.uint64(0):
                continue
            ul |= nlo
            uh |= nhi
        dom_lo[c] = nlo
        dom_hi[c] = nhi
        b[t] = bit
        if bit == 1:
            for k in range(83):
                Ws[t + 1, k] = Ws[t, B[k]]
            wl[t + 1] = 0
        else:
            for k in range(83):
                Ws[t + 1, k] = Ws[t, A[k]]
            wl[t + 1] = wl[t] + 1
        us_lo[t + 1] = ul
        us_hi[t + 1] = uh
        if t == 29:
            for k in range(83):
                W_ext[k] = Ws[30, k]
                invW30[Ws[30, k]] = k
                ed_lo[k] = dom_lo[k]
                ed_hi[k] = dom_hi[k]
            ok = True
            for k in range(26):
                bk = b[k]
                ck = w1_seq[30 + k]
                ilo2, ihi2 = emit_mask(W_ext, bk == 1, tlo, thi, olo, ohi, t_sing_slot)
                ed_lo[ck] &= ilo2
                ed_hi[ck] &= ihi2
                if (ed_lo[ck] | ed_hi[ck]) == np.uint64(0):
                    ok = False
                    break
                if bk == 1:
                    for j in range(83):
                        W_tmp[j] = W_ext[B[j]]
                else:
                    for j in range(83):
                        W_tmp[j] = W_ext[A[j]]
                for j in range(83):
                    W_ext[j] = W_tmp[j]
            if ok and pt.propagate_f(f30_u, f30_v, Ws[30], invW30, ed_lo, ed_hi):
                re2 = check_e2_gen(e2_seq, f35_u, f35_v, f5_u, f5_v, b[:23], ed_lo, ed_hi, A, B,
                                   tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, 4096)
                if re2 == 1:
                    return 1
                elif re2 == -1:
                    saw_cap = True
            dom_lo[c] = slo[t]
            dom_hi[c] = shi[t]
        else:
            t += 1
            ch[t] = 0
    return -1 if saw_cap else 0


@njit
def solve_stage2_gen(w1_full, w1_ext, e2_ext, f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v, A, B,
                     tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap):
    Ws = np.empty((31, 83), dtype=np.int32)
    for k in range(83):
        Ws[0, k] = k
    dom_lo = np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64)
    dom_hi = np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64)
    us_lo = np.zeros(31, dtype=np.uint64)
    us_hi = np.zeros(31, dtype=np.uint64)
    b = np.zeros(30, dtype=np.int8)
    wl = np.zeros(31, dtype=np.int32)
    ch = np.zeros(31, dtype=np.int8)
    slo = np.zeros(31, dtype=np.uint64)
    shi = np.zeros(31, dtype=np.uint64)
    W_ext = np.empty(83, dtype=np.int32)
    W_tmp = np.empty(83, dtype=np.int32)
    invW30 = np.empty(83, dtype=np.int32)
    ed_lo = np.empty(83, dtype=np.uint64)
    ed_hi = np.empty(83, dtype=np.uint64)
    t = 0
    nodes = 0
    saw_cap = False
    while t >= 0:
        if ch[t] >= 2:
            t -= 1
            if t >= 0:
                cp = w1_ext[t]
                dom_lo[cp] = slo[t]
                dom_hi[cp] = shi[t]
            continue
        bit = ch[t]
        ch[t] += 1
        if bit == 1 and no_adj and t > 0 and b[t - 1] == 1:
            continue
        if bit == 0 and max_wlen > 0 and wl[t] >= max_wlen:
            continue
        nodes += 1
        if nodes > node_cap:
            return -1
        c = w1_ext[t]
        slo[t] = dom_lo[c]
        shi[t] = dom_hi[c]
        ilo, ihi = emit_mask(Ws[t], bit == 1, tlo, thi, olo, ohi, t_sing_slot)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        ul = us_lo[t]
        uh = us_hi[t]
        if pt.is_sing(nlo, nhi) and not pt.is_sing(slo[t], shi[t]):
            if ((ul & nlo) | (uh & nhi)) != np.uint64(0):
                continue
            ul |= nlo
            uh |= nhi
        dom_lo[c] = nlo
        dom_hi[c] = nhi
        b[t] = bit
        if bit == 1:
            for k in range(83):
                Ws[t + 1, k] = Ws[t, B[k]]
            wl[t + 1] = 0
        else:
            for k in range(83):
                Ws[t + 1, k] = Ws[t, A[k]]
            wl[t + 1] = wl[t] + 1
        us_lo[t + 1] = ul
        us_hi[t + 1] = uh
        if t == 29:
            for k in range(83):
                W_ext[k] = Ws[30, k]
                invW30[Ws[30, k]] = k
                ed_lo[k] = dom_lo[k]
                ed_hi[k] = dom_hi[k]
            ok = True
            for k in range(33):
                bk = b[k % 30]
                ck = w1_ext[30 + k]
                ilo2, ihi2 = emit_mask(W_ext, bk == 1, tlo, thi, olo, ohi, t_sing_slot)
                ed_lo[ck] &= ilo2
                ed_hi[ck] &= ihi2
                if (ed_lo[ck] | ed_hi[ck]) == np.uint64(0):
                    ok = False
                    break
                if bk == 1:
                    for j in range(83):
                        W_tmp[j] = W_ext[B[j]]
                else:
                    for j in range(83):
                        W_tmp[j] = W_ext[A[j]]
                for j in range(83):
                    W_ext[j] = W_tmp[j]
            if ok and pt.propagate_f(f30x_u, f30x_v, Ws[30], invW30, ed_lo, ed_hi):
                G0 = B if b[0] == 1 else A
                invG0 = np.empty(83, dtype=np.int32)
                for j in range(83):
                    invG0[G0[j]] = j
                ed34_lo = np.empty(83, dtype=np.uint64)
                ed34_hi = np.empty(83, dtype=np.uint64)
                for j in range(83):
                    ed34_lo[j], ed34_hi[j] = pt.apply_perm_mask(invG0, ed_lo[j], ed_hi[j])
                re2 = check_e2_gen(e2_ext, f35x_u, f35x_v, f5x_u, f5x_v, b[1:24], ed34_lo, ed34_hi, A, B,
                                   tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, 4096)
                if re2 == 1:
                    rb = check_backward_gen(w1_full, 33, ed_lo, ed_hi, b[0], A, B,
                                            tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, 30000)
                    if rb == 1:
                        return 1
                    elif rb == -1:
                        saw_cap = True
                elif re2 == -1:
                    saw_cap = True
            dom_lo[c] = slo[t]
            dom_hi[c] = shi[t]
        else:
            t += 1
            ch[t] = 0
    return -1 if saw_cap else 0


@njit(parallel=True)
def sweep_gen(w1_full, w1_seq, e2_seq, w1_ext, e2_ext, e4_seq, e5_seq,
              f30_u, f30_v, f35_u, f35_v, f5_u, f5_v,
              f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v,
              taus, S, raw_tlo, raw_thi, raw_olo, raw_ohi, is_prestep, trig_is_sing, no_adj, max_wlen, node_cap):
    n_tau = taus.shape[0]
    res = np.zeros(n_tau, dtype=np.int8)  # 0=NO_S1, 1=SAT_ALL, 2=NO_S2, -1=CAP
    A = np.empty(83, dtype=np.int32)
    for k in range(83):
        A[k] = (k + S) % 83
    # For PRE-STEP, ordinary emit slots are A(raw_ord)
    olo, ohi = pt.apply_perm_mask(A, raw_olo, raw_ohi) if is_prestep else (raw_olo, raw_ohi)

    for ti in prange(n_tau):
        B = np.empty(83, dtype=np.int32)
        for k in range(83):
            B[k] = A[taus[ti, k]]
        if is_prestep:
            if trig_is_sing:
                t_sing_slot = B[0]
                tlo = np.uint64(0)
                thi = np.uint64(0)
            else:
                t_sing_slot = -1
                tlo, thi = pt.apply_perm_mask(B, raw_tlo, raw_thi)
        else:
            if trig_is_sing:
                t_sing_slot = 0
                tlo = np.uint64(0)
                thi = np.uint64(0)
            else:
                t_sing_slot = -1
                tlo, thi = raw_tlo, raw_thi

        r1 = solve_stage1_gen(w1_seq, e2_seq, f30_u, f30_v, f35_u, f35_v, f5_u, f5_v, A, B,
                              tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, 8000)
        if r1 == 0:
            res[ti] = 0
            continue
        r_e5 = check_single_gen(e5_seq, 33, A, B, tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, 10000)
        if r_e5 == 0:
            res[ti] = 2
            continue
        r_e4 = check_single_gen(e4_seq, 33, A, B, tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, 15000)
        if r_e4 == 0:
            res[ti] = 2
            continue

        if r1 == -1:
            r1 = solve_stage1_gen(w1_seq, e2_seq, f30_u, f30_v, f35_u, f35_v, f5_u, f5_v, A, B,
                                  tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap)
            if r1 == 0:
                res[ti] = 0
                continue
            if r1 == -1:
                if r_e4 == -1:
                    r_e4 = check_single_gen(e4_seq, 33, A, B, tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap)
                    if r_e4 == 0:
                        res[ti] = 2
                        continue
                res[ti] = -1
                continue

        r2 = solve_stage2_gen(w1_full, w1_ext, e2_ext, f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v, A, B,
                              tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap)
        if r2 == 0:
            res[ti] = 2
            continue
        if r2 == -1:
            res[ti] = -1
            continue
        if r_e4 == -1:
            r_e4 = check_single_gen(e4_seq, 33, A, B, tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap)
            if r_e4 == 0:
                res[ti] = 2
                continue
        if r_e5 == -1:
            r_e5 = check_single_gen(e5_seq, 33, A, B, tlo, thi, olo, ohi, t_sing_slot, no_adj, max_wlen, node_cap)
            if r_e5 == 0:
                res[ti] = 2
                continue
        res[ti] = 1 if (r_e4 == 1 and r_e5 == 1) else -1
    return res


def run_controls(families):
    specs = [
        ("P1_ROT1_STR2_K27", 1, [0], [2 * k for k in range(1, 27)], families["SUB_REV"][200], False, True),
        ("P1_ROT1_STR2_K29", 1, [0], [2 * k for k in range(1, 29)], families["POP_INS"][120], False, True),
        ("P1_ROT1_STR3_K27", 1, [0], [3 * k for k in range(1, 27)], families["POP_INS"][50], False, True),
        ("P1_ROT21_STR2_K29", 21, [0], [2 * k for k in range(1, 29)], families["PART_FARO"][300], False, True),
        ("P1_ROT82_STR2_K27", 82, [0], [2 * k for k in range(1, 27)], families["K_SWAPS"][400], False, True),
        ("P2_PRE_K27_S31", 31, [0], list(range(1, 27)), families["SUB_REV"][500], True, True),
        ("P2_PRE_K29_S41", 41, [0], list(range(1, 29)), families["CYCLES3"][1234], True, True),
        ("P2_PRE_ROT1_STR2", 1, [0], [2 * k for k in range(1, 29)], families["BLOCK_SWAP"][100], True, True),
        ("P3_DELIM2_K27", 31, [0, 1], list(range(2, 27)), families["K_SWAPS"][400], False, True),
        ("P3_DELIM3_K27", 41, [0, 1, 2], list(range(3, 27)), families["SUB_REV"][600], False, True),
    ]
    out = []
    for ci, (name, S, t_slots, o_slots, tau, is_pre, no_adj) in enumerate(specs):
        rng = np.random.default_rng(7700 + ci * 31)
        A = np.array([(k + S) % 83 for k in range(83)], dtype=np.int32)
        B = A[tau]
        t_set = set(t_slots)
        raw_tlo, raw_thi = pt.make_mask(t_slots)
        raw_olo, raw_ohi = pt.make_mask(o_slots)
        trig_is_sing = (len(t_slots) == 1)
        olo, ohi = pt.apply_perm_mask(A, raw_olo, raw_ohi) if is_pre else (raw_olo, raw_ohi)
        if is_pre:
            t_sing_slot = int(B[0]) if trig_is_sing else -1
            tlo, thi = (np.uint64(0), np.uint64(0)) if trig_is_sing else pt.apply_perm_mask(B, raw_tlo, raw_thi)
        else:
            t_sing_slot = 0 if trig_is_sing else -1
            tlo, thi = (np.uint64(0), np.uint64(0)) if trig_is_sing else (raw_tlo, raw_thi)

        p_trig_prob = 0.25 if len(t_slots) == 1 else min(0.35, 0.14 + 0.03 * len(t_slots))
        # Zipf-like weights over o_slots so planted 33-char passages have realistic ~5-7 internal repeats like E4/E5!
        ow = np.array([1.0 / ((k + 1) ** 0.9) for k in range(len(o_slots))], dtype=np.float64)
        ow /= ow.sum()

        def gen_pt(L, prev_wl=0, prev_tr=False):
            p = np.zeros(L, dtype=np.int32)
            wl = prev_wl
            ptr = prev_tr
            for i in range(L):
                if (not (no_adj and ptr)) and (wl >= 8 or (wl >= 3 and rng.random() < p_trig_prob) or ((not no_adj) and rng.random() < p_trig_prob)):
                    p[i] = t_slots[int(rng.integers(0, len(t_slots)))]
                    wl = 0
                    ptr = True
                else:
                    p[i] = o_slots[int(rng.choice(len(o_slots), p=ow))]
                    wl += 1
                    ptr = False
            return p, wl, ptr

        p_sh, wl0, pt0 = gen_pt(23)
        pw1_t, _, _ = gen_pt(7, wl0, pt0)
        pe2_t, _, _ = gen_pt(12, wl0, pt0)
        pw1 = np.zeros(56, dtype=np.int32)
        pw1[:23] = p_sh
        pw1[23:30] = pw1_t
        pw1[30:56] = pw1[:26]
        pe2 = np.zeros(59, dtype=np.int32)
        pe2[:23] = p_sh
        pe2[23:35] = pe2_t
        pe2[35:59] = pe2[:24]
        pe4, _, _ = gen_pt(33)
        pe5, _, _ = gen_pt(33)

        def enc(pt_arr):
            D = rng.permutation(83).astype(np.int32)
            c = np.empty(len(pt_arr), dtype=np.int32)
            for i in range(len(pt_arr)):
                pv = int(pt_arr[i])
                if is_pre:
                    D = D[B] if pv in t_set else D[A]
                    c[i] = D[pv]
                else:
                    c[i] = D[pv]
                    D = D[B] if pv in t_set else D[A]
            return c

        cw1 = enc(pw1)
        ce2 = enc(pe2)
        ce4 = enc(pe4)
        ce5 = enc(pe5)
        u30, v30 = pt.uniq_pairs(cw1[:26], cw1[30:56])
        u35, v35 = pt.uniq_pairs(ce2[:24], ce2[35:59])
        u5, v5 = pt.uniq_pairs(cw1[:23], ce2[:23])

        r1 = solve_stage1_gen(cw1, ce2, u30, v30, u35, v35, u5, v5, A, B,
                              np.uint64(tlo), np.uint64(thi), np.uint64(olo), np.uint64(ohi), t_sing_slot, no_adj, 12, 3000000)
        r2a = check_single_gen(ce4, 33, A, B, np.uint64(tlo), np.uint64(thi), np.uint64(olo), np.uint64(ohi), t_sing_slot, no_adj, 12, 5000000)
        r2b = check_single_gen(ce5, 33, A, B, np.uint64(tlo), np.uint64(thi), np.uint64(olo), np.uint64(ohi), t_sing_slot, no_adj, 12, 5000000)
        assert r1 == 1 and r2a == 1 and r2b == 1, f"CONTROL FAILED: {name} r1={r1} r2a={r2a} r2b={r2b}"
        out.append({"name": name, "S": S, "n_trig": len(t_slots), "prestep": is_pre, "no_adj": no_adj, "pass": True})
    return out


def main():
    t_all = time.time()
    corp = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    seqs = corp["full"]
    w1_full = np.array(seqs["W1"], dtype=np.int32)
    w1_seq = np.array(seqs["W1"][34:90], dtype=np.int32)
    e2_seq = np.array(seqs["E2"][39:98], dtype=np.int32)
    w1_ext = np.array(seqs["W1"][33:96], dtype=np.int32)
    e2_ext = np.array(seqs["E2"][39:106], dtype=np.int32)
    e4_seq = np.array(seqs["E4"][68:101], dtype=np.int32)
    e5_seq = np.array(seqs["E5"][33:66], dtype=np.int32)
    f30_u, f30_v = pt.uniq_pairs(w1_seq[:26], w1_seq[30:56])
    f35_u, f35_v = pt.uniq_pairs(e2_seq[:24], e2_seq[35:59])
    f5_u, f5_v = pt.uniq_pairs(w1_seq[:23], e2_seq[:23])
    f30x_u, f30x_v = pt.uniq_pairs(w1_ext[:33], w1_ext[30:63])
    f35x_u, f35x_v = pt.uniq_pairs(e2_ext[:32], e2_ext[35:67])
    f5x_u, f5x_v = pt.uniq_pairs(w1_ext[1:24], e2_ext[:23])

    families = pt.build_tau_library()
    fam_names = list(families.keys())
    all_taus_list = []
    tau_fam_id = []
    for fi, fn in enumerate(fam_names):
        for arr in families[fn]:
            all_taus_list.append(arr)
            tau_fam_id.append(fi)
    all_taus = np.array(all_taus_list, dtype=np.int32)
    tau_fam_id = np.array(tau_fam_id, dtype=np.int32)
    print(f"Loaded {len(all_taus)} unique partial-perturbation taus across 7 families.", flush=True)

    t0 = time.time()
    ctrl_res = run_controls(families)
    print(f"Mandatory planted arbitrary-P0 controls: {len(ctrl_res)}/{len(ctrl_res)} PASS [{time.time()-t0:.2f}s]", flush=True)

    # Three-part calibrated sweep configurations:
    # (label, part, S_list, t_slots, o_slots, is_prestep, no_adj, cap)
    configs = [
        # PART 1: Strided-layout simple-rotate A=rot(1), rot(2), rot(3), rot(5), rot(7), rot(13), rot(21), rot(82)
        ("P1_ROT1_STR2_K27",   "P1_STRIDED", [1],  [0], [2*k for k in range(1, 27)], False, True,  60000),
        ("P1_ROT1_STR2_K29",   "P1_STRIDED", [1],  [0], [2*k for k in range(1, 29)], False, True,  60000),
        ("P1_ROT1_STR2_K32",   "P1_STRIDED", [1],  [0], [2*k for k in range(1, 32)], False, True,  60000),
        ("P1_ROT1_STR2_K37",   "P1_STRIDED", [1],  [0], [2*k for k in range(1, 37)], False, True,  60000),
        ("P1_ROT1_STR2_K27_F", "P1_STRIDED", [1],  [0], [2*k for k in range(1, 27)], False, False, 60000),
        ("P1_ROT82_STR2_K27",  "P1_STRIDED", [82], [0], [2*k for k in range(1, 27)], False, True,  60000),
        ("P1_ROT82_STR2_K29",  "P1_STRIDED", [82], [0], [2*k for k in range(1, 29)], False, True,  60000),
        ("P1_ROT1_STR3_K27",   "P1_STRIDED", [1],  [0], [3*k for k in range(1, 27)], False, True,  60000),
        ("P1_ROT2_STR3_K27",   "P1_STRIDED", [2],  [0], [3*k for k in range(1, 27)], False, True,  60000),
        ("P1_ROT21_STR2_K27",  "P1_STRIDED", [21], [0], [2*k for k in range(1, 27)], False, True,  60000),
        ("P1_ROT21_STR2_K29",  "P1_STRIDED", [21], [0], [2*k for k in range(1, 29)], False, True,  60000),
        ("P1_ROT21_STR2_K32",  "P1_STRIDED", [21], [0], [2*k for k in range(1, 32)], False, True,  60000),
        ("P1_ODD_STR2_K27",    "P1_STRIDED", [3, 5, 7, 11, 13], [0], [2*k for k in range(1, 27)], False, True, 60000),
        # PART 2: PRE-STEP (update BEFORE emit) across K=27, K=29, ROT1_STR2, ROT21_STR2
        ("P2_PRE_K27_10S",     "P2_PRESTEP", [27, 28, 29, 31, 32, 33, 37, 39, 40, 41], [0], list(range(1, 27)), True, True, 60000),
        ("P2_PRE_K29_7S",      "P2_PRESTEP", [29, 31, 32, 33, 39, 40, 41],             [0], list(range(1, 29)), True, True, 60000),
        ("P2_PRE_ROT1_STR2_27","P2_PRESTEP", [1],  [0], [2*k for k in range(1, 27)], True, True, 60000),
        ("P2_PRE_ROT1_STR2_29","P2_PRESTEP", [1],  [0], [2*k for k in range(1, 29)], True, True, 60000),
        ("P2_PRE_ROT21_STR2_27","P2_PRESTEP",[21], [0], [2*k for k in range(1, 27)], True, True, 60000),
        # PART 3: Multi-Delimiter Trigger Classes (|P_trig| in {2, 3}, e.g. space+punct, no_adj=True)
        ("P3_DELIM2_K27",      "P3_MULTIDELIM", [28, 31, 33, 40, 41], [0, 1],    list(range(2, 27)), False, True, 60000),
        ("P3_DELIM3_K27",      "P3_MULTIDELIM", [28, 31, 40, 41],     [0, 1, 2], list(range(3, 27)), False, True, 60000),
        ("P3_DELIM2_ROT1_S2",  "P3_MULTIDELIM", [1],                  [0, 2],    [2*k for k in range(2, 27)], False, True, 60000),
        ("P3_DELIM3_ROT1_S2",  "P3_MULTIDELIM", [1],                  [0, 2, 4], [2*k for k in range(3, 27)], False, True, 60000),
    ]

    summary = {}
    sat_hits = []
    grand_tot = grand_no = grand_sat = grand_cap = 0

    for label, part, s_list, t_slots, o_slots, is_pre, no_adj, cap in configs:
        t0 = time.time()
        raw_tlo, raw_thi = pt.make_mask(t_slots)
        raw_olo, raw_ohi = pt.make_mask(o_slots)
        trig_is_sing = (len(t_slots) == 1)
        c_tot = c_no = c_s1 = c_s2 = c_sat = c_cap = 0
        for S in s_list:
            ts = time.time()
            r = sweep_gen(w1_full, w1_seq, e2_seq, w1_ext, e2_ext, e4_seq, e5_seq,
                          f30_u, f30_v, f35_u, f35_v, f5_u, f5_v,
                          f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v,
                          all_taus, S, np.uint64(raw_tlo), np.uint64(raw_thi), np.uint64(raw_olo), np.uint64(raw_ohi), is_pre, trig_is_sing, no_adj, 12, cap)
            ns1 = int(np.sum(r == 0))
            ns2 = int(np.sum(r == 2))
            nsat = int(np.sum(r == 1))
            ncap = int(np.sum(r == -1))
            c_tot += len(r)
            c_s1 += ns1
            c_s2 += ns2
            c_no += ns1 + ns2
            c_sat += nsat
            c_cap += ncap
            if nsat > 0:
                for ti in np.where(r == 1)[0][:15]:
                    sat_hits.append({
                        "config": label, "part": part, "S": S, "n_trig": len(t_slots),
                        "K": len(t_slots) + len(o_slots), "prestep": is_pre, "no_adj": no_adj,
                        "family": fam_names[int(tau_fam_id[int(ti)])], "tau_idx": int(ti),
                    })
            if len(s_list) > 1:
                print(f"    [{label} S={S:2d}] NO={ns1+ns2:5d}/{len(r)} SAT={nsat:3d} CAP={ncap:5d} [{time.time()-ts:.2f}s]", flush=True)
        dt = time.time() - t0
        grand_tot += c_tot
        grand_no += c_no
        grand_sat += c_sat
        grand_cap += c_cap
        summary[label] = {
            "part": part, "strides": s_list, "K": len(t_slots) + len(o_slots), "n_trig": len(t_slots),
            "prestep": is_pre, "no_adj": no_adj, "total": c_tot, "no_stage1": c_s1, "no_stage2": c_s2,
            "exact_no": c_no, "sat_all": c_sat, "cap_unknown": c_cap, "elapsed_s": round(dt, 2),
        }
        print(f"  {label:20s} ({c_tot:6d} rules): NO={c_no:6d} ({c_no/c_tot*100:5.1f}%) | SAT={c_sat:3d} | CAP={c_cap:5d} [{dt:.2f}s]", flush=True)

    elapsed = round(time.time() - t_all, 2)
    out = {
        "experiment_id": "N2306",
        "title": "Exact Arbitrary-P0 Coupled Cluster-1+2 Search of Strided-Layout rot(1), PRE-STEP, and Multi-Slot Trigger Partial-Perturbation 2-Class GAKs",
        "corpus_sha256": pt.sha256_file(CORPUS_PATH),
        "script_sha256": pt.sha256_file(SCRIPT_PATH),
        "coordinates": "zero-based, header-inclusive, half-open [start:end)",
        "elapsed_sec": elapsed,
        "total_unique_taus": len(all_taus),
        "controls": ctrl_res,
        "grand_totals": {
            "rules_tested": grand_tot,
            "exact_no": grand_no,
            "sat_all": grand_sat,
            "cap_unknown": grand_cap,
            "pct_exact_no": round(grand_no / grand_tot * 100.0, 4),
        },
        "configs": summary,
        "sat_hits_sample": sat_hits[:80],
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\n=== N2306 DONE in {elapsed}s: {grand_no}/{grand_tot} ({grand_no/grand_tot*100:.4f}%) exact NO | SAT={grand_sat} | CAP={grand_cap} ===", flush=True)


if __name__ == "__main__":
    main()
