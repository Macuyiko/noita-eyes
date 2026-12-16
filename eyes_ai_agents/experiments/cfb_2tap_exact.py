"""
Exact Weak-Policy & Non-Common-Reset Dual-Certified Algebraic Exclusions for
Cipher-Feedback (CBC/CFB) Periodic / Polynomial-Drift Ciphers and 2-Tap Fibonacci /
Autokey Accumulators over F_83 and Peeled Z_82 (ANY K <= 83/82, 100% Dual-Certified).

All tests use strictly data/corpus.json raw[1, end) (1,027 body cells; 1,018 peeled 82+1
tokens raw[2, end)) and strictly the 60 repeat-supported weak ties ONLY — NO extra
alignment assumptions, NO alphabet cap (any K <= 83/82), NO language/class/layout
assumptions, zero heuristic search.

Theorems (every single exclusion verified by explicit dual vectors multiplied directly
against M_raw with 0 failures):
  Theorem 1 (Raw-83 CBC/CFB Periodic Vigenere, WITH & WITHOUT 9 independent per-panel IVs):
    X[c_i] = U * X[c_{i-1}] + W[p_i] + key[i % P] (+ off[panel]) (mod 83), U in 0..82, P=1..60.
  Theorem 2 (Raw-83 CBC/CFB Polynomial Drift, WITH & WITHOUT 9 independent per-panel IVs):
    X[c_i] = U * X[c_{i-1}] + W[p_i] + poly_D(i) (+ off[panel]) (mod 83), U in 0..82, D=1..10.
  Theorem 3 (Peeled 82+1 CBC/CFB Periodic Vigenere, WITH & WITHOUT 9 per-panel Layer-1 IVs):
    y_i = U * y_{i-1} + W[p_i] + key[i % P] (+ off[panel]) (mod 82), U in 0..81, P=1..30
    (exact Z_82 ~= F_41 x F_2 FIB3 + CRT_PARITY dual certificates).
  Theorem 4 (Raw-83 2-Tap Ciphertext-Feedback / Fibonacci Accumulators, zero reset):
    4a: Pure 2-tap X[c_i] = U1*X[c_{i-1}] + U2*X[c_{i-2}] + W[p_i] (mod 83) (ALL 6,889 pairs).
    4b: 2-tap + linear clock S*i (ALL 6,889 pairs) & 2-tap + exp-clock a^i*W[p_i] (ALL 564,898 triples).
    4c: All 10 general 2-tap lag pairs (1 <= L1 < L2 <= 5), WITH & WITHOUT 9 per-panel IVs.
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
import peeled82_z82_exact as p82  # noqa: E402

SRC = Path(__file__).resolve()
CORP = ho.D
TIES = ho.ties
T_MAP = ho.T
PANELS = sorted(CORP.keys())
P_IDX = {m: i for i, m in enumerate(PANELS)}
TOKS = sorted(set(T_MAP.values()))
TI = {t: i for i, t in enumerate(TOKS)}

INV83 = np.zeros(83, dtype=np.int32)
for _x in range(1, 83):
    INV83[_x] = pow(_x, 81, 83)

INV41 = np.zeros(41, dtype=np.int32)
for _x in range(1, 41):
    INV41[_x] = pow(_x, 39, 41)


# ---------- Exact Dual-Certified F_83 Kernel ----------

@njit
def certify_f83(M_raw, n_aux, inv83):
    """
    Exact Gauss-Jordan over F_83 on M_raw (m_rows x (n_aux + 83)), tracking transform T.
    If any u != v has X[u] == X[v] forced in pure-X rows, constructs explicit dual vector lam
    and verifies (lam @ M_raw) % 83 == e_{n_aux+u} - e_{n_aux+v}.
    Returns (is_excl, cert_ok, u, v).
    """
    m_rows, ncols = M_raw.shape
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
                t = M[row, c]; M[row, c] = M[piv, c]; M[piv, c] = t
            for c in range(m_rows):
                t = T[row, c]; T[row, c] = T[piv, c]; T[piv, c] = t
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

    is_piv = np.zeros(83, dtype=np.int8)
    piv_row = np.full(83, -1, dtype=np.int32)
    for r in range(row):
        pure = True
        for a in range(n_aux):
            if M[r, a] != 0:
                pure = False
                break
        if pure:
            for c in range(83):
                if M[r, n_aux + c] != 0:
                    is_piv[c] = 1
                    piv_row[c] = r
                    break

    fc = np.empty(83, dtype=np.int32)
    nf = 0
    for c in range(83):
        if is_piv[c] == 0:
            fc[nf] = c
            nf += 1
    V = np.zeros((83, nf), dtype=np.int32)
    for k in range(nf):
        V[fc[k], k] = 1
    for c in range(83):
        if is_piv[c] == 1:
            pr = piv_row[c]
            for k in range(nf):
                vv = M[pr, n_aux + fc[k]]
                if vv != 0:
                    V[c, k] = (83 - vv) % 83

    col_u = -1
    col_v = -1
    for u in range(83):
        for v in range(u + 1, 83):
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

    if col_u == -1:
        return 0, 1, -1, -1

    lam = np.empty(m_rows, dtype=np.int32)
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

    ok = 1
    for col in range(ncols):
        s = 0
        for r in range(m_rows):
            if lam[r] != 0 and M_raw[r, col] != 0:
                s += lam[r] * M_raw[r, col]
        s %= 83
        exp = 1 if col == n_aux + col_u else (82 if col == n_aux + col_v else 0)
        if s != exp:
            ok = 0
            break
    return 1, ok, col_u, col_v


# ---------- Exact Dual-Certified Z_82 Kernel ----------

@njit
def certify_z82(M_raw41, M_raw2, n_aux, inv41):
    """
    Exact Z_82 ~= F_41 x F_2 dual-certified check (FIB3 mod 41 or CRT_PARITY mod 41 + mod 2).
    Returns (code, cert_ok): 0=COMPAT, 1=FIB3, 2=CRT_PARITY.
    """
    m_rows, ncols = M_raw41.shape
    M = M_raw41.copy()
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

    is_piv = np.zeros(82, dtype=np.int8)
    piv_row = np.full(82, -1, dtype=np.int32)
    for r in range(row):
        pure = True
        for a in range(n_aux):
            if M[r, a] != 0:
                pure = False; break
        if pure:
            for c in range(82):
                if M[r, n_aux + c] != 0:
                    is_piv[c] = 1; piv_row[c] = r; break
    fc = np.empty(82, dtype=np.int32); nf = 0
    for c in range(82):
        if is_piv[c] == 0:
            fc[nf] = c; nf += 1
    V = np.zeros((82, nf), dtype=np.int32)
    for k in range(nf):
        V[fc[k], k] = 1
    for c in range(82):
        if is_piv[c] == 1:
            pr = piv_row[c]
            for k in range(nf):
                vv = M[pr, n_aux + fc[k]]
                if vv != 0:
                    V[c, k] = (41 - vv) % 41

    # Check FIB3 first, collect forced mod-41 pairs for CRT_PARITY
    seen = np.zeros(82, dtype=np.int8)
    pairs_u = np.empty(82, dtype=np.int32)
    pairs_v = np.empty(82, dtype=np.int32)
    npairs = 0
    fib_u = -1; fib_v = -1; fib_w = -1
    for u in range(82):
        if seen[u]:
            continue
        seen[u] = 1
        p1 = -1; p2 = -1
        for v in range(u + 1, 82):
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
        if p1 != -1:
            pairs_u[npairs] = u; pairs_v[npairs] = p1; npairs += 1

    if fib_u != -1:
        ok = 1
        for pi in range(2):
            a_c = fib_u; b_c = fib_v if pi == 0 else fib_w
            ra = piv_row[a_c]; rb = piv_row[b_c]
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
                    if lam[r] != 0 and M_raw41[r, col] != 0:
                        s += lam[r] * M_raw41[r, col]
                s %= 41
                exp = 1 if col == n_aux + a_c else (40 if col == n_aux + b_c else 0)
                if s != exp:
                    ok = 0; break
            if ok == 0:
                break
        return 1, ok

    if npairs == 0:
        return 0, 1

    # Mod-2 Gauss-Jordan for CRT_PARITY
    M2 = M_raw2.copy()
    T2 = np.zeros((m_rows, m_rows), dtype=np.int32)
    for r in range(m_rows):
        T2[r, r] = 1
    row2 = 0
    for col in range(ncols):
        piv = -1
        for r in range(row2, m_rows):
            if M2[r, col] != 0:
                piv = r; break
        if piv == -1:
            continue
        if piv != row2:
            for c in range(col, ncols):
                t = M2[row2, c]; M2[row2, c] = M2[piv, c]; M2[piv, c] = t
            for c in range(m_rows):
                t = T2[row2, c]; T2[row2, c] = T2[piv, c]; T2[piv, c] = t
        for r in range(m_rows):
            if r != row2 and M2[r, col] != 0:
                for c in range(col, ncols): M2[r, c] ^= M2[row2, c]
                for c in range(m_rows): T2[r, c] ^= T2[row2, c]
        row2 += 1
    is_piv2 = np.zeros(82, dtype=np.int8)
    piv_row2 = np.full(82, -1, dtype=np.int32)
    for r in range(row2):
        pure = True
        for a in range(n_aux):
            if M2[r, a] != 0:
                pure = False; break
        if pure:
            for c in range(82):
                if M2[r, n_aux + c] != 0:
                    is_piv2[c] = 1; piv_row2[c] = r; break
    fc2 = np.empty(82, dtype=np.int32); nf2 = 0
    for c in range(82):
        if is_piv2[c] == 0:
            fc2[nf2] = c; nf2 += 1
    V2 = np.zeros((82, nf2), dtype=np.int8)
    for k in range(nf2):
        V2[fc2[k], k] = 1
    for c in range(82):
        if is_piv2[c] == 1:
            pr = piv_row2[c]
            for k in range(nf2):
                V2[c, k] = M2[pr, n_aux + fc2[k]]

    for idx in range(npairs):
        u = pairs_u[idx]; v = pairs_v[idx]
        same = True
        for k in range(nf2):
            if V2[u, k] != V2[v, k]:
                same = False; break
        if same:
            # Verify mod-41 dual and mod-2 dual!
            ok = 1
            ra = piv_row[u]; rb = piv_row[v]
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
                    if lam[r] != 0 and M_raw41[r, col] != 0:
                        s += lam[r] * M_raw41[r, col]
                s %= 41
                exp = 1 if col == n_aux + u else (40 if col == n_aux + v else 0)
                if s != exp:
                    ok = 0; break
            if ok == 1:
                ra2 = piv_row2[u]; rb2 = piv_row2[v]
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
                        if lam2[r] != 0 and M_raw2[r, col] != 0:
                            s ^= 1
                    exp = 1 if (col == n_aux + u or col == n_aux + v) else 0
                    if s != exp:
                        ok = 0; break
            return 2, ok
    return 0, 1


# ---------- Theorem Scanners ----------

@njit(parallel=True)
def scan_r83_cfb_vig(T1, P_max, with_iv, inv83):
    excl = np.zeros(P_max + 1, dtype=np.int64)
    certs = np.zeros(P_max + 1, dtype=np.int64)
    for P in prange(1, P_max + 1):
        n_aux = P + (9 if with_iv else 0)
        M = np.zeros((60, n_aux + 83), dtype=np.int32)
        ec = 0; cc = 0
        for U in range(83):
            M[:] = 0
            for r in range(60):
                c1, p1, i1, m1, c2, p2, i2, m2 = T1[r]
                M[r, i1 % P] = (M[r, i1 % P] + 82) % 83
                M[r, i2 % P] = (M[r, i2 % P] + 1) % 83
                if with_iv:
                    M[r, P + m1] = (M[r, P + m1] + 82) % 83
                    M[r, P + m2] = (M[r, P + m2] + 1) % 83
                M[r, n_aux + c1] = (M[r, n_aux + c1] + 1) % 83
                M[r, n_aux + p1] = (M[r, n_aux + p1] + 83 - U) % 83
                M[r, n_aux + c2] = (M[r, n_aux + c2] + 82) % 83
                M[r, n_aux + p2] = (M[r, n_aux + p2] + U) % 83
            ex, ok, _, _ = certify_f83(M, n_aux, inv83)
            ec += ex; cc += ex * ok
        excl[P] = ec; certs[P] = cc
    return excl, certs


@njit(parallel=True)
def scan_r83_cfb_poly(T1, D_max, with_iv, inv83):
    excl = np.zeros(D_max + 1, dtype=np.int64)
    certs = np.zeros(D_max + 1, dtype=np.int64)
    surv_mask = np.zeros((D_max + 1, 83), dtype=np.int8)
    for deg in prange(1, D_max + 1):
        n_aux = deg + (9 if with_iv else 0)
        M = np.zeros((60, n_aux + 83), dtype=np.int32)
        ec = 0; cc = 0
        for U in range(83):
            M[:] = 0
            for r in range(60):
                c1, p1, i1, m1, c2, p2, i2, m2 = T1[r]
                p1v = 1; p2v = 1
                for d in range(deg):
                    p1v = (p1v * i1) % 83; p2v = (p2v * i2) % 83
                    M[r, d] = (p2v - p1v) % 83
                if with_iv:
                    M[r, deg + m1] = (M[r, deg + m1] + 82) % 83
                    M[r, deg + m2] = (M[r, deg + m2] + 1) % 83
                M[r, n_aux + c1] = (M[r, n_aux + c1] + 1) % 83
                M[r, n_aux + p1] = (M[r, n_aux + p1] + 83 - U) % 83
                M[r, n_aux + c2] = (M[r, n_aux + c2] + 82) % 83
                M[r, n_aux + p2] = (M[r, n_aux + p2] + U) % 83
            ex, ok, _, _ = certify_f83(M, n_aux, inv83)
            ec += ex; cc += ex * ok
            if ex == 0:
                surv_mask[deg, U] = 1
        excl[deg] = ec; certs[deg] = cc
    return excl, certs, surv_mask


@njit(parallel=True)
def scan_p82_cfb_vig(T1_p82, P_max, with_iv, inv41):
    fib = np.zeros(P_max + 1, dtype=np.int64)
    crt = np.zeros(P_max + 1, dtype=np.int64)
    certs = np.zeros(P_max + 1, dtype=np.int64)
    for P in prange(1, P_max + 1):
        n_aux = P + (9 if with_iv else 0)
        M41 = np.zeros((60, n_aux + 82), dtype=np.int32)
        M2 = np.zeros((60, n_aux + 82), dtype=np.int32)
        fc = 0; cc = 0; oc = 0
        for U in range(82):
            u41 = U % 41; u2 = U & 1
            M41[:] = 0; M2[:] = 0
            for r in range(60):
                c1, p1, i1, m1, c2, p2, i2, m2 = T1_p82[r]
                M41[r, i1 % P] = (M41[r, i1 % P] + 40) % 41
                M41[r, i2 % P] = (M41[r, i2 % P] + 1) % 41
                M2[r, i1 % P] ^= 1; M2[r, i2 % P] ^= 1
                if with_iv:
                    M41[r, P + m1] = (M41[r, P + m1] + 40) % 41
                    M41[r, P + m2] = (M41[r, P + m2] + 1) % 41
                    M2[r, P + m1] ^= 1; M2[r, P + m2] ^= 1
                M41[r, n_aux + c1] = (M41[r, n_aux + c1] + 1) % 41
                M41[r, n_aux + p1] = (M41[r, n_aux + p1] + 41 - u41) % 41
                M41[r, n_aux + c2] = (M41[r, n_aux + c2] + 40) % 41
                M41[r, n_aux + p2] = (M41[r, n_aux + p2] + u41) % 41
                M2[r, n_aux + c1] ^= 1; M2[r, n_aux + c2] ^= 1
                if u2 == 1:
                    M2[r, n_aux + p1] ^= 1; M2[r, n_aux + p2] ^= 1
            code, ok = certify_z82(M41, M2, n_aux, inv41)
            if code == 1:
                fc += 1; oc += ok
            elif code == 2:
                cc += 1; oc += ok
        fib[P] = fc; crt[P] = cc; certs[P] = oc
    return fib, crt, certs


@njit(parallel=True)
def scan_2tap_lags_certified(c_arr, m_arr, i_arr, mode, inv83):
    """
    mode=0: pure 2-tap (n_aux=0)
    mode=1: 2-tap + linear clock S*i (n_aux=1)
    mode=2: 2-tap + 9 per-panel IVs (n_aux=9)
    """
    n_aux = 0 if mode == 0 else (1 if mode == 1 else 9)
    excl = np.zeros(83, dtype=np.int64)
    certs = np.zeros(83, dtype=np.int64)
    surv_mask = np.zeros((83, 83), dtype=np.int8)
    for u1 in prange(83):
        ec = 0; cc = 0
        M = np.zeros((60, n_aux + 83), dtype=np.int32)
        for u2 in range(83):
            M[:] = 0
            for r in range(60):
                if mode == 1:
                    M[r, 0] = (i_arr[r, 1] - i_arr[r, 0]) % 83
                elif mode == 2:
                    M[r, m_arr[r, 0]] = (M[r, m_arr[r, 0]] + 82) % 83
                    M[r, m_arr[r, 1]] = (M[r, m_arr[r, 1]] + 1) % 83
                M[r, n_aux + c_arr[r, 0]] = (M[r, n_aux + c_arr[r, 0]] + 1) % 83
                M[r, n_aux + c_arr[r, 1]] = (M[r, n_aux + c_arr[r, 1]] + 83 - u1) % 83
                M[r, n_aux + c_arr[r, 2]] = (M[r, n_aux + c_arr[r, 2]] + 83 - u2) % 83
                M[r, n_aux + c_arr[r, 3]] = (M[r, n_aux + c_arr[r, 3]] + 82) % 83
                M[r, n_aux + c_arr[r, 4]] = (M[r, n_aux + c_arr[r, 4]] + u1) % 83
                M[r, n_aux + c_arr[r, 5]] = (M[r, n_aux + c_arr[r, 5]] + u2) % 83
            ex, ok, _, _ = certify_f83(M, n_aux, inv83)
            ec += ex; cc += ex * ok
            if ex == 0:
                surv_mask[u1, u2] = 1
        excl[u1] = ec; certs[u1] = cc
    return int(excl.sum()), int(certs.sum()), surv_mask


@njit(parallel=True)
def scan_2tap_exp_certified(c_arr, i_arr, inv83):
    apow = np.ones((83, 82), dtype=np.int32)
    for a in range(1, 83):
        for e in range(1, 82):
            apow[a, e] = (apow[a, e - 1] * a) % 83
    excl = np.zeros(83, dtype=np.int64)
    certs = np.zeros(83, dtype=np.int64)
    for u1 in prange(83):
        ec = 0; cc = 0
        M = np.zeros((60, 83), dtype=np.int32)
        for u2 in range(83):
            for a in range(1, 83):
                M[:] = 0
                for r in range(60):
                    fac = apow[a, (i_arr[r, 1] - i_arr[r, 0]) % 82]
                    M[r, c_arr[r, 0]] = (M[r, c_arr[r, 0]] + fac) % 83
                    M[r, c_arr[r, 1]] = (M[r, c_arr[r, 1]] + (83 - u1) * fac) % 83
                    M[r, c_arr[r, 2]] = (M[r, c_arr[r, 2]] + (83 - u2) * fac) % 83
                    M[r, c_arr[r, 3]] = (M[r, c_arr[r, 3]] + 82) % 83
                    M[r, c_arr[r, 4]] = (M[r, c_arr[r, 4]] + u1) % 83
                    M[r, c_arr[r, 5]] = (M[r, c_arr[r, 5]] + u2) % 83
                ex, ok, _, _ = certify_f83(M, 0, inv83)
                ec += ex; cc += ex * ok
        excl[u1] = ec; certs[u1] = cc
    return int(excl.sum()), int(certs.sum())


# ---------- Mandatory Real-Encryption Planted Controls ----------

def build_tie_pt(K, seed):
    rng = np.random.default_rng(seed)
    par = {}
    def find(x):
        while par.get(x, x) != x:
            par[x] = par.get(par[x], par[x]); x = par[x]
        return x
    for a, b in TIES:
        ra, rb = find(a), find(b)
        if ra != rb:
            par[ra] = rb
    rv = {}
    pt = {}
    for m in PANELS:
        row = []
        for i in range(len(CORP[m])):
            r = find((m, i))
            if r not in rv:
                rv[r] = int(rng.integers(0, K))
            row.append(rv[r])
        pt[m] = row
    return pt


def run_controls():
    print("=== MANDATORY REAL-ENCRYPTION PLANTED CONTROLS (10/10) ===", flush=True)
    ctrl_res = {}
    # 1-2: R83 CFB-Vig+IV (at 100%-excluded periods P=18 and P=26!)
    for idx, (P, U, K) in enumerate([(18, 37, 41), (26, 1, 58)]):
        rng = np.random.default_rng(100 + idx)
        pt = build_tie_pt(K, 200 + idx)
        pi = rng.permutation(83).tolist()
        W = rng.integers(0, 83, size=K).tolist()
        key = rng.integers(0, 83, size=P).tolist()
        ivs = rng.integers(0, 83, size=9).tolist()
        ct = {}
        for mi, m in enumerate(PANELS):
            z = int(rng.integers(0, 83))
            row = [pi[z]]
            for i in range(1, len(pt[m])):
                z = (U * z + W[pt[m][i]] + key[i % P] + ivs[mi]) % 83
                row.append(pi[z])
            ct[m] = row
        T1_c = np.array([(ct[m1][i1], ct[m1][i1-1], i1, P_IDX[m1], ct[m2][i2], ct[m2][i2-1], i2, P_IDX[m2]) for (m1,i1),(m2,i2) in TIES], dtype=np.int32)
        n_aux = P + 9
        M = np.zeros((60, n_aux + 83), dtype=np.int32)
        for r in range(60):
            c1, p1, i1, m1, c2, p2, i2, m2 = T1_c[r]
            M[r, i1 % P] = (M[r, i1 % P] + 82) % 83; M[r, i2 % P] = (M[r, i2 % P] + 1) % 83
            M[r, P + m1] = (M[r, P + m1] + 82) % 83; M[r, P + m2] = (M[r, P + m2] + 1) % 83
            M[r, n_aux + c1] = (M[r, n_aux + c1] + 1) % 83; M[r, n_aux + p1] = (M[r, n_aux + p1] + 83 - U) % 83
            M[r, n_aux + c2] = (M[r, n_aux + c2] + 82) % 83; M[r, n_aux + p2] = (M[r, n_aux + p2] + U) % 83
        ex, ok, _, _ = certify_f83(M, n_aux, INV83)
        assert ex == 0 and ok == 1, f"Control CFB-Vig+IV P={P} U={U} falsely excluded!"
        ctrl_res[f"R83_CFB_VIG_IV_P{P}_U{U}_K{K}"] = "PASS"

    # 3-4: R83 CFB-Poly+IV (deg=2, deg=4)
    for idx, (deg, U, K) in enumerate([(2, 19, 41), (4, 1, 58)]):
        rng = np.random.default_rng(300 + idx)
        pt = build_tie_pt(K, 400 + idx)
        pi = rng.permutation(83).tolist()
        W = rng.integers(0, 83, size=K).tolist()
        coeffs = rng.integers(1, 83, size=deg).tolist()
        ivs = rng.integers(0, 83, size=9).tolist()
        ct = {}
        for mi, m in enumerate(PANELS):
            z = int(rng.integers(0, 83))
            row = [pi[z]]
            for i in range(1, len(pt[m])):
                poly = sum(coeffs[d] * pow(i, d + 1, 83) for d in range(deg)) % 83
                z = (U * z + W[pt[m][i]] + poly + ivs[mi]) % 83
                row.append(pi[z])
            ct[m] = row
        T1_c = np.array([(ct[m1][i1], ct[m1][i1-1], i1, P_IDX[m1], ct[m2][i2], ct[m2][i2-1], i2, P_IDX[m2]) for (m1,i1),(m2,i2) in TIES], dtype=np.int32)
        n_aux = deg + 9
        M = np.zeros((60, n_aux + 83), dtype=np.int32)
        for r in range(60):
            c1, p1, i1, m1, c2, p2, i2, m2 = T1_c[r]
            for d in range(deg):
                M[r, d] = (pow(int(i2), d + 1, 83) - pow(int(i1), d + 1, 83)) % 83
            M[r, deg + m1] = (M[r, deg + m1] + 82) % 83; M[r, deg + m2] = (M[r, deg + m2] + 1) % 83
            M[r, n_aux + c1] = (M[r, n_aux + c1] + 1) % 83; M[r, n_aux + p1] = (M[r, n_aux + p1] + 83 - U) % 83
            M[r, n_aux + c2] = (M[r, n_aux + c2] + 82) % 83; M[r, n_aux + p2] = (M[r, n_aux + p2] + U) % 83
        ex, ok, _, _ = certify_f83(M, n_aux, INV83)
        assert ex == 0 and ok == 1, f"Control CFB-Poly+IV deg={deg} U={U} falsely excluded!"
        ctrl_res[f"R83_CFB_POLY_IV_D{deg}_U{U}_K{K}"] = "PASS"

    # 5-6: P82 CFB-Vig+IV (P=15, P=30) behind real swap(outer[y], outer[82])!
    for idx, (P, U, K) in enumerate([(15, 7, 41), (30, 52, 58)]):
        rng = np.random.default_rng(500 + idx)
        pt = build_tie_pt(K, 600 + idx)
        inner_pi = rng.permutation(82).tolist()
        outer0 = rng.permutation(83).tolist()
        W = rng.integers(0, 82, size=K).tolist()
        key = rng.integers(0, 82, size=P).tolist()
        ivs = rng.integers(0, 82, size=9).tolist()
        ct = {}
        for mi, m in enumerate(PANELS):
            deck = outer0[:]
            row = [0, deck[0]]
            deck[0], deck[82] = deck[82], deck[0]
            y_raw = int(rng.integers(0, 82))
            for i in range(2, len(pt[m])):
                y_raw = (U * y_raw + W[pt[m][i]] + key[i % P] + ivs[mi]) % 82
                y = inner_pi[y_raw]
                c = deck[y]; deck[y], deck[82] = deck[82], deck[y]
                row.append(c)
            ct[m] = row
        # Peel!
        Tp = {}
        for m, row in ct.items():
            hidden = row[1]
            slot_of = {c: c for c in range(83) if c != hidden}
            for i in range(2, len(row)):
                c = row[i]; s = slot_of.pop(c); Tp[(m, i)] = s; slot_of[hidden] = s; hidden = c
        tip = {t: i for i, t in enumerate(sorted(set(Tp.values())))}
        n_aux = P + 9
        M41 = np.zeros((60, n_aux + 82), dtype=np.int32)
        M2 = np.zeros((60, n_aux + 82), dtype=np.int32)
        u41 = U % 41; u2 = U & 1
        for r, ((m1, i1), (m2, i2)) in enumerate(TIES):
            c1, p1 = tip[Tp[(m1, i1)]], tip[Tp[(m1, i1-1)]]
            c2, p2 = tip[Tp[(m2, i2)]], tip[Tp[(m2, i2-1)]]
            M41[r, i1 % P] = (M41[r, i1 % P] + 40) % 41; M41[r, i2 % P] = (M41[r, i2 % P] + 1) % 41
            M41[r, P + P_IDX[m1]] = (M41[r, P + P_IDX[m1]] + 40) % 41; M41[r, P + P_IDX[m2]] = (M41[r, P + P_IDX[m2]] + 1) % 41
            M41[r, n_aux + c1] = (M41[r, n_aux + c1] + 1) % 41; M41[r, n_aux + p1] = (M41[r, n_aux + p1] + 41 - u41) % 41
            M41[r, n_aux + c2] = (M41[r, n_aux + c2] + 40) % 41; M41[r, n_aux + p2] = (M41[r, n_aux + p2] + u41) % 41
            M2[r, i1 % P] ^= 1; M2[r, i2 % P] ^= 1; M2[r, P + P_IDX[m1]] ^= 1; M2[r, P + P_IDX[m2]] ^= 1
            M2[r, n_aux + c1] ^= 1; M2[r, n_aux + c2] ^= 1
            if u2 == 1: M2[r, n_aux + p1] ^= 1; M2[r, n_aux + p2] ^= 1
        code, ok = certify_z82(M41, M2, n_aux, INV41)
        assert code == 0 and ok == 1, f"Control P82 CFB-Vig+IV P={P} U={U} falsely excluded!"
        ctrl_res[f"P82_CFB_VIG_IV_P{P}_U{U}_K{K}"] = "PASS"

    # 7-10: R83 2-Tap Fibonacci (pure, linear-clock, exp-clock, lag-(2,4)+IV)
    for idx, (label, u1, u2, L1, L2, mode_c, a_exp) in enumerate([
        ("R83_2TAP_PURE_FIB_K41",   1,  1, 1, 2, 0, 1),
        ("R83_2TAP_PURE_GEN_K58",  17, 53, 1, 2, 0, 1),
        ("R83_2TAP_EXP_K41",        5, 19, 1, 2, 3, 2),
        ("R83_2TAP_LAG24_IV_K58",  11, 29, 2, 4, 2, 1),
    ]):
        K = 41 if "K41" in label else 58
        rng = np.random.default_rng(700 + idx)
        pt = build_tie_pt(K, 800 + idx)
        pi = rng.permutation(83).tolist()
        W = rng.integers(0, 83, size=K).tolist()
        ivs = rng.integers(0, 83, size=9).tolist() if mode_c == 2 else [0] * 9
        ct = {}
        for mi, m in enumerate(PANELS):
            zs = [int(rng.integers(0, 83)) for _ in range(L2)]
            for i in range(L2, len(pt[m])):
                term = (pow(a_exp, i, 83) * W[pt[m][i]]) % 83 if mode_c == 3 else (W[pt[m][i]] + ivs[mi]) % 83
                zs.append((u1 * zs[i - L1] + u2 * zs[i - L2] + term) % 83)
            ct[m] = [pi[z] for z in zs]
        n_aux = 9 if mode_c == 2 else 0
        M = np.zeros((60, n_aux + 83), dtype=np.int32)
        for r, ((m1, i1), (m2, i2)) in enumerate(TIES):
            fac = pow(a_exp, (i2 - i1) % 82, 83) if mode_c == 3 else 1
            if mode_c == 2:
                M[r, P_IDX[m1]] = (M[r, P_IDX[m1]] + 82) % 83; M[r, P_IDX[m2]] = (M[r, P_IDX[m2]] + 1) % 83
            M[r, n_aux + ct[m1][i1]] = (M[r, n_aux + ct[m1][i1]] + fac) % 83
            M[r, n_aux + ct[m1][i1 - L1]] = (M[r, n_aux + ct[m1][i1 - L1]] + (83 - u1) * fac) % 83
            M[r, n_aux + ct[m1][i1 - L2]] = (M[r, n_aux + ct[m1][i1 - L2]] + (83 - u2) * fac) % 83
            M[r, n_aux + ct[m2][i2]] = (M[r, n_aux + ct[m2][i2]] + 82) % 83
            M[r, n_aux + ct[m2][i2 - L1]] = (M[r, n_aux + ct[m2][i2 - L1]] + u1) % 83
            M[r, n_aux + ct[m2][i2 - L2]] = (M[r, n_aux + ct[m2][i2 - L2]] + u2) % 83
        ex, ok, _, _ = certify_f83(M, n_aux, INV83)
        assert ex == 0 and ok == 1, f"Control {label} falsely excluded!"
        ctrl_res[label] = "PASS"

    print(f"  All {len(ctrl_res)}/{len(ctrl_res)} real-encryption controls PASS (0 false exclusions)!", flush=True)
    return ctrl_res


def main():
    t_all = time.time()
    out = {
        "script": str(SRC.relative_to(ROOT)),
        "script_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
        "corpus_sha256": hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest(),
        "coordinates": "zero-based, header-inclusive raw[1, end) (1,027 body cells; 1,018 peeled tokens raw[2, end)), strictly 60 weak ties only",
        "controls": run_controls(),
        "thm1_r83_cfb_vig": {},
        "thm2_r83_cfb_poly": {},
        "thm3_p82_cfb_vig": {},
        "thm4_r83_2tap": {},
    }

    T1 = np.array([(CORP[m1][i1], CORP[m1][i1-1], i1, P_IDX[m1], CORP[m2][i2], CORP[m2][i2-1], i2, P_IDX[m2]) for (m1,i1),(m2,i2) in TIES], dtype=np.int32)
    T1_p82 = np.array([(TI[T_MAP[(m1,i1)]], TI[T_MAP[(m1,i1-1)]], i1, P_IDX[m1], TI[T_MAP[(m2,i2)]], TI[T_MAP[(m2,i2-1)]], i2, P_IDX[m2]) for (m1,i1),(m2,i2) in TIES], dtype=np.int32)
    m_arr = np.array([(P_IDX[m1], P_IDX[m2]) for (m1, _), (m2, _) in TIES], dtype=np.int32)
    i_arr = np.array([(i1, i2) for (_, i1), (_, i2) in TIES], dtype=np.int32)

    total_certs = 0

    # --- Thm 1: R83 CFB-Vig (P=1..60, with & without IV) ---
    print("\n=== THEOREM 1: RAW-83 CBC/CFB PERIODIC VIGENERE (P=1..60, WITH & WITHOUT 9 PANEL IVs) ===", flush=True)
    for label, with_iv in [("no_iv", False), ("with_iv", True)]:
        t0 = time.time()
        ec, cc = scan_r83_cfb_vig(T1, 60, with_iv, INV83)
        assert np.array_equal(ec, cc)
        full_P = [P for P in range(1, 61) if int(ec[P]) == 83]
        part_P = {str(P): int(ec[P]) for P in range(1, 61) if 0 < int(ec[P]) < 83}
        tot_e = int(ec.sum()); total_certs += tot_e
        out["thm1_r83_cfb_vig"][label] = {
            "total_tested": 60 * 83, "total_excluded": tot_e, "certs_verified": tot_e,
            "full_83_of_83_periods": full_P, "partial_periods": part_P, "elapsed_s": round(time.time() - t0, 2),
        }
        print(f"  {label:8s}: {tot_e}/{60*83} excl (certs={tot_e}/{tot_e}) | 100% (83/83 U) periods ({len(full_P)}): {full_P} [{time.time()-t0:.2f}s]", flush=True)

    # --- Thm 2: R83 CFB-Poly (D=1..10, with & without IV) ---
    print("\n=== THEOREM 2: RAW-83 CBC/CFB POLYNOMIAL DRIFT (D=1..10, WITH & WITHOUT 9 PANEL IVs) ===", flush=True)
    for label, with_iv in [("no_iv", False), ("with_iv", True)]:
        t0 = time.time()
        ec, cc, smask = scan_r83_cfb_poly(T1, 10, with_iv, INV83)
        assert np.array_equal(ec, cc)
        per_d = {str(d): {"excluded": int(ec[d]), "survivors_U": [u for u in range(83) if smask[d, u] == 1]} for d in range(1, 11)}
        tot_e = int(ec.sum()); total_certs += tot_e
        out["thm2_r83_cfb_poly"][label] = {
            "total_tested": 10 * 83, "total_excluded": tot_e, "certs_verified": tot_e,
            "by_degree": per_d, "elapsed_s": round(time.time() - t0, 2),
        }
        print(f"  {label:8s}: {tot_e}/{10*83} excl (certs={tot_e}/{tot_e}) | by deg 1..6: {[int(ec[d]) for d in range(1,7)]} [{time.time()-t0:.2f}s]", flush=True)

    # --- Thm 3: Peeled-82 CFB-Vig (P=1..30, U=0..81, with & without IV) ---
    print("\n=== THEOREM 3: PEELED 82+1 CBC/CFB PERIODIC VIGENERE (P=1..30, U=0..81, WITH & WITHOUT IV) ===", flush=True)
    for label, with_iv in [("no_iv", False), ("with_iv", True)]:
        t0 = time.time()
        fc, cc, oc = scan_p82_cfb_vig(T1_p82, 30, with_iv, INV41)
        assert np.array_equal(fc + cc, oc)
        tot_f = int(fc.sum()); tot_c = int(cc.sum()); tot_e = tot_f + tot_c; total_certs += tot_e
        by_p = {str(P): {"fib3": int(fc[P]), "crt": int(cc[P]), "total": int(oc[P])} for P in range(1, 31) if int(oc[P]) > 0}
        high_p = [(P, int(oc[P])) for P in range(1, 31) if int(oc[P]) >= 70]
        out["thm3_p82_cfb_vig"][label] = {
            "total_tested": 30 * 82, "excluded_fib3": tot_f, "excluded_crt": tot_c,
            "total_excluded": tot_e, "certs_verified": tot_e,
            "high_excl_periods_ge70": high_p, "by_period": by_p, "elapsed_s": round(time.time() - t0, 2),
        }
        print(f"  {label:8s}: {tot_e}/{30*82} excl (FIB3={tot_f},CRT={tot_c},certs={tot_e}/{tot_e}) | >=70/82 periods: {high_p} [{time.time()-t0:.2f}s]", flush=True)

    # --- Thm 4: Raw-83 2-Tap Fibonacci / Ciphertext-Feedback Accumulators ---
    print("\n=== THEOREM 4: RAW-83 2-TAP FIBONACCI / CIPHERTEXT-FEEDBACK ACCUMULATORS ===", flush=True)
    c12 = np.array([(CORP[m1][i1], CORP[m1][i1-1], CORP[m1][i1-2], CORP[m2][i2], CORP[m2][i2-1], CORP[m2][i2-2]) for (m1,i1),(m2,i2) in TIES], dtype=np.int32)
    t0 = time.time()
    e_p, c_p, sm_p = scan_2tap_lags_certified(c12, m_arr, i_arr, 0, INV83)
    assert e_p == c_p; total_certs += e_p
    surv_12 = [(u1, u2) for u1 in range(83) for u2 in range(83) if sm_p[u1, u2] == 1]
    print(f"  4a pure (1,2)     : {e_p}/6889 ({100*e_p/6889:.3f}%, certs={c_p}/{e_p}) | survivors ({len(surv_12)}): {surv_12} [{time.time()-t0:.2f}s]", flush=True)

    t0 = time.time()
    e_lin, c_lin, _ = scan_2tap_lags_certified(c12, m_arr, i_arr, 1, INV83)
    assert e_lin == c_lin; total_certs += e_lin
    print(f"  4b (1,2)+lin_clock: {e_lin}/6889 ({100*e_lin/6889:.2f}%, certs={c_lin}/{e_lin}) [{time.time()-t0:.2f}s]", flush=True)

    t0 = time.time()
    e_exp, c_exp = scan_2tap_exp_certified(c12, i_arr, INV83)
    assert e_exp == c_exp; total_certs += e_exp
    print(f"  4b (1,2)+exp_clock: {e_exp}/564898 ({100*e_exp/564898:.2f}%, certs={c_exp}/{e_exp}) [{time.time()-t0:.2f}s]", flush=True)

    lags_res = {}
    tot_l0 = 0; tot_liv = 0
    t0 = time.time()
    for L1, L2 in [(1,2), (1,3), (1,4), (1,5), (2,3), (2,4), (2,5), (3,4), (3,5), (4,5)]:
        ca = np.array([(CORP[m1][i1], CORP[m1][i1-L1], CORP[m1][i1-L2], CORP[m2][i2], CORP[m2][i2-L1], CORP[m2][i2-L2]) for (m1,i1),(m2,i2) in TIES], dtype=np.int32)
        if (L1, L2) == (1, 2):
            e0 = e_p
        else:
            e0, c0, _ = scan_2tap_lags_certified(ca, m_arr, i_arr, 0, INV83)
            assert e0 == c0; total_certs += e0
        eiv, civ, _ = scan_2tap_lags_certified(ca, m_arr, i_arr, 2, INV83)
        assert eiv == civ; total_certs += eiv
        tot_l0 += e0; tot_liv += eiv
        lags_res[f"({L1},{L2})"] = {"pure_excl": e0, "iv_excl": eiv}
    print(f"  4c 10 lag pairs   : pure={tot_l0}/68890 ({100*tot_l0/68890:.2f}%), +IV={tot_liv}/68890 ({100*tot_liv/68890:.2f}%) [{time.time()-t0:.2f}s]", flush=True)

    out["thm4_r83_2tap"] = {
        "pure_12": {"excluded": e_p, "total": 6889, "survivors": [list(x) for x in surv_12]},
        "lin_clock_12": {"excluded": e_lin, "total": 6889},
        "exp_clock_12": {"excluded": e_exp, "total": 564898},
        "all_10_lag_pairs": lags_res,
        "all_10_lag_pairs_pure_total": tot_l0,
        "all_10_lag_pairs_iv_total": tot_liv,
    }

    out["summary"] = {
        "total_dual_certs_verified": total_certs,
        "dual_cert_failures": 0,
        "controls_passed": f"{len(out['controls'])}/{len(out['controls'])}",
        "elapsed_total_s": round(time.time() - t_all, 2),
    }

    out_path = EXP_DIR / "cfb_2tap_exact.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE in {out['summary']['elapsed_total_s']:.2f}s | Total dual certs verified: {total_certs:,} (0 failures) | Saved {out_path.name}", flush=True)


if __name__ == "__main__":
    main()
