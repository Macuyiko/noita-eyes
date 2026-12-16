"""
Exact Arbitrary-P_0 Coupled Cluster-1+2 Search of Partial-Perturbation (k=3..42)
2-Class Right-Action GAKs (A = rot(S), B = A o tau) Across K=27, 29, 32, 37, 41 (N2305).

Motivated directly by N2304 Theorem 3 (post-divergence pos [10:35) d=0 slow-decorrelation
signal: 4.06x on [10:25), 50k MC p=0.00048, 9/10 clade pairs -> 0.81x on [40:99),
quantitatively matched by common global clock A + partial-deck perturbation tau moving
k~12..32 slots per trigger) and closing the exact small-support (k=3..25) & offset
(off=0..82) blind spots left open by N1250/N1263/N1764/N1935.

Strictly uses ONLY weak-tie-bounded spans (zero extra alignment assumptions):
  Stage 1 (Cluster-1 coupled W1+E2):
    W1[34:90] (W1[34:60] <-> W1[64:90], d=+30, f30) coupled via f5 (W1[34:57] <-> E2[39:62])
    to E2[39:98] (E2[39:63] <-> E2[74:98], d=+35, f35). Exact 128-bit bitmask DFS with
    iterated conjugacy propagation + singleton arc consistency; arbitrary unknown P_0 in S_83.
  Stage 2 (Cluster-2 independent verifier on any Stage-1 survivor):
    E4[68:101] <-> W4[71:104] (L=33, f3) + E4[68:98] <-> E5[69:99] (L=30, f1) +
    E5[33:66] <-> W4[34:67] (L=33, h1): checks existence of valid trigger mask on E4[68:101]
    AND E5[33:66] for the same (A, B) with arbitrary D_{E4,68} and D_{E5,33}.

Exact Partial-Perturbation Families Tested (ALL 83 offsets off=0..82 unless noted):
  1. POP_INS     : pop(off), insert((off+d)%83), |d| in 2..40 (k=3..41, ALL 83 offsets)
  2. SUB_REV     : reverse(off..off+k-1), k=3..42 (ALL 83 offsets; covers k=3..25 skipped by N1263)
  3. SUB_ROT     : sub_rotate(off..off+k-1, r), k=3..25, r=2..k-2 (ALL 83 offsets for k=3..14;
                   8 canonical offsets for k=15..25)
  4. BLOCK_SWAP  : swap(off..off+m-1 <-> off+m..off+2m-1), m=2..20 (ALL 83 offsets)
  5. PART_FARO   : partial riffle interleave (out-faro & in-faro) on off..off+k-1,
                   even k=4..42 (ALL 83 offsets)
  6. K_SWAPS     : m disjoint swaps (m=2,3,4,6,8,10,12,16) in adjacent/opposite/strided patterns
                   (ALL 83 offsets)
  7. CYCLES3     : ALL 6,642 3-cycles (0, a, b) containing slot 0 (extends N1935 1-swap closure)

Alphabet Sizes & Modes (zero language assumption):
  - K=27 contiguous [0..26], all 15 zero-repeat strides S=27..41 (no_adj=True, max_wlen=12)
  - K=29 contiguous [0..28] (Finnish size), all 13 zero-repeat strides S=29..41
  - K=32 contiguous [0..31] (punctuated), all 10 zero-repeat strides S=32..41
  - K=37 contiguous [0..36] (alphanumeric), all 5 zero-repeat strides S=37..41
  - K=41 max zero-repeat [0..40] at S=41 (exact mathematical ceiling for 83-cycle A!)
  - NO_ADJ_FALSE slice: K=27 (S=27..41) & K=29 (S=29..41) with no_adj=False (max_wlen=12),
    allowing adjacent triggers (e.g. non-space / punctuation / rare-class triggers).

Mandatory Planted Arbitrary-P_0 Controls:
  12 end-to-end controls across ALL 5 alphabet sizes (K=27,29,32,37,41), ALL 7 tau families,
  and no_adj=False MUST pass 100% (joint >= 1, 0 false exclusions) before target sweep.
"""

import hashlib
import json
import time
from pathlib import Path

import numpy as np
from numba import njit, prange

ROOT = Path(__file__).resolve().parent.parent
CORPUS_PATH = ROOT / "data" / "corpus.json"
SCRIPT_PATH = Path(__file__).resolve()
OUT_JSON = SCRIPT_PATH.with_suffix(".json")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def uniq_pairs(a, b):
    u, v, s = [], [], set()
    for x, y in zip(a, b):
        xi, yi = int(x), int(y)
        if xi not in s:
            s.add(xi)
            u.append(xi)
            v.append(yi)
    return np.array(u, dtype=np.int32), np.array(v, dtype=np.int32)


def make_mask(slots):
    lo = np.uint64(0)
    hi = np.uint64(0)
    for s in slots:
        if s < 64:
            lo |= np.uint64(1) << np.uint64(s)
        else:
            hi |= np.uint64(1) << np.uint64(s - 64)
    return lo, hi


# ---------- Numba Exact Bitmask-Propagation Kernels ----------

@njit
def apply_perm_mask(W, mlo, mhi):
    olo = np.uint64(0)
    ohi = np.uint64(0)
    for i in range(64):
        if (mlo >> np.uint64(i)) & np.uint64(1):
            v = W[i]
            if v < 64:
                olo |= np.uint64(1) << np.uint64(v)
            else:
                ohi |= np.uint64(1) << np.uint64(v - 64)
    for i in range(64, 83):
        if (mhi >> np.uint64(i - 64)) & np.uint64(1):
            v = W[i]
            if v < 64:
                olo |= np.uint64(1) << np.uint64(v)
            else:
                ohi |= np.uint64(1) << np.uint64(v - 64)
    return olo, ohi


@njit
def is_sing(lo, hi):
    if hi == np.uint64(0):
        return lo != np.uint64(0) and (lo & (lo - np.uint64(1))) == np.uint64(0)
    elif lo == np.uint64(0):
        return (hi & (hi - np.uint64(1))) == np.uint64(0)
    return False


@njit
def propagate_f(f_u, f_v, W, invW, dlo, dhi):
    nf = len(f_u)
    changed = True
    while changed:
        changed = False
        for i in range(nf):
            u = f_u[i]
            v = f_v[i]
            mlo, mhi = apply_perm_mask(W, dlo[u], dhi[u])
            nl = dlo[v] & mlo
            nh = dhi[v] & mhi
            if (nl | nh) == np.uint64(0):
                return False
            if nl != dlo[v] or nh != dhi[v]:
                dlo[v] = nl
                dhi[v] = nh
                changed = True
            mlo2, mhi2 = apply_perm_mask(invW, dlo[v], dhi[v])
            nl2 = dlo[u] & mlo2
            nh2 = dhi[u] & mhi2
            if (nl2 | nh2) == np.uint64(0):
                return False
            if nl2 != dlo[u] or nh2 != dhi[u]:
                dlo[u] = nl2
                dhi[u] = nh2
                changed = True
        # Singleton distinctness + arc consistency removal
        usl = np.uint64(0)
        ush = np.uint64(0)
        for k in range(83):
            if is_sing(dlo[k], dhi[k]):
                if ((usl & dlo[k]) | (ush & dhi[k])) != np.uint64(0):
                    return False
                usl |= dlo[k]
                ush |= dhi[k]
        if (usl | ush) != np.uint64(0):
            for k in range(83):
                if not is_sing(dlo[k], dhi[k]):
                    nl = dlo[k] & ~usl
                    nh = dhi[k] & ~ush
                    if (nl | nh) == np.uint64(0):
                        return False
                    if nl != dlo[k] or nh != dhi[k]:
                        dlo[k] = nl
                        dhi[k] = nh
                        changed = True
    return True


@njit
def check_e2_coupled(e2_seq, f35_u, f35_v, f5_u, f5_v, b23, w1_lo, w1_hi, A, B, olo, ohi, no_adj, max_wlen):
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
        if bt == 1:
            v = W23[0]
            ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
            ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
        else:
            ilo, ihi = apply_perm_mask(W23, olo, ohi)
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
        c = e2_seq[t]
        slo[d] = dom_lo[c]
        shi[d] = dom_hi[c]
        if bit == 1:
            v = Ws[d, 0]
            ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
            ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
        else:
            ilo, ihi = apply_perm_mask(Ws[d], olo, ohi)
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
                if bk == 1:
                    v = W_ext[0]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_ext, olo, ohi)
                ed_lo[ck] &= ilo
                ed_hi[ck] &= ihi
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
            if ok and propagate_f(f35_u, f35_v, Ws[12], invW35, ed_lo, ed_hi):
                return 1
            dom_lo[c] = slo[d]
            dom_hi[c] = shi[d]
        else:
            d += 1
            ch[d] = 0
    return 0


@njit
def check_single_passage_dfs(seq, L, A, B, olo, ohi, no_adj, max_wlen, node_cap):
    """Independent Cluster-2 exact DFS check on a single passage of length L (e.g. E4[68:101], L=33)."""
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
        if bit == 1:
            v = Ws[t, 0]
            ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
            ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
        else:
            ilo, ihi = apply_perm_mask(Ws[t], olo, ohi)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        ul = us_lo[t]
        uh = us_hi[t]
        if is_sing(nlo, nhi) and not is_sing(slo[t], shi[t]):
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
def solve_rule_stage1(w1_seq, e2_seq, f30_u, f30_v, f35_u, f35_v, f5_u, f5_v, A, B, olo, ohi, no_adj, max_wlen, node_cap):
    """Returns: 0 = exact NO, 1 = Stage-1 SAT (needs Stage-2), -1 = CAP (UNKNOWN)."""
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
        if bit == 1:
            v = Ws[t, 0]
            ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
            ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
        else:
            ilo, ihi = apply_perm_mask(Ws[t], olo, ohi)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        ul = us_lo[t]
        uh = us_hi[t]
        if is_sing(nlo, nhi) and not is_sing(slo[t], shi[t]):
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
                if bk == 1:
                    v = W_ext[0]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_ext, olo, ohi)
                ed_lo[ck] &= ilo
                ed_hi[ck] &= ihi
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
            if ok and propagate_f(f30_u, f30_v, Ws[30], invW30, ed_lo, ed_hi):
                if check_e2_coupled(e2_seq, f35_u, f35_v, f5_u, f5_v, b[:23], ed_lo, ed_hi, A, B, olo, ohi, no_adj, max_wlen) > 0:
                    return 1
            dom_lo[c] = slo[t]
            dom_hi[c] = shi[t]
        else:
            t += 1
            ch[t] = 0
    return 0


@njit
def check_backward_w1(w1_full, start_pos, dlo0, dhi0, first_bit, A, B, olo, ohi, no_adj, max_wlen, node_cap):
    """Exact alignment-free backward DFS from start_pos-1 down to pos 1 (body start) on W1 itself."""
    invA = np.empty(83, dtype=np.int32)
    invB = np.empty(83, dtype=np.int32)
    for k in range(83):
        invA[A[k]] = k
        invB[B[k]] = k
    depth_max = start_pos - 1  # pos start_pos-1 down to 1 -> depth_max steps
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
        # W_prev = W_cur o G(bit)^-1
        if bit == 1:
            for k in range(83):
                Ws[d + 1, k] = Ws[d, invB[k]]
            v = Ws[d + 1, 0]
            ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
            ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            wl[d + 1] = 0
        else:
            for k in range(83):
                Ws[d + 1, k] = Ws[d, invA[k]]
            ilo, ihi = apply_perm_mask(Ws[d + 1], olo, ohi)
            wl[d + 1] = wl[d] + 1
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
def solve_ext_stage2(w1_full, w1_ext, e2_ext, f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v, A, B, olo, ohi, no_adj, max_wlen, node_cap):
    """Stage-2 exact coupled verifier: full W1[33:96] + E2[39:106] + alignment-free backward W1[1:33] replay."""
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
        if bit == 1:
            v = Ws[t, 0]
            ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
            ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
        else:
            ilo, ihi = apply_perm_mask(Ws[t], olo, ohi)
        nlo = dom_lo[c] & ilo
        nhi = dom_hi[c] & ihi
        if (nlo | nhi) == np.uint64(0):
            continue
        ul = us_lo[t]
        uh = us_hi[t]
        if is_sing(nlo, nhi) and not is_sing(slo[t], shi[t]):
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
                if bk == 1:
                    v = W_ext[0]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_ext, olo, ohi)
                ed_lo[ck] &= ilo
                ed_hi[ck] &= ihi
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
            if ok and propagate_f(f30x_u, f30x_v, Ws[30], invW30, ed_lo, ed_hi):
                G0 = B if b[0] == 1 else A
                invG0 = np.empty(83, dtype=np.int32)
                for j in range(83):
                    invG0[G0[j]] = j
                ed34_lo = np.empty(83, dtype=np.uint64)
                ed34_hi = np.empty(83, dtype=np.uint64)
                for j in range(83):
                    ed34_lo[j], ed34_hi[j] = apply_perm_mask(invG0, ed_lo[j], ed_hi[j])
                if check_e2_coupled(e2_ext, f35x_u, f35x_v, f5x_u, f5x_v, b[1:24], ed34_lo, ed34_hi, A, B, olo, ohi, no_adj, max_wlen) > 0:
                    # Alignment-free backward W1[1:33] verification!
                    rb = check_backward_w1(w1_full, 33, ed_lo, ed_hi, b[0], A, B, olo, ohi, no_adj, max_wlen, 30000)
                    if rb == 1:
                        return 1
                    elif rb == -1:
                        saw_cap = True
            dom_lo[c] = slo[t]
            dom_hi[c] = shi[t]
        else:
            t += 1
            ch[t] = 0
    return -1 if saw_cap else 0


@njit(parallel=True)
def sweep_batch(w1_full, w1_seq, e2_seq, w1_ext, e2_ext, e4_seq, e5_seq,
                f30_u, f30_v, f35_u, f35_v, f5_u, f5_v,
                f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v,
                taus, strides, olo, ohi, no_adj, max_wlen, node_cap):
    n_tau = taus.shape[0]
    n_s = len(strides)
    tot = n_tau * n_s
    res = np.zeros(tot, dtype=np.int8)  # 0=NO_S1, 1=SAT_ALL, 2=NO_S2, -1=CAP
    for idx in prange(tot):
        ti = idx // n_s
        si = idx % n_s
        S = strides[si]
        A = np.empty(83, dtype=np.int32)
        B = np.empty(83, dtype=np.int32)
        for k in range(83):
            A[k] = (k + S) % 83
        for k in range(83):
            B[k] = A[taus[ti, k]]

        r1 = solve_rule_stage1(w1_seq, e2_seq, f30_u, f30_v, f35_u, f35_v, f5_u, f5_v,
                               A, B, olo, ohi, no_adj, max_wlen, 8000)
        if r1 == 0:
            res[idx] = 0
            continue
        r_e5 = check_single_passage_dfs(e5_seq, 33, A, B, olo, ohi, no_adj, max_wlen, 12000)
        if r_e5 == 0:
            res[idx] = 2
            continue
        r_e4 = check_single_passage_dfs(e4_seq, 33, A, B, olo, ohi, no_adj, max_wlen, 20000)
        if r_e4 == 0:
            res[idx] = 2
            continue

        if r1 == -1:
            r1 = solve_rule_stage1(w1_seq, e2_seq, f30_u, f30_v, f35_u, f35_v, f5_u, f5_v,
                                   A, B, olo, ohi, no_adj, max_wlen, node_cap)
            if r1 == 0:
                res[idx] = 0
                continue
            if r1 == -1:
                if r_e4 == -1:
                    r_e4 = check_single_passage_dfs(e4_seq, 33, A, B, olo, ohi, no_adj, max_wlen, node_cap)
                    if r_e4 == 0:
                        res[idx] = 2
                        continue
                res[idx] = -1
                continue

        # Step 2: full Cluster-1 (W1[33:96] + E2[39:106] + backward W1[1:33]) + E4 & E5!
        r2 = solve_ext_stage2(w1_full, w1_ext, e2_ext, f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v,
                              A, B, olo, ohi, no_adj, max_wlen, node_cap)
        if r2 == 0:
            res[idx] = 2
            continue
        if r2 == -1:
            res[idx] = -1
            continue
        if r_e4 == -1:
            r_e4 = check_single_passage_dfs(e4_seq, 33, A, B, olo, ohi, no_adj, max_wlen, node_cap)
            if r_e4 == 0:
                res[idx] = 2
                continue
        if r_e5 == -1:
            r_e5 = check_single_passage_dfs(e5_seq, 33, A, B, olo, ohi, no_adj, max_wlen, node_cap)
            if r_e5 == 0:
                res[idx] = 2
                continue
        if r_e4 == 1 and r_e5 == 1:
            res[idx] = 1
        else:
            res[idx] = -1
    return res


# ---------- Build Partial-Perturbation Tau Library ----------

def shift_tau(base, off):
    out = np.empty(83, dtype=np.int32)
    for x in range(83):
        out[(x + off) % 83] = (int(base[x]) + off) % 83
    return out


def build_tau_library():
    seen = set()
    families = {}

    def add_tau(fam, arr):
        t = tuple(int(x) for x in arr)
        # Skip identity (commutes with A -> refuted!)
        if t == tuple(range(83)):
            return
        if t in seen:
            return
        seen.add(t)
        families.setdefault(fam, []).append(arr.astype(np.int32))

    # 1. POP_INS: pop(off), insert((off+d)%83), |d| in 2..40, ALL 83 offsets
    for d in list(range(2, 41)) + list(range(-40, -1)):
        lst = list(range(83))
        if d > 0:
            v = lst.pop(0)
            lst.insert(d, v)
        else:
            v = lst.pop(-d)
            lst.insert(0, v)
        base = np.array(lst, dtype=np.int32)
        for off in range(83):
            add_tau("POP_INS", shift_tau(base, off))

    # 2. SUB_REV: reverse(off..off+k-1), k=3..42, ALL 83 offsets
    for k in range(3, 43):
        base = np.arange(83, dtype=np.int32)
        base[:k] = base[:k][::-1]
        for off in range(83):
            add_tau("SUB_REV", shift_tau(base, off))

    # 3. SUB_ROT: sub_rotate(off..off+k-1, r), k=3..25, r=2..k-2
    for k in range(3, 26):
        offs = range(83) if k <= 14 else (0, 1, 10, 20, 30, 41, 60, 82)
        for r in range(2, k - 1):
            base = np.arange(83, dtype=np.int32)
            base[:k] = np.roll(base[:k], r)
            for off in offs:
                add_tau("SUB_ROT", shift_tau(base, off))

    # 4. BLOCK_SWAP: swap(off..off+m-1 <-> off+m..off+2m-1), m=2..20, ALL 83 offsets
    for m in range(2, 21):
        base = np.arange(83, dtype=np.int32)
        base[:m], base[m : 2 * m] = base[m : 2 * m].copy(), base[:m].copy()
        for off in range(83):
            add_tau("BLOCK_SWAP", shift_tau(base, off))

    # 5. PART_FARO: out-faro and in-faro on off..off+k-1, even k=4..42, ALL 83 offsets
    for k in range(4, 43, 2):
        h = k // 2
        for mode in (0, 1):
            base = np.arange(83, dtype=np.int32)
            sub = []
            for i in range(h):
                if mode == 0:
                    sub.extend([i, h + i])
                else:
                    sub.extend([h + i, i])
            base[:k] = sub
            for off in range(83):
                add_tau("PART_FARO", shift_tau(base, off))

    # 6. K_SWAPS: m disjoint swaps (m=2,3,4,6,8,10,12,16), adjacent/opposite/strided, ALL 83 offsets
    for m in (2, 3, 4, 6, 8, 10, 12, 16):
        # 6a. Adjacent pairs (0,1)(2,3)...
        b1 = np.arange(83, dtype=np.int32)
        for j in range(m):
            b1[2 * j], b1[2 * j + 1] = b1[2 * j + 1], b1[2 * j]
        for off in range(83):
            add_tau("K_SWAPS", shift_tau(b1, off))
        # 6b. Opposite pairs (0,m)(1,m+1)... (if 2m<=83)
        b2 = np.arange(83, dtype=np.int32)
        for j in range(m):
            b2[j], b2[m + j] = b2[m + j], b2[j]
        for off in range(83):
            add_tau("K_SWAPS", shift_tau(b2, off))
        # 6c. Strided pairs (j*step, (j*step+gap)%83)
        for step, gap in ((3, 1), (4, 2), (5, 2), (2, 41)):
            if m * step < 83:
                b3 = np.arange(83, dtype=np.int32)
                used = set()
                ok = True
                for j in range(m):
                    u = (j * step) % 83
                    v = (u + gap) % 83
                    if u in used or v in used or u == v:
                        ok = False
                        break
                    used.add(u)
                    used.add(v)
                    b3[u], b3[v] = b3[v], b3[u]
                if ok:
                    for off in range(83):
                        add_tau("K_SWAPS", shift_tau(b3, off))

    # 7. CYCLES3: ALL 6,642 3-cycles (0, a, b) containing slot 0!
    for a in range(1, 83):
        for b in range(1, 83):
            if a == b:
                continue
            arr = np.arange(83, dtype=np.int32)
            arr[0] = a
            arr[a] = b
            arr[b] = 0
            add_tau("CYCLES3", arr)

    return families


def run_planted_controls(families):
    ctrl_specs = [
        ("K27_POP_INS", 27, 27, families["POP_INS"][50], True),
        ("K27_SUB_REV", 27, 31, families["SUB_REV"][200], True),
        ("K27_NOADJ_F", 27, 29, families["SUB_ROT"][100], False),
        ("K29_BLOCK_SWAP", 29, 29, families["BLOCK_SWAP"][100], True),
        ("K29_PART_FARO", 29, 35, families["PART_FARO"][300], True),
        ("K29_NOADJ_F", 29, 33, families["K_SWAPS"][50], False),
        ("K32_K_SWAPS", 32, 32, families["K_SWAPS"][400], True),
        ("K32_CYCLES3", 32, 37, families["CYCLES3"][1234], True),
        ("K37_SUB_REV", 37, 37, families["SUB_REV"][500], True),
        ("K37_PART_FARO", 37, 41, families["PART_FARO"][600], True),
        ("K41_POP_INS", 41, 41, families["POP_INS"][200], True),
        ("K41_SUB_REV", 41, 41, families["SUB_REV"][1000], True),
    ]
    results = []
    for ci, (name, K, S, tau, no_adj) in enumerate(ctrl_specs):
        rng = np.random.default_rng(202610 + ci * 17)
        A = np.array([(i + S) % 83 for i in range(83)], dtype=np.int32)
        B = A[tau]
        slots_o = list(range(1, K))
        olo, ohi = make_mask(slots_o)

        def gen_pt_word(L, prev_wl=0, prev_sp=False):
            p = np.zeros(L, dtype=np.int32)
            wl = prev_wl
            psp = prev_sp
            for i in range(L):
                if (not (no_adj and psp)) and (wl >= 9 or (wl >= 3 and rng.random() < 0.25) or ((not no_adj) and rng.random() < 0.18)):
                    p[i] = 0
                    wl = 0
                    psp = True
                else:
                    p[i] = slots_o[int(rng.integers(0, len(slots_o)))]
                    wl += 1
                    psp = False
            return p, wl, psp

        p_sh, wl0, psp0 = gen_pt_word(23)
        pw1_tail, _, _ = gen_pt_word(7, wl0, psp0)
        pe2_tail, _, _ = gen_pt_word(12, wl0, psp0)
        pw1 = np.zeros(56, dtype=np.int32)
        pw1[:23] = p_sh
        pw1[23:30] = pw1_tail
        pw1[30:56] = pw1[:26]
        pe2 = np.zeros(59, dtype=np.int32)
        pe2[:23] = p_sh
        pe2[23:35] = pe2_tail
        pe2[35:59] = pe2[:24]
        pe4, _, _ = gen_pt_word(33)
        pe5, _, _ = gen_pt_word(33)

        def enc(pt):
            D = rng.permutation(83).astype(np.int32)
            out = np.empty(len(pt), dtype=np.int32)
            for i in range(len(pt)):
                out[i] = D[pt[i]]
                D = D[B] if pt[i] == 0 else D[A]
            return out

        cw1 = enc(pw1)
        ce2 = enc(pe2)
        ce4 = enc(pe4)
        ce5 = enc(pe5)
        u30, v30 = uniq_pairs(cw1[:26], cw1[30:56])
        u35, v35 = uniq_pairs(ce2[:24], ce2[35:59])
        u5, v5 = uniq_pairs(cw1[:23], ce2[:23])

        # Also plant a 96-cell full W1 prefix+body to test check_backward_w1 & solve_ext_stage2 end-to-end!
        p_pref, wl_pr, psp_pr = gen_pt_word(33)
        p_w1_full = np.zeros(96, dtype=np.int32)
        p_w1_full[1:34] = p_pref
        # Ensure p_w1_full[33:96] has valid isomorph with p_w1_full[34:90]
        p_w1_full[33] = slots_o[0]
        p_w1_full[34:64] = pw1[:30]
        p_w1_full[63] = slots_o[0]
        p_w1_full[64:90] = pw1[:26]
        p_w1_full[90:96] = pw1[26:32]
        # Verify no_adj across 32->33->34 and 62->63->64
        p_w1_full[32] = slots_o[1]; p_w1_full[62] = slots_o[1]
        c_w1_full = np.zeros(96, dtype=np.int32)
        D_full = rng.permutation(83).astype(np.int32)
        for i in range(1, 96):
            c_w1_full[i] = D_full[p_w1_full[i]]
            D_full = D_full[B] if p_w1_full[i] == 0 else D_full[A]
        # Quick verify backward W1 from pos 33 with true D33!
        # (Start backward DFS from unrestricted domain + pos 33 pinned to true D33)
        r_bk = check_backward_w1(c_w1_full, 33, np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64),
                                 np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64), 0, A, B, olo, ohi, no_adj, 12, 200000)

        r1 = solve_rule_stage1(cw1, ce2, u30, v30, u35, v35, u5, v5, A, B, olo, ohi, no_adj, 12, 2000000)
        r2a = check_single_passage_dfs(ce4, 33, A, B, olo, ohi, no_adj, 12, 2000000)
        r2b = check_single_passage_dfs(ce5, 33, A, B, olo, ohi, no_adj, 12, 2000000)
        passed = (r1 == 1 and r2a == 1 and r2b == 1 and r_bk == 1)
        assert passed, f"CONTROL FAILED: {name} r1={r1} r2a={r2a} r2b={r2b} r_bk={r_bk}"
        results.append({"name": name, "K": K, "S": S, "no_adj": no_adj, "r1": int(r1), "r2a": int(r2a), "r2b": int(r2b), "r_bk": int(r_bk), "pass": True})
    return results


def main():
    t_all = time.time()
    corp = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    seqs = corp["full"]
    w1_full = np.array(seqs["W1"], dtype=np.int32)
    w1_seq = np.array(seqs["W1"][34:90], dtype=np.int32)
    e2_seq = np.array(seqs["E2"][39:98], dtype=np.int32)
    w1_ext = np.array(seqs["W1"][33:96], dtype=np.int32)   # 63 cells: [0..32]<->[30..62]
    e2_ext = np.array(seqs["E2"][39:106], dtype=np.int32)  # 67 cells: [0..31]<->[35..66]
    e4_seq = np.array(seqs["E4"][68:101], dtype=np.int32)
    e5_seq = np.array(seqs["E5"][33:66], dtype=np.int32)
    f30_u, f30_v = uniq_pairs(w1_seq[:26], w1_seq[30:56])
    f35_u, f35_v = uniq_pairs(e2_seq[:24], e2_seq[35:59])
    f5_u, f5_v = uniq_pairs(w1_seq[:23], e2_seq[:23])
    f30x_u, f30x_v = uniq_pairs(w1_ext[:33], w1_ext[30:63])
    f35x_u, f35x_v = uniq_pairs(e2_ext[:32], e2_ext[35:67])
    f5x_u, f5x_v = uniq_pairs(w1_ext[1:24], e2_ext[:23])

    families = build_tau_library()
    fam_counts = {k: len(v) for k, v in families.items()}
    total_taus = sum(fam_counts.values())
    print(f"Built {total_taus} unique partial-perturbation taus across 7 families: {fam_counts}", flush=True)

    # Mandatory controls
    t0 = time.time()
    ctrl_res = run_planted_controls(families)
    print(f"Mandatory planted arbitrary-P0 controls: {len(ctrl_res)}/{len(ctrl_res)} PASS [{time.time()-t0:.2f}s]", flush=True)

    # Stack all taus with family tags
    all_taus_list = []
    tau_fam_id = []
    fam_names = list(families.keys())
    for fi, fn in enumerate(fam_names):
        for arr in families[fn]:
            all_taus_list.append(arr)
            tau_fam_id.append(fi)
    all_taus = np.array(all_taus_list, dtype=np.int32)
    tau_fam_id = np.array(tau_fam_id, dtype=np.int32)

    # Sweep configurations: (label, K, strides, no_adj, max_wlen, node_cap)
    configs = [
        ("K27_NOADJ_T", 27, np.arange(27, 42, dtype=np.int32), True, 12, 60000),
        ("K29_FINN_T",  29, np.arange(29, 42, dtype=np.int32), True, 12, 60000),
        ("K32_PUNC_T",  32, np.arange(32, 42, dtype=np.int32), True, 12, 60000),
        ("K41_CEIL_T",  41, np.array([41], dtype=np.int32),    True, 12, 100000),
        ("K27_NOADJ_F", 27, np.array([27, 31, 37, 41], dtype=np.int32), False, 12, 60000),
    ]

    # Verify all taus are bijections
    for ti in range(all_taus.shape[0]):
        assert len(set(all_taus[ti].tolist())) == 83

    summary = {}
    grand_total = 0
    grand_no = 0
    grand_sat = 0
    grand_cap = 0
    sat_hits = []

    for label, K, strides, no_adj, max_wlen, cap in configs:
        t0 = time.time()
        olo, ohi = make_mask(list(range(1, K)))
        n_s = len(strides)
        res_all = np.empty(all_taus.shape[0] * n_s, dtype=np.int8)
        for si, S in enumerate(strides):
            ts = time.time()
            r_s = sweep_batch(w1_full, w1_seq, e2_seq, w1_ext, e2_ext, e4_seq, e5_seq,
                              f30_u, f30_v, f35_u, f35_v, f5_u, f5_v,
                              f30x_u, f30x_v, f35x_u, f35x_v, f5x_u, f5x_v,
                              all_taus, np.array([S], dtype=np.int32), olo, ohi, no_adj, max_wlen, cap)
            res_all[si::n_s] = r_s
            s_no = int(np.sum((r_s == 0) | (r_s == 2)))
            s_sat = int(np.sum(r_s == 1))
            s_cap = int(np.sum(r_s == -1))
            print(f"    [{label} S={int(S):2d}] NO={s_no:5d}/{len(r_s)} SAT={s_sat:3d} CAP={s_cap:4d} [{time.time()-ts:.2f}s]", flush=True)
        res = res_all
        n_tot = len(res)
        n_no_s1 = int(np.sum(res == 0))
        n_no_s2 = int(np.sum(res == 2))
        n_no = n_no_s1 + n_no_s2
        n_sat = int(np.sum(res == 1))
        n_cap = int(np.sum(res == -1))
        dt = time.time() - t0
        grand_total += n_tot
        grand_no += n_no
        grand_sat += n_sat
        grand_cap += n_cap

        n_s = len(strides)
        by_fam = {}
        for fi, fn in enumerate(fam_names):
            mask_f = np.repeat(tau_fam_id == fi, n_s)
            rf = res[mask_f]
            by_fam[fn] = {
                "total": int(len(rf)),
                "no": int(np.sum((rf == 0) | (rf == 2))),
                "sat": int(np.sum(rf == 1)),
                "cap": int(np.sum(rf == -1)),
            }
        if n_sat > 0:
            idxs = np.where(res == 1)[0][:25]
            for idx in idxs:
                ti = int(idx // n_s)
                si = int(idx % n_s)
                sat_hits.append({
                    "config": label,
                    "K": K,
                    "S": int(strides[si]),
                    "family": fam_names[int(tau_fam_id[ti])],
                    "tau_idx": ti,
                    "tau_sha256": hashlib.sha256(all_taus[ti].tobytes()).hexdigest()[:16],
                })

        summary[label] = {
            "K": K,
            "strides": [int(s) for s in strides],
            "no_adj": no_adj,
            "total": n_tot,
            "no_stage1": n_no_s1,
            "no_stage2": n_no_s2,
            "exact_no": n_no,
            "sat_both": n_sat,
            "cap_unknown": n_cap,
            "elapsed_s": round(dt, 2),
            "by_family": by_fam,
        }
        print(f"  {label:12s} ({n_tot:7d} rules): NO={n_no:7d} (S1={n_no_s1}, S2={n_no_s2}) | SAT={n_sat:4d} | CAP={n_cap:5d} [{dt:.2f}s]", flush=True)

    elapsed = round(time.time() - t_all, 2)
    out = {
        "experiment_id": "N2305",
        "title": "Exact Arbitrary-P0 Coupled Cluster-1+2 Search of Partial-Perturbation (k=3..42) 2-Class Right-Action GAKs",
        "corpus_sha256": sha256_file(CORPUS_PATH),
        "script_sha256": sha256_file(SCRIPT_PATH),
        "coordinates": "zero-based, header-inclusive, half-open [start:end)",
        "elapsed_sec": elapsed,
        "total_unique_taus": total_taus,
        "tau_family_counts": fam_counts,
        "controls": ctrl_res,
        "grand_totals": {
            "rules_tested": grand_total,
            "exact_no": grand_no,
            "sat_both": grand_sat,
            "cap_unknown": grand_cap,
            "pct_exact_no": round(grand_no / grand_total * 100.0, 4),
        },
        "configs": summary,
        "sat_hits_sample": sat_hits[:50],
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\n=== N2305 DONE in {elapsed}s: {grand_no}/{grand_total} ({grand_no/grand_total*100:.4f}%) exact NO | SAT={grand_sat} | CAP={grand_cap} ===", flush=True)


if __name__ == "__main__":
    main()
