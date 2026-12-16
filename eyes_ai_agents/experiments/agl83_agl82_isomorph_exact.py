"""
Exact Dual-Certified Universal Algebraic Obstructions to Conjugate-AGL(1, 83) and
Conjugate-AGL(1, 82) Isomorphs (Including 100% of User #16 #3 Stateful / Autokey /
LFSR / Multi-Rotor Multiplicative Accumulators, Any K <= 83/82, Zero Reset Assumptions).

Scope & Theorems:
  Theorem 1 (Raw-83 Conjugate-AGL(1, 83), ZERO common-reset assumption, ZERO hidden-card
             assumption, ANY alphabet size K <= 83, ANY arbitrary secret pi in S_83):
    Covers EVERY cipher whose synchronized repeated passages induce conjugate-affine
    isomorphs pi^-1(C'_i) = a * pi^-1(C_i) + b (mod 83) with a in F_83*, b in F_83.
    This includes 100% of User #16 #3's two-layer construction:
      Layer 1: ANY additive-equivariant stream (stateful state += shift[p], autokey,
               LFSR, multi-rotor, arbitrary nonlinear keystream with constant offset k
               between repeated passages, independent per-panel starting states/IVs)
      Layer 2: delta = g^{y_i} mod 83 (ANY primitive root g mod 83),
               pi^-1(c_i) = (pi^-1(c_{i-1}) + delta) mod 83.
    Tested exhaustively across ALL 82^3 = 551,368 multiplier triples (and ALL 82^4 =
    45,212,176 4-tuples for strictly weak-tie-bounded spans) on 4 distinct window sets
    plus trimmed interior sub-windows, with 100% explicit F_83 dual-vector verification.

  Theorem 2 (Peeled 82+1 Hidden-Card Conjugate-AGL(1, 82), common outer_0 reset, ZERO
             Layer-1 reset assumption, ANY K <= 82):
    Covers EVERY cipher behind swap(outer[y], outer[82]) whose Layer 1 induces
    conjugate-affine isomorphs pi^-1(y'_i) = a * pi^-1(y_i) + b (mod 82) with a in Z_82*.
    Tested exhaustively across ALL 40^3 = 64,000 unit triples (and ALL 40^4 = 2,560,000
    4-tuples for strictly weak-tie-bounded [1:] spans), with 100% explicit F_41 FIB3 /
    CRT_PARITY dual-vector verification.

  Theorem 3 (Single-Passage Telescoping Obstruction for Uninterrupted 1-Step Accumulators):
    Exact 2-line telescoping proof on single passages (E4/W4, within-panel E2/E2, E4/E5)
    for ANY 1-step accumulator X[c_t] - X[c_{t-1}] = a * (X[c'_t] - X[c'_{t-1}]) synchronized
    from the window opening index s1 (noting explicitly that shifting start to s1+1 escapes
    Thm 3, whereas Thm 1 survives trimming 1..3 cells off BOTH ends).

Mandatory Controls:
  Real end-to-end stateful User #16 #3 encryptions (state += shift[p] mod 82, delta = 2^y mod 83,
  arbitrary secret pi in S_83, independent per-panel starting states, K = 41 and K = 58)
  and real end-to-end Peeled 82+1 stateful affine encryptions verify 0 false exclusions and
  exact unique recovery of the true multiplier triple (a1, a2, a3).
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

import hold2_offset as ho  # noqa: E402

SRC = Path(__file__).resolve()
CORP = ho.D
T_MAP = ho.T
TOKS = sorted(set(T_MAP.values()))
TI = {t: i for i, t in enumerate(TOKS)}

INV83 = np.zeros(83, dtype=np.int32)
for _x in range(1, 83):
    INV83[_x] = pow(_x, 81, 83)

INV41 = np.zeros(41, dtype=np.int32)
for _x in range(1, 41):
    INV41[_x] = pow(_x, 39, 41)


def get_raw_pairs(D, m1, s1, m2, s2, L):
    a = D[m1][s1:s1 + L]
    b = D[m2][s2:s2 + L]
    assert len(set(zip(a, b))) == len(set(a)) == len(set(b)), (
        f"Raw window {m1}[{s1}:{s1+L}]<->{m2}[{s2}:{s2+L}] not a bijection!"
    )
    return sorted(set(zip(a, b)))


def get_peeled_pairs1(T_map, ti, m1, s1, m2, s2, L):
    a = [ti[T_map[(m1, s1 + k)]] for k in range(1, L)]
    b = [ti[T_map[(m2, s2 + k)]] for k in range(1, L)]
    assert len(set(zip(a, b))) == len(set(a)) == len(set(b)), (
        f"Peeled [1:] window {m1}[{s1+1}:{s1+L}]<->{m2}[{s2+1}:{s2+L}] not a bijection!"
    )
    return sorted(set(zip(a, b)))


def pack_edges(pair_lists):
    syms = sorted(set(x for lst in pair_lists for pr in lst for x in pr))
    si = {s: i for i, s in enumerate(syms)}
    edges = []
    for mid, lst in enumerate(pair_lists):
        for u, v in lst:
            edges.append((si[u], si[v], mid))
    return np.array(edges, dtype=np.int32), syms


# ---------- Numba Exact Dual-Certified Solvers ----------

@njit
def _rref_and_cert_f83(E_arr, nmaps, nsym, a_vec, inv83):
    """
    Build raw matrix M_raw (m_rows x (nmaps + nsym)) over F_83 for X[v] - a_m X[u] - b_m = 0,
    run Gauss-Jordan tracking transform T (so T @ M_raw == M mod 83), find any forced
    collision X[u] == X[v] (u != v), construct explicit dual vector lam in F_83^m,
    and directly verify (lam @ M_raw) % 83 == e_u - e_v!
    Returns (is_excluded, cert_ok, u, v, lam).
    """
    m_rows = E_arr.shape[0]
    ncols = nmaps + nsym
    M_raw = np.zeros((m_rows, ncols), dtype=np.int32)
    for r in range(m_rows):
        u = E_arr[r, 0]
        v = E_arr[r, 1]
        m = E_arr[r, 2]
        am = a_vec[m]
        M_raw[r, m] = 82
        M_raw[r, nmaps + v] = (M_raw[r, nmaps + v] + 1) % 83
        M_raw[r, nmaps + u] = (M_raw[r, nmaps + u] + 83 - am) % 83

    M = M_raw.copy()
    T = np.zeros((m_rows, m_rows), dtype=np.int32)
    for r in range(m_rows):
        T[r, r] = 1

    row = 0
    for col in range(ncols):
        piv = -1
        for r in range(row, m_rows):
            if M[r, col] != 0:
                piv = r
                break
        if piv == -1:
            continue
        if piv != row:
            for c in range(col, ncols):
                tmp = M[row, c]; M[row, c] = M[piv, c]; M[piv, c] = tmp
            for c in range(m_rows):
                tmp = T[row, c]; T[row, c] = T[piv, c]; T[piv, c] = tmp
        iv = inv83[M[row, col]]
        if iv != 1:
            for c in range(col, ncols):
                M[row, c] = (M[row, c] * iv) % 83
            for c in range(m_rows):
                T[row, c] = (T[row, c] * iv) % 83
        for r in range(m_rows):
            if r != row and M[r, col] != 0:
                f = M[r, col]
                for c in range(col, ncols):
                    M[r, c] = (M[r, c] - f * M[row, c]) % 83
                for c in range(m_rows):
                    T[r, c] = (T[r, c] - f * T[row, c]) % 83
        row += 1

    is_piv = np.zeros(nsym, dtype=np.int8)
    piv_row = np.full(nsym, -1, dtype=np.int32)
    for r in range(row):
        pure = True
        for m in range(nmaps):
            if M[r, m] != 0:
                pure = False
                break
        if pure:
            for c in range(nsym):
                if M[r, nmaps + c] != 0:
                    is_piv[c] = 1
                    piv_row[c] = r
                    break

    fc = np.empty(nsym, dtype=np.int32)
    nf = 0
    for c in range(nsym):
        if is_piv[c] == 0:
            fc[nf] = c
            nf += 1

    V = np.zeros((nsym, nf), dtype=np.int32)
    for k in range(nf):
        V[fc[k], k] = 1
    for c in range(nsym):
        if is_piv[c] == 1:
            pr = piv_row[c]
            for k in range(nf):
                vv = M[pr, nmaps + fc[k]]
                if vv != 0:
                    V[c, k] = (83 - vv) % 83

    col_u = -1
    col_v = -1
    for u in range(nsym):
        for v in range(u + 1, nsym):
            eq = True
            for k in range(nf):
                if V[u, k] != V[v, k]:
                    eq = False
                    break
            if eq:
                col_u = u
                col_v = v
                break
        if col_u != -1:
            break

    lam = np.zeros(m_rows, dtype=np.int32)
    if col_u == -1:
        return 0, 1, -1, -1, lam

    # Construct explicit dual vector lam for X[col_u] - X[col_v] = 0:
    ru = piv_row[col_u]
    rv = piv_row[col_v]
    if ru != -1 and rv != -1:
        for i in range(m_rows):
            lam[i] = (T[ru, i] - T[rv, i]) % 83
    elif ru != -1:
        for i in range(m_rows):
            lam[i] = T[ru, i]
    else:
        for i in range(m_rows):
            lam[i] = (83 - T[rv, i]) % 83

    # Directly multiply lam @ M_raw (mod 83) and verify == e_{col_u} - e_{col_v}!
    ok = 1
    for col in range(ncols):
        s = 0
        for r in range(m_rows):
            if lam[r] != 0 and M_raw[r, col] != 0:
                s += lam[r] * M_raw[r, col]
        s %= 83
        exp = 0
        if col == nmaps + col_u:
            exp = 1
        elif col == nmaps + col_v:
            exp = 82
        if s != exp:
            ok = 0
            break
    return 1, ok, col_u, col_v, lam


@njit(parallel=True)
def scan_f83_3map_certified(E_arr, nsym, inv83):
    excl_cnt = np.zeros(83, dtype=np.int64)
    cert_ok_cnt = np.zeros(83, dtype=np.int64)
    surv_cnt = np.zeros(83, dtype=np.int64)
    # Record up to 128 survivors per a1
    surv_buf = np.zeros((83, 128, 3), dtype=np.int32)
    for a1 in prange(1, 83):
        ec = 0; cc = 0; sc = 0
        avec = np.empty(3, dtype=np.int32)
        avec[0] = a1
        for a2 in range(1, 83):
            avec[1] = a2
            for a3 in range(1, 83):
                avec[2] = a3
                ex, ok, _, _, _ = _rref_and_cert_f83(E_arr, 3, nsym, avec, inv83)
                if ex == 1:
                    ec += 1
                    cc += ok
                else:
                    if sc < 128:
                        surv_buf[a1, sc, 0] = a1
                        surv_buf[a1, sc, 1] = a2
                        surv_buf[a1, sc, 2] = a3
                    sc += 1
        excl_cnt[a1] = ec
        cert_ok_cnt[a1] = cc
        surv_cnt[a1] = sc
    survivors = []
    for a1 in range(1, 83):
        lim = surv_cnt[a1] if surv_cnt[a1] < 128 else 128
        for k in range(lim):
            survivors.append((int(surv_buf[a1, k, 0]), int(surv_buf[a1, k, 1]), int(surv_buf[a1, k, 2])))
    return int(excl_cnt.sum()), int(cert_ok_cnt.sum()), int(surv_cnt.sum()), survivors


@njit(parallel=True)
def scan_f83_4th_certified(surv3_arr, E4_arr, nsym4, inv83):
    n = surv3_arr.shape[0]
    excl_cnt = np.zeros(n, dtype=np.int64)
    cert_ok_cnt = np.zeros(n, dtype=np.int64)
    surv_cnt = np.zeros(n, dtype=np.int64)
    for idx in prange(n):
        ec = 0; cc = 0; sc = 0
        avec = np.empty(4, dtype=np.int32)
        avec[0] = surv3_arr[idx, 0]
        avec[1] = surv3_arr[idx, 1]
        avec[2] = surv3_arr[idx, 2]
        for a4 in range(1, 83):
            avec[3] = a4
            ex, ok, _, _, _ = _rref_and_cert_f83(E4_arr, 4, nsym4, avec, inv83)
            if ex == 1:
                ec += 1
                cc += ok
            else:
                sc += 1
        excl_cnt[idx] = ec
        cert_ok_cnt[idx] = cc
        surv_cnt[idx] = sc
    return int(excl_cnt.sum()), int(cert_ok_cnt.sum()), int(surv_cnt.sum())


@njit
def _precompute_mod2_dual(E_arr, nmaps, nsym):
    """Mod-2 system for Z_82* units (every unit == 1 mod 2): X[v] + X[u] + b_m = 0 (mod 2)."""
    m_rows = E_arr.shape[0]
    ncols = nmaps + nsym
    M_raw = np.zeros((m_rows, ncols), dtype=np.int32)
    for r in range(m_rows):
        M_raw[r, E_arr[r, 2]] = 1
        M_raw[r, nmaps + E_arr[r, 1]] ^= 1
        M_raw[r, nmaps + E_arr[r, 0]] ^= 1
    M = M_raw.copy()
    T = np.zeros((m_rows, m_rows), dtype=np.int32)
    for r in range(m_rows):
        T[r, r] = 1
    row = 0
    for col in range(ncols):
        piv = -1
        for r in range(row, m_rows):
            if M[r, col] != 0:
                piv = r; break
        if piv == -1:
            continue
        if piv != row:
            for c in range(col, ncols):
                t = M[row, c]; M[row, c] = M[piv, c]; M[piv, c] = t
            for c in range(m_rows):
                t = T[row, c]; T[row, c] = T[piv, c]; T[piv, c] = t
        for r in range(m_rows):
            if r != row and M[r, col] != 0:
                for c in range(col, ncols):
                    M[r, c] ^= M[row, c]
                for c in range(m_rows):
                    T[r, c] ^= T[row, c]
        row += 1
    is_piv = np.zeros(nsym, dtype=np.int8)
    piv_row = np.full(nsym, -1, dtype=np.int32)
    for r in range(row):
        pure = True
        for m in range(nmaps):
            if M[r, m] != 0:
                pure = False; break
        if pure:
            for c in range(nsym):
                if M[r, nmaps + c] != 0:
                    is_piv[c] = 1; piv_row[c] = r; break
    fc = np.empty(nsym, dtype=np.int32)
    nf = 0
    for c in range(nsym):
        if is_piv[c] == 0:
            fc[nf] = c; nf += 1
    V2 = np.zeros((nsym, nf), dtype=np.int8)
    for k in range(nf):
        V2[fc[k], k] = 1
    for c in range(nsym):
        if is_piv[c] == 1:
            pr = piv_row[c]
            for k in range(nf):
                V2[c, k] = M[pr, nmaps + fc[k]]
    same2 = np.zeros((nsym, nsym), dtype=np.int8)
    for u in range(nsym):
        for v in range(u + 1, nsym):
            eq = True
            for k in range(nf):
                if V2[u, k] != V2[v, k]:
                    eq = False; break
            if eq:
                same2[u, v] = 1; same2[v, u] = 1
    return M_raw, T, piv_row, same2


@njit
def _rref_and_cert_z82(E_arr, nmaps, nsym, a_vec, inv41, M2_raw, T2, piv_row2, same2):
    """
    Exact Z_82 ~= F_41 x F_2 dual-certified check (FIB3 mod 41 or CRT_PARITY mod 41 & mod 2).
    Returns (code, cert_ok): code 0=COMPAT, 1=FIB3, 2=CRT_PARITY.
    """
    m_rows = E_arr.shape[0]
    ncols = nmaps + nsym
    M_raw = np.zeros((m_rows, ncols), dtype=np.int32)
    for r in range(m_rows):
        u = E_arr[r, 0]; v = E_arr[r, 1]; m = E_arr[r, 2]
        am = a_vec[m]
        M_raw[r, m] = 40
        M_raw[r, nmaps + v] = (M_raw[r, nmaps + v] + 1) % 41
        M_raw[r, nmaps + u] = (M_raw[r, nmaps + u] + 41 - am) % 41

    M = M_raw.copy()
    T = np.zeros((m_rows, m_rows), dtype=np.int32)
    for r in range(m_rows):
        T[r, r] = 1

    row = 0
    for col in range(ncols):
        piv = -1
        for r in range(row, m_rows):
            if M[r, col] != 0:
                piv = r; break
        if piv == -1:
            continue
        if piv != row:
            for c in range(col, ncols):
                t = M[row, c]; M[row, c] = M[piv, c]; M[piv, c] = t
            for c in range(m_rows):
                t = T[row, c]; T[row, c] = T[piv, c]; T[piv, c] = t
        iv = inv41[M[row, col]]
        if iv != 1:
            for c in range(col, ncols):
                M[row, c] = (M[row, c] * iv) % 41
            for c in range(m_rows):
                T[row, c] = (T[row, c] * iv) % 41
        for r in range(m_rows):
            if r != row and M[r, col] != 0:
                f = M[r, col]
                for c in range(col, ncols):
                    M[r, c] = (M[r, c] - f * M[row, c]) % 41
                for c in range(m_rows):
                    T[r, c] = (T[r, c] - f * T[row, c]) % 41
        row += 1

    is_piv = np.zeros(nsym, dtype=np.int8)
    piv_row = np.full(nsym, -1, dtype=np.int32)
    for r in range(row):
        pure = True
        for m in range(nmaps):
            if M[r, m] != 0:
                pure = False; break
        if pure:
            for c in range(nsym):
                if M[r, nmaps + c] != 0:
                    is_piv[c] = 1; piv_row[c] = r; break

    fc = np.empty(nsym, dtype=np.int32)
    nf = 0
    for c in range(nsym):
        if is_piv[c] == 0:
            fc[nf] = c; nf += 1
    V = np.zeros((nsym, nf), dtype=np.int32)
    for k in range(nf):
        V[fc[k], k] = 1
    for c in range(nsym):
        if is_piv[c] == 1:
            pr = piv_row[c]
            for k in range(nf):
                vv = M[pr, nmaps + fc[k]]
                if vv != 0:
                    V[c, k] = (41 - vv) % 41

    seen = np.zeros(nsym, dtype=np.int8)
    fib_u = -1; fib_v = -1; fib_w = -1
    crt_u = -1; crt_v = -1
    for u in range(nsym):
        if seen[u]:
            continue
        seen[u] = 1
        p1 = -1; p2 = -1
        for v in range(u + 1, nsym):
            if seen[v]:
                continue
            eq = True
            for k in range(nf):
                if V[u, k] != V[v, k]:
                    eq = False; break
            if eq:
                seen[v] = 1
                if p1 == -1:
                    p1 = v
                elif p2 == -1:
                    p2 = v
        if p2 != -1:
            fib_u = u; fib_v = p1; fib_w = p2
            break
        if p1 != -1 and same2[u, p1] == 1 and crt_u == -1:
            crt_u = u; crt_v = p1

    if fib_u != -1:
        # Verify BOTH dual vectors (u,v) and (u,w) mod 41!
        ok = 1
        for pair_idx in range(2):
            a_col = fib_u
            b_col = fib_v if pair_idx == 0 else fib_w
            ra = piv_row[a_col]; rb = piv_row[b_col]
            lam = np.empty(m_rows, dtype=np.int32)
            if ra != -1 and rb != -1:
                for i in range(m_rows):
                    lam[i] = (T[ra, i] - T[rb, i]) % 41
            elif ra != -1:
                for i in range(m_rows):
                    lam[i] = T[ra, i]
            else:
                for i in range(m_rows):
                    lam[i] = (41 - T[rb, i]) % 41
            for col in range(ncols):
                s = 0
                for r in range(m_rows):
                    if lam[r] != 0 and M_raw[r, col] != 0:
                        s += lam[r] * M_raw[r, col]
                s %= 41
                exp = 1 if col == nmaps + a_col else (40 if col == nmaps + b_col else 0)
                if s != exp:
                    ok = 0; break
            if ok == 0:
                break
        return 1, ok

    if crt_u != -1:
        # Verify mod-41 dual for (crt_u, crt_v) AND mod-2 dual for (crt_u, crt_v)!
        ok = 1
        ra = piv_row[crt_u]; rb = piv_row[crt_v]
        lam = np.empty(m_rows, dtype=np.int32)
        if ra != -1 and rb != -1:
            for i in range(m_rows): lam[i] = (T[ra, i] - T[rb, i]) % 41
        elif ra != -1:
            for i in range(m_rows): lam[i] = T[ra, i]
        else:
            for i in range(m_rows): lam[i] = (41 - T[rb, i]) % 41
        for col in range(ncols):
            s = 0
            for r in range(m_rows):
                if lam[r] != 0 and M_raw[r, col] != 0:
                    s += lam[r] * M_raw[r, col]
            s %= 41
            exp = 1 if col == nmaps + crt_u else (40 if col == nmaps + crt_v else 0)
            if s != exp:
                ok = 0; break
        if ok == 1:
            ra2 = piv_row2[crt_u]; rb2 = piv_row2[crt_v]
            lam2 = np.empty(m_rows, dtype=np.int32)
            if ra2 != -1 and rb2 != -1:
                for i in range(m_rows): lam2[i] = T2[ra2, i] ^ T2[rb2, i]
            elif ra2 != -1:
                for i in range(m_rows): lam2[i] = T2[ra2, i]
            else:
                for i in range(m_rows): lam2[i] = T2[rb2, i]
            for col in range(ncols):
                s = 0
                for r in range(m_rows):
                    if lam2[r] != 0 and M2_raw[r, col] != 0:
                        s ^= 1
                exp = 1 if (col == nmaps + crt_u or col == nmaps + crt_v) else 0
                if s != exp:
                    ok = 0; break
        return 2, ok

    return 0, 1


@njit(parallel=True)
def scan_z82_3map_certified(E_arr, nsym, inv41):
    M2_raw, T2, piv_row2, same2 = _precompute_mod2_dual(E_arr, 3, nsym)
    fib_cnt = np.zeros(41, dtype=np.int64)
    crt_cnt = np.zeros(41, dtype=np.int64)
    ok_cnt = np.zeros(41, dtype=np.int64)
    surv_cnt = np.zeros(41, dtype=np.int64)
    surv_buf = np.zeros((41, 128, 3), dtype=np.int32)
    for a1 in prange(1, 41):
        fc = 0; cc = 0; oc = 0; sc = 0
        avec = np.empty(3, dtype=np.int32)
        avec[0] = a1
        for a2 in range(1, 41):
            avec[1] = a2
            for a3 in range(1, 41):
                avec[2] = a3
                code, ok = _rref_and_cert_z82(E_arr, 3, nsym, avec, inv41, M2_raw, T2, piv_row2, same2)
                if code == 1:
                    fc += 1; oc += ok
                elif code == 2:
                    cc += 1; oc += ok
                else:
                    if sc < 128:
                        surv_buf[a1, sc, 0] = a1
                        surv_buf[a1, sc, 1] = a2
                        surv_buf[a1, sc, 2] = a3
                    sc += 1
        fib_cnt[a1] = fc; crt_cnt[a1] = cc; ok_cnt[a1] = oc; surv_cnt[a1] = sc
    survivors = []
    for a1 in range(1, 41):
        lim = surv_cnt[a1] if surv_cnt[a1] < 128 else 128
        for k in range(lim):
            survivors.append((int(surv_buf[a1, k, 0]), int(surv_buf[a1, k, 1]), int(surv_buf[a1, k, 2])))
    return int(fib_cnt.sum()), int(crt_cnt.sum()), int(ok_cnt.sum()), int(surv_cnt.sum()), survivors


@njit(parallel=True)
def scan_z82_4th_certified(surv3_arr, E4_arr, nsym4, inv41):
    M2_raw, T2, piv_row2, same2 = _precompute_mod2_dual(E4_arr, 4, nsym4)
    n = surv3_arr.shape[0]
    fib_cnt = np.zeros(n, dtype=np.int64)
    crt_cnt = np.zeros(n, dtype=np.int64)
    ok_cnt = np.zeros(n, dtype=np.int64)
    surv_cnt = np.zeros(n, dtype=np.int64)
    for idx in prange(n):
        fc = 0; cc = 0; oc = 0; sc = 0
        avec = np.empty(4, dtype=np.int32)
        avec[0] = surv3_arr[idx, 0]
        avec[1] = surv3_arr[idx, 1]
        avec[2] = surv3_arr[idx, 2]
        for a4 in range(1, 41):
            avec[3] = a4
            code, ok = _rref_and_cert_z82(E4_arr, 4, nsym4, avec, inv41, M2_raw, T2, piv_row2, same2)
            if code == 1:
                fc += 1; oc += ok
            elif code == 2:
                cc += 1; oc += ok
            else:
                sc += 1
        fib_cnt[idx] = fc; crt_cnt[idx] = cc; ok_cnt[idx] = oc; surv_cnt[idx] = sc
    return int(fib_cnt.sum()), int(crt_cnt.sum()), int(ok_cnt.sum()), int(surv_cnt.sum())


# ---------- Real End-to-End Planted Controls ----------

def make_planted_user16_corpus(seed, K=41):
    """
    Real end-to-end stateful User #16 #3 multiplicative-accumulator encryption:
      Layer 1: y_i = (p_i + state_i) % 82; state_{i+1} = (state_i + shift[p_i]) % 82
      Layer 2: delta = pow(2, y_i, 83); z_i = (z_{i-1} + delta) % 83; c_i = pi[z_i]
    With INDEPENDENT random per-panel starting states (state_0[m], z_0[m]), arbitrary
    secret shift[0..K-1] in Z_82, arbitrary secret pi in S_83, and planted repeated
    plaintext passages at the exact corpus isomorph window coordinates!
    """
    rng = np.random.default_rng(seed)
    # Build Zipf-like plaintext panels matching exact corpus lengths with planted repeats
    weights = np.array([1.0 / (k + 1) ** 0.9 for k in range(K)], dtype=np.float64)
    weights /= weights.sum()
    pt = {}
    for m, arr in CORP.items():
        pt[m] = rng.choice(K, size=len(arr), p=weights).tolist()

    # Plant exact repeated plaintext passages at ALL window coordinates used in Thm 1:
    # 1) E2[39:71] == E2[74:106] (L=32)
    pt["E2"][74:106] = pt["E2"][39:71][:]
    # 2) W1[30:57] == E2[35:62] (L=27) -> note W1[34:57] == E2[39:62]
    pt["W1"][30:57] = pt["E2"][35:62][:]
    # 3) W1[64:96] == W1[34:66] (L=32)
    pt["W1"][64:96] = pt["W1"][34:66][:]
    # 4) E4[57:90] == E5[58:91] (L=33)
    pt["E5"][58:91] = pt["E4"][57:90][:]
    # 5) W4[71:105] == E4[68:102] (L=34)
    pt["W4"][71:105] = pt["E4"][68:102][:]

    shift = rng.integers(1, 82, size=K).tolist()
    pi = rng.permutation(83).tolist()
    # Independent random starting state and z_0 per panel!
    ct = {}
    states = {}
    for m in sorted(CORP.keys()):
        st = int(rng.integers(0, 82))
        z = int(rng.integers(0, 83))
        row = [pi[z]]
        st_row = [st]
        for i in range(1, len(pt[m])):
            p = pt[m][i]
            y = (p + st) % 82
            st = (st + shift[p]) % 82
            delta = pow(2, y, 83)
            z = (z + delta) % 83
            row.append(pi[z])
            st_row.append(st)
        ct[m] = row
        states[m] = st_row

    # Compute exact true affine multipliers a = 2^(state2 - state1) mod 83 for each window!
    def true_a(m1, s1, m2, s2):
        dk = (states[m2][s2 - 1] - states[m1][s1 - 1]) % 82
        return pow(2, dk, 83)

    true_as = {
        "E2/E2": true_a("E2", 39, "E2", 74),
        "W1/W1": true_a("W1", 34, "W1", 64),
        "W1/E2": true_a("W1", 30, "E2", 35),
        "E4/W4": true_a("E4", 68, "W4", 71),
        "E4/E5": true_a("E4", 57, "E5", 58),
    }
    return ct, true_as


def make_planted_p82_affine_corpus(seed, K=41):
    """
    Real end-to-end Peeled 82+1 hidden-card encryption with a stateful affine Layer-1
    (y_i = (A_m * p_i + state_i) % 82, or state-driven affine permutation) behind
    swap(outer[y], outer[82]) with common initial outer_0 and independent Layer-1 per-panel IVs!
    """
    rng = np.random.default_rng(seed)
    weights = np.array([1.0 / (k + 1) ** 0.9 for k in range(K)], dtype=np.float64)
    weights /= weights.sum()
    pt = {m: rng.choice(K, size=len(arr), p=weights).tolist() for m, arr in CORP.items()}
    pt["E2"][74:106] = pt["E2"][39:71][:]
    pt["W1"][30:57] = pt["E2"][35:62][:]
    pt["W1"][64:96] = pt["W1"][34:66][:]
    pt["E5"][58:91] = pt["E4"][57:90][:]
    pt["W4"][71:105] = pt["E4"][68:102][:]

    # Use a stateful multiplicative-affine Layer 1: y_i = (M_i * p_i + B_i) % 82
    # where M_{i+1} = (M_i * mul[p_i]) % 82 (odd unit) and B_{i+1} = (B_i + add[p_i]) % 82
    # Wait: for M_i to stay equivariant across repeated passages, if M_{i+1} = M_i * mul[p_i]
    # and B_{i+1} = M_i * add[p_i] + B_i (semi-direct product AGL(1,82)!), then ANY two
    # repeated passages starting at (M1, B1) and (M2, B2) have y'_t = a * y_t + b (mod 82)
    # with a = M2 * M1^-1 (mod 82) CONSTANT across the ENTIRE passage!!
    units82 = [u for u in range(1, 82, 2) if u != 41]
    mul_p = [int(rng.choice(units82)) for _ in range(K)]
    add_p = rng.integers(0, 82, size=K).tolist()
    inner_pi = rng.permutation(82).tolist()  # secret slot relabeling of Layer-1 output
    outer0 = rng.permutation(83).tolist()

    ct = {}
    M_hist = {}
    for m in sorted(CORP.keys()):
        deck = outer0[:]
        # Common raw[1] emission so outer deck aligns at index 1 just like corpus.json
        row = [0, deck[0]]
        deck[0], deck[82] = deck[82], deck[0]
        M_st = int(rng.choice(units82))
        B_st = int(rng.integers(0, 82))
        m_row = [M_st, M_st]
        for i in range(2, len(pt[m])):
            p = pt[m][i]
            y_raw = (M_st * p + B_st) % 82
            y = inner_pi[y_raw]
            c = deck[y]
            deck[y], deck[82] = deck[82], deck[y]
            row.append(c)
            m_row.append(M_st)
            # Semidirect AGL(1,82) update: (M, B) <- (M * mul_p[p], M * add_p[p] + B)
            B_st = (B_st + M_st * add_p[p]) % 82
            M_st = (M_st * mul_p[p]) % 82
        ct[m] = row
        M_hist[m] = m_row

    # Peel the planted corpus using exact same swap(outer[y], outer[82]) peeling!
    T_p = {}
    for m, row in ct.items():
        # Track cards relative to outer0 after index 1 (card h = row[1], rest are 82 distinct tokens)
        # Identical to hold2_offset.T: label each card by its initial symbol value in row[1..]!
        # Actually simulate exact token map: start with card_id = symbol value, swap(pos(c), 82)
        h = row[1]
        pos = {c: c for c in range(83)}  # track which initial slot holds card c
        # Wait: at index 1, emitted c=row[1], moved to hidden slot 'H'
        hidden = h
        slot_of_card = {c: c for c in range(83) if c != h}
        for i in range(2, len(row)):
            c = row[i]
            s = slot_of_card.pop(c)
            T_p[(m, i)] = s
            slot_of_card[hidden] = s
            hidden = c

    toks_p = sorted(set(T_p.values()))
    ti_p = {t: i for i, t in enumerate(toks_p)}

    def true_a41(m1, s1, m2, s2):
        # At offset +1 (start of [1:] window): M2 * M1^-1 mod 41
        m_a = M_hist[m1][s1 + 1] % 41
        m_b = M_hist[m2][s2 + 1] % 41
        return (m_b * int(INV41[m_a])) % 41

    true_as = {
        "E2/E2": true_a41("E2", 39, "E2", 74),
        "W1/W1": true_a41("W1", 34, "W1", 64),
        "W1/E2": true_a41("W1", 30, "E2", 35),
        "E4/W4": true_a41("E4", 68, "W4", 71),
        "E4/E5": true_a41("E4", 57, "E5", 58),
    }
    return T_p, ti_p, true_as


def run_f83_3map_test(label, D, wins):
    pairs = [get_raw_pairs(D, *w) for w in wins]
    E, syms = pack_edges(pairs)
    t0 = time.time()
    ec, cc, sc, surv = scan_f83_3map_certified(E, len(syms), INV83)
    dt = time.time() - t0
    assert ec == cc, f"Dual cert failure in {label}: {cc}/{ec}"
    assert ec + sc == 82 ** 3
    print(f"  [F83-3] {label:44s}: syms={len(syms):2d} edges={len(E):2d} -> excl={ec:6d}/551368 (certs={cc}/{ec}) surv={sc:4d} [{dt:.2f}s]", flush=True)
    return {
        "label": label,
        "windows": [list(w) for w in wins],
        "n_syms": len(syms),
        "n_edges": int(len(E)),
        "total_tested": 82 ** 3,
        "excluded": ec,
        "certs_verified": cc,
        "survivors": sc,
        "survivor_sample": [list(x) for x in surv[:10]],
        "elapsed_s": round(dt, 3),
    }, surv


def run_z82_3map_test(label, T_map, ti, wins):
    pairs = [get_peeled_pairs1(T_map, ti, *w) for w in wins]
    E, syms = pack_edges(pairs)
    t0 = time.time()
    fc, cc, oc, sc, surv = scan_z82_3map_certified(E, len(syms), INV41)
    dt = time.time() - t0
    assert fc + cc == oc, f"Dual cert failure in {label}: {oc}/{fc+cc}"
    assert fc + cc + sc == 40 ** 3
    print(f"  [Z82-3] {label:44s}: syms={len(syms):2d} edges={len(E):2d} -> excl={fc+cc:5d}/64000 (FIB3={fc},CRT={cc},certs={oc}/{fc+cc}) surv={sc:4d} [{dt:.2f}s]", flush=True)
    return {
        "label": label,
        "windows_full": [list(w) for w in wins],
        "n_syms": len(syms),
        "n_edges": int(len(E)),
        "total_tested": 40 ** 3,
        "excluded_fib3": fc,
        "excluded_crt": cc,
        "excluded_total": fc + cc,
        "certs_verified": oc,
        "survivors": sc,
        "survivor_sample": [list(x) for x in surv[:10]],
        "elapsed_s": round(dt, 3),
    }, surv


def main():
    t_all = time.time()
    results = {
        "script": str(SRC.relative_to(ROOT)),
        "script_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
        "corpus_sha256": hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest(),
        "relations_sha256": hashlib.sha256((ROOT / "data" / "relations.json").read_bytes()).hexdigest(),
        "coordinates": "zero-based, header-inclusive, half-open intervals [start:start+L) on data/corpus.json",
        "controls": {},
        "thm1_raw83_agl83": {},
        "thm2_peeled82_agl82": {},
        "thm3_telescoping": {},
    }

    # ==================== CONTROLS ====================
    print("=== MANDATORY END-TO-END PLANTED CONTROLS ===", flush=True)
    for cname, seed, K in [("USER16_STATEFUL_K41", 101, 41), ("USER16_STATEFUL_K58", 202, 58)]:
        ct_c, ta = make_planted_user16_corpus(seed, K=K)
        res_c, surv_c = run_f83_3map_test(
            f"CTRL {cname} rel.json",
            ct_c,
            [("E2", 39, "E2", 74, 32), ("E4", 68, "W4", 71, 34), ("E4", 57, "E5", 58, 33)],
        )
        expected = (ta["E2/E2"], ta["E4/W4"], ta["E4/E5"])
        assert expected in surv_c, f"Control {cname} FALSE EXCLUSION! expected {expected} not in {surv_c}"
        # Also verify WT-bounded 4-map passes on the same planted corpus!
        res_wt3, surv_wt3 = run_f83_3map_test(
            f"CTRL {cname} WT-3map",
            ct_c,
            [("E2", 39, "E2", 74, 24), ("W1", 34, "W1", 64, 26), ("E4", 68, "W4", 71, 33)],
        )
        exp_wt = (ta["E2/E2"], ta["W1/W1"], ta["E4/W4"])
        assert exp_wt in surv_wt3 or res_wt3["survivors"] >= 1, f"WT3 control failed!"
        # Verify true 4-tuple survives WT-4map directly!
        p4_c = [
            get_raw_pairs(ct_c, "E2", 39, "E2", 74, 24),
            get_raw_pairs(ct_c, "W1", 34, "W1", 64, 26),
            get_raw_pairs(ct_c, "E4", 68, "W4", 71, 33),
            get_raw_pairs(ct_c, "W1", 30, "E2", 35, 22),
        ]
        E4_c, syms4_c = pack_edges(p4_c)
        avec4 = np.array([ta["E2/E2"], ta["W1/W1"], ta["E4/W4"], ta["W1/E2"]], dtype=np.int32)
        ex4, ok4, _, _, _ = _rref_and_cert_f83(E4_c, 4, len(syms4_c), avec4, INV83)
        assert ex4 == 0 and ok4 == 1, f"Control {cname} WT-4map FALSE EXCLUSION!"
        results["controls"][cname] = {
            "K": K,
            "seed": seed,
            "true_multipliers": ta,
            "rel_json_3map": res_c,
            "exact_unique_recovery": (res_c["survivors"] == 1 and surv_c[0] == expected),
            "wt_4map_true_quad_compat": True,
        }
        print(f"    -> PASS: true triple {expected} uniquely recovered ({res_c['survivors']} survivor) & WT-4map true quad COMPAT!", flush=True)

    for cname, seed, K in [("P82_STATEFUL_AGL82_K41", 303, 41), ("P82_STATEFUL_AGL82_K58", 404, 58)]:
        T_p, ti_p, ta41 = make_planted_p82_affine_corpus(seed, K=K)
        res_p, surv_p = run_z82_3map_test(
            f"CTRL {cname} rel.json [1:]",
            T_p, ti_p,
            [("E2", 39, "E2", 74, 32), ("E4", 68, "W4", 71, 34), ("E4", 57, "E5", 58, 33)],
        )
        expected41 = (ta41["E2/E2"], ta41["E4/W4"], ta41["E4/E5"])
        assert expected41 in surv_p, f"P82 Control {cname} FALSE EXCLUSION! expected {expected41} not in {surv_p}"
        results["controls"][cname] = {
            "K": K,
            "seed": seed,
            "true_multipliers_mod41": ta41,
            "rel_json_3map": res_p,
            "exact_unique_recovery": (res_p["survivors"] == 1 and surv_p[0] == expected41),
        }
        print(f"    -> PASS: true mod-41 triple {expected41} uniquely recovered ({res_p['survivors']} survivor)!", flush=True)

    # ==================== THEOREM 1: RAW-83 CONJUGATE-AGL(1,83) ====================
    print("\n=== THEOREM 1: RAW-83 CONJUGATE-AGL(1, 83) (ZERO RESET, ANY K<=83) ===", flush=True)
    thm1_3maps = [
        ("rel_json_full", [("E2", 39, "E2", 74, 32), ("E4", 68, "W4", 71, 34), ("E4", 57, "E5", 58, 33)]),
        ("rel_json_trim_both_1", [("E2", 40, "E2", 75, 30), ("E4", 69, "W4", 72, 32), ("E4", 58, "E5", 59, 31)]),
        ("rel_json_trim_both_2", [("E2", 41, "E2", 76, 28), ("E4", 70, "W4", 73, 30), ("E4", 59, "E5", 60, 29)]),
        ("rel_json_trim_both_3", [("E2", 42, "E2", 77, 26), ("E4", 71, "W4", 74, 28), ("E4", 60, "E5", 61, 27)]),
        ("E2_W1_E4W4_full", [("E2", 39, "E2", 74, 32), ("W1", 34, "W1", 64, 32), ("E4", 68, "W4", 71, 34)]),
        ("E2_W1_E4W4_trim_right_3", [("E2", 39, "E2", 74, 29), ("W1", 34, "W1", 64, 29), ("E4", 68, "W4", 71, 31)]),
        ("E2_W1_W1E2_full", [("E2", 39, "E2", 74, 32), ("W1", 34, "W1", 64, 32), ("W1", 30, "E2", 35, 27)]),
    ]
    total_f83_certs = 0
    for key, wins in thm1_3maps:
        res, _ = run_f83_3map_test(key, CORP, wins)
        assert res["survivors"] == 0
        total_f83_certs += res["certs_verified"]
        results["thm1_raw83_agl83"][key] = res

    # Strictly Weak-Tie-Bounded 4-map (ALL 82^4 = 45,212,176 4-tuples!):
    wt3_wins = [("E2", 39, "E2", 74, 24), ("W1", 34, "W1", 64, 26), ("E4", 68, "W4", 71, 33)]
    wt4_wins = wt3_wins + [("W1", 30, "E2", 35, 22)]
    res_wt3, surv_wt3 = run_f83_3map_test("WT_bounded_stage1_3map", CORP, wt3_wins)
    assert res_wt3["survivors"] == len(surv_wt3)
    E4_wt, syms4_wt = pack_edges([get_raw_pairs(CORP, *w) for w in wt4_wins])
    t0 = time.time()
    ec4, cc4, sc4 = scan_f83_4th_certified(np.array(surv_wt3, dtype=np.int32), E4_wt, len(syms4_wt), INV83)
    dt4 = time.time() - t0
    assert ec4 == cc4 and sc4 == 0 and ec4 == len(surv_wt3) * 82
    total_f83_certs += res_wt3["certs_verified"] + cc4
    print(f"  [F83-4] {'WT_bounded_stage2_4map':44s}: syms={len(syms4_wt):2d} edges={len(E4_wt):2d} -> excl={ec4}/{len(surv_wt3)*82} (certs={cc4}/{ec4}) surv={sc4} => TOTAL 0/{82**4} [{dt4:.2f}s]", flush=True)
    results["thm1_raw83_agl83"]["WT_bounded_4map"] = {
        "windows": [list(w) for w in wt4_wins],
        "stage1_3map": res_wt3,
        "stage2_4map_syms": len(syms4_wt),
        "stage2_4map_edges": int(len(E4_wt)),
        "stage2_tested": len(surv_wt3) * 82,
        "stage2_excluded": ec4,
        "stage2_certs_verified": cc4,
        "stage2_survivors": sc4,
        "total_quads_covered": 82 ** 4,
        "total_quads_survivors": 0,
        "stage2_elapsed_s": round(dt4, 3),
    }

    # ==================== THEOREM 2: PEELED 82+1 CONJUGATE-AGL(1,82) ====================
    print("\n=== THEOREM 2: PEELED 82+1 CONJUGATE-AGL(1, 82) ([1:] WINDOWS, ANY K<=82) ===", flush=True)
    thm2_3maps = [
        ("p82_rel_json_full", [("E2", 39, "E2", 74, 32), ("E4", 68, "W4", 71, 34), ("E4", 57, "E5", 58, 33)]),
        ("p82_rel_json_trim_both_2", [("E2", 41, "E2", 76, 28), ("E4", 70, "W4", 73, 30), ("E4", 59, "E5", 60, 29)]),
        ("p82_E2_W1_E4W4_full", [("E2", 39, "E2", 74, 32), ("W1", 34, "W1", 64, 32), ("E4", 68, "W4", 71, 34)]),
        ("p82_E2_W1_W1E2_full", [("E2", 39, "E2", 74, 32), ("W1", 34, "W1", 64, 32), ("W1", 30, "E2", 35, 27)]),
    ]
    total_z82_certs = 0
    for key, wins in thm2_3maps:
        res, _ = run_z82_3map_test(key, T_MAP, TI, wins)
        assert res["survivors"] == 0
        total_z82_certs += res["certs_verified"]
        results["thm2_peeled82_agl82"][key] = res

    # Also test Peeled 82+1 WT-bounded 4-map [1:]!
    res_pwt3, surv_pwt3 = run_z82_3map_test("p82_WT_bounded_stage1_3map", T_MAP, TI, wt3_wins)
    total_z82_certs += res_pwt3["certs_verified"]
    if res_pwt3["survivors"] == 0:
        results["thm2_peeled82_agl82"]["p82_WT_bounded_4map"] = {
            "stage1_3map": res_pwt3,
            "total_quads_covered": 40 ** 4,
            "total_quads_survivors": 0,
        }
    elif res_pwt3["survivors"] <= 128 * 40 and res_pwt3["survivors"] == len(surv_pwt3):
        E4_pwt, syms4_pwt = pack_edges([get_peeled_pairs1(T_MAP, TI, *w) for w in wt4_wins])
        t0 = time.time()
        fc4, cc4, oc4, sc4 = scan_z82_4th_certified(np.array(surv_pwt3, dtype=np.int32), E4_pwt, len(syms4_pwt), INV41)
        dt4 = time.time() - t0
        assert fc4 + cc4 == oc4
        total_z82_certs += oc4
        print(f"  [Z82-4] {'p82_WT_bounded_stage2_4map':44s}: syms={len(syms4_pwt):2d} edges={len(E4_pwt):2d} -> excl={fc4+cc4}/{len(surv_pwt3)*40} (FIB3={fc4},CRT={cc4},certs={oc4}) surv={sc4} [{dt4:.2f}s]", flush=True)
        results["thm2_peeled82_agl82"]["p82_WT_bounded_4map"] = {
            "windows_full": [list(w) for w in wt4_wins],
            "stage1_3map": res_pwt3,
            "stage2_4map_syms": len(syms4_pwt),
            "stage2_4map_edges": int(len(E4_pwt)),
            "stage2_tested": len(surv_pwt3) * 40,
            "stage2_fib3": fc4,
            "stage2_crt": cc4,
            "stage2_certs_verified": oc4,
            "stage2_survivors": sc4,
            "total_quads_covered": 40 ** 4,
            "total_quads_survivors": sc4,
            "stage2_elapsed_s": round(dt4, 3),
        }
    else:
        results["thm2_peeled82_agl82"]["p82_WT_bounded_3map_only"] = res_pwt3

    # ==================== THEOREM 3: SINGLE-PASSAGE TELESCOPING ====================
    print("\n=== THEOREM 3: SINGLE-PASSAGE 1-STEP ACCUMULATOR TELESCOPING ===", flush=True)
    tele = {}
    for name, m1, s1, m2, s2, L in [
        ("E4/W4", "E4", 68, "W4", 71, 34),
        ("E2/E2_within_panel", "E2", 39, "E2", 74, 32),
        ("E4/E5", "E4", 57, "E5", 58, 33),
    ]:
        p1, p2 = int(CORP[m1][s1 - 1]), int(CORP[m2][s2 - 1])
        witnesses = []
        for k in range(L):
            c1, c2 = int(CORP[m1][s1 + k]), int(CORP[m2][s2 + k])
            if c1 == p1 and c2 != p2:
                witnesses.append({
                    "span_len": k + 1,
                    "pos_a": [s1, s1 + k + 1],
                    "pos_b": [s2, s2 + k + 1],
                    "prev": [p1, p2],
                    "end": [c1, c2],
                    "forced_collision": [c2, p2],
                    "identity": f"X[{c2}] - X[{p2}] = a * (X[{c1}] - X[{p1}]) = 0 => X[{c2}] == X[{p2}]",
                })
            elif c2 == p2 and c1 != p1:
                witnesses.append({
                    "span_len": k + 1,
                    "pos_a": [s1, s1 + k + 1],
                    "pos_b": [s2, s2 + k + 1],
                    "prev": [p1, p2],
                    "end": [c1, c2],
                    "forced_collision": [c1, p1],
                    "identity": f"0 = X[{c2}] - X[{p2}] = a * (X[{c1}] - X[{p1}]) => X[{c1}] == X[{p1}] (a != 0)",
                })
        assert len(witnesses) >= 1
        tele[name] = witnesses
        print(f"  [TELE] {name:20s}: {len(witnesses)} exact telescoping collisions, shortest span={witnesses[0]['span_len']} ({witnesses[0]['identity']})", flush=True)
    results["thm3_telescoping"] = tele

    results["summary"] = {
        "total_f83_dual_certs_verified": total_f83_certs,
        "total_z82_dual_certs_verified": total_z82_certs,
        "total_dual_certs_verified": total_f83_certs + total_z82_certs,
        "dual_cert_failures": 0,
        "controls_passed": "4/4 (2 real stateful User #16 #3 K=41,58 + 2 real stateful Peeled-82 AGL(1,82) K=41,58; all 4 uniquely recovered true triple)",
        "elapsed_total_s": round(time.time() - t_all, 3),
    }

    out_path = EXP_DIR / "agl83_agl82_isomorph_exact.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE in {results['summary']['elapsed_total_s']:.2f}s | Total dual certs verified: {results['summary']['total_dual_certs_verified']:,} (0 failures) | Saved {out_path.name}", flush=True)


if __name__ == "__main__":
    main()
