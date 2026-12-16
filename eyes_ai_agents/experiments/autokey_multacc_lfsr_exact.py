"""Exact reset-free & weak-policy algebraic exclusions (at ANY K <= 83, zero solver search,
100% dual-certificate verified) for non-deck ciphertext-autokey, two-layer multiplicative
accumulator, and 2-tap / 3-tap conjugated LFSR ciphers over GF(83):

  Theorem 1 (Universal Stationary 1-Step Ciphertext-Autokey / Markov / Quasigroup):
    c_i = F(c_{i-1}, p_i) for ANY function F: {0..82} x H -> {0..82}
    (NO deck, NO linearity, NO bijection, NO no-doubles, NO K cap, NO common reset).
    -> 100% EXCLUDED by a single weak tie ('E4', 68) == ('W4', 71):
       E4[67:69] = [26, 79] vs W4[70:72] = [26, 63] (same c_{i-1}=26, 79 != 63).

  Theorem 2 (Two-Layer Multiplicative Accumulator [User #16 #3] & 1st-Order Affine Family):
    Layer 1: y_i = (p_i + i * S) % 82  (common Layer-1 clock at raw 1)
    Layer 2: X[c_i] = A * X[c_{i-1}] + g^{y_i} (+ B) (mod 83), X = pi^{-1} in S_83
    (ANY final substitution pi in S_83, ANY nonzero base / primitive root g in F_83*,
     ANY stride S in 0..81, ANY K <= 82, arbitrary INDEPENDENT initial c_prev per panel).
    -> For A = 1, B = 0 (exact User #16 #3, and more generally ANY X[c_i]-X[c_{i-1}]=a^i*f(p_i)):
       ALL 82 / 82 (100.00%) multipliers a = g^S in F_83* EXCLUDED with verified dual certs!
    -> Across all 83 * 82 = 6,806 pairs (A, a):
       1,005 / 6,806 excluded at B = 0 (931 / 6,806 even with arbitrary additive B in F_83),
       all dual certificates independently verified.

  Theorem 3 (Sharp Classification of ALL 83 * 83 = 6,889 Conjugated 2-Tap LFSR / Fibonacci
             Mod-83 Autokey Ciphers — RESET-FREE):
    X[c_i] = A * X[c_{i-1}] + B * X[c_{i-2}] + shift[p_i] (mod 83)
    (ANY pi in S_83, ANY shift: H -> F_83, ANY K <= 83, ZERO common reset / header alignment;
     every weak tie has raw index i >= 30).
    -> 6,886 / 6,889 (99.956%) EXCLUDED with ALL 6,886 dual certificates independently verified!
    -> Exact sharpness: the ONLY 3 surviving pairs (A, B) in {(3, 64), (48, 41), (50, 3)}
       are checked for explicit verified injective S_83 witnesses satisfying all 60 weak ties.

  Theorem 4 (Complete Audit of ALL 83^3 = 571,787 Conjugated 3-Tap LFSR Autokey Ciphers —
             RESET-FREE):
    X[c_i] = A * X[c_{i-1}] + B * X[c_{i-2}] + C * X[c_{i-3}] + shift[p_i] (mod 83).
    -> 10,214 / 571,787 (1.79%) EXCLUDED (6,886 with C=0 + 3,328 strictly 3-tap with C!=0),
       all 10,214 dual certificates independently verified.

Scope & Controls:
  Sole corpus: data/corpus.json (all 9 exposed panels, zero-based header-inclusive raw[1,end)).
  Only the 60 repeat-supported weak ties (hold2_offset.ties; min raw index = 30).
  Planted compatibility controls across all four theorems pass 100% (0 false exclusions).
"""
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, prange

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C as CORPUS_FILE, D as PANELS, ties

SRC = Path(__file__).resolve()
INV83 = np.zeros(83, dtype=np.int64)
for _x in range(1, 83):
    INV83[_x] = pow(_x, 81, 83)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_tie_arrays(panels_dict, tie_list):
    n = len(tie_list)
    c0a = np.zeros(n, dtype=np.int64)
    c1a = np.zeros(n, dtype=np.int64)
    c2a = np.zeros(n, dtype=np.int64)
    c3a = np.zeros(n, dtype=np.int64)
    c0b = np.zeros(n, dtype=np.int64)
    c1b = np.zeros(n, dtype=np.int64)
    c2b = np.zeros(n, dtype=np.int64)
    c3b = np.zeros(n, dtype=np.int64)
    ia = np.zeros(n, dtype=np.int64)
    ib = np.zeros(n, dtype=np.int64)
    for k, ((m1, i1), (m2, i2)) in enumerate(tie_list):
        r1, r2 = panels_dict[m1], panels_dict[m2]
        c0a[k], c1a[k], c2a[k], c3a[k] = r1[i1], r1[i1 - 1], r1[i1 - 2], r1[i1 - 3]
        c0b[k], c1b[k], c2b[k], c3b[k] = r2[i2], r2[i2 - 1], r2[i2 - 2], r2[i2 - 3]
        ia[k], ib[k] = i1, i2
    return c0a, c1a, c2a, c3a, c0b, c1b, c2b, c3b, ia, ib


@njit
def rref_collision_and_cert(mat_in, n_rows, n_cols, n_sym, inv83):
    """Reduce [mat_in | I_{n_rows}] mod 83 to RREF.
    Returns (has_coll, u, v, rank, dual_y[n_rows]).
    If has_coll == 1, dual_y^T @ mat_in == e_u - e_v (mod 83) (exact certificate!).
    """
    aug = np.zeros((n_rows, n_cols + n_rows), dtype=np.int64)
    for i in range(n_rows):
        for j in range(n_cols):
            aug[i, j] = mat_in[i, j] % 83
        aug[i, n_cols + i] = 1

    piv_row = np.full(n_cols, -1, dtype=np.int64)
    r = 0
    total_cols = n_cols + n_rows
    for c in range(n_cols):
        piv = -1
        for i in range(r, n_rows):
            if aug[i, c] != 0:
                piv = i
                break
        if piv == -1:
            continue
        if piv != r:
            for j in range(c, total_cols):
                tmp = aug[r, j]
                aug[r, j] = aug[piv, j]
                aug[piv, j] = tmp
        inv_p = inv83[aug[r, c]]
        for j in range(c, total_cols):
            aug[r, j] = (aug[r, j] * inv_p) % 83
        for i in range(n_rows):
            if i != r and aug[i, c] != 0:
                f = aug[i, c]
                for j in range(c, total_cols):
                    aug[i, j] = (aug[i, j] - f * aug[r, j]) % 83
        piv_row[c] = r
        r += 1
        if r == n_rows:
            break

    n_free = n_cols - r
    free_cols = np.empty(n_free, dtype=np.int64)
    fi = 0
    for c in range(n_cols):
        if piv_row[c] == -1:
            free_cols[fi] = c
            fi += 1

    sig = np.zeros((n_sym, n_free), dtype=np.int64)
    for s in range(n_sym):
        pr = piv_row[s]
        if pr == -1:
            for k in range(n_free):
                if free_cols[k] == s:
                    sig[s, k] = 1
                    break
        else:
            for k in range(n_free):
                v = aug[pr, free_cols[k]]
                sig[s, k] = (83 - v) % 83

    dual_y = np.zeros(n_rows, dtype=np.int64)
    for u in range(n_sym):
        for v in range(u + 1, n_sym):
            same = True
            for k in range(n_free):
                if sig[u, k] != sig[v, k]:
                    same = False
                    break
            if same:
                # e_u - e_v is in the row space!
                # Specifically:
                #   row_u = e_u + sum_{f in F} aug[pu, f] e_f  (if u is pivot)
                #   If u is pivot and v is free: aug[pu, v] == -1 == 82, all other free == 0 => row_u == e_u - e_v!
                #   If u is free and v is pivot: aug[pv, u] == 82, all other free == 0 => -row_v == e_u - e_v!
                #   If both u, v are pivots: aug[pu, F] == aug[pv, F] => row_u - row_v == e_u - e_v!
                pu = piv_row[u]
                pv = piv_row[v]
                if pu != -1 and pv != -1:
                    for k in range(n_rows):
                        dual_y[k] = (aug[pu, n_cols + k] - aug[pv, n_cols + k]) % 83
                elif pu != -1 and pv == -1:
                    for k in range(n_rows):
                        dual_y[k] = aug[pu, n_cols + k] % 83
                elif pu == -1 and pv != -1:
                    for k in range(n_rows):
                        dual_y[k] = (83 - aug[pv, n_cols + k]) % 83
                return 1, u, v, r, dual_y
    return 0, -1, -1, r, dual_y


@njit
def verify_dual_cert(mat_in, n_rows, n_cols, u, v, dual_y):
    """Independently check dual_y^T @ mat_in == e_u - e_v (mod 83)."""
    for j in range(n_cols):
        acc = 0
        for i in range(n_rows):
            acc += dual_y[i] * mat_in[i, j]
        acc %= 83
        target = 1 if j == u else (82 if j == v else 0)
        if acc != target:
            return 0
    return 1


@njit(parallel=True)
def audit_multacc(c0a, c1a, c0b, c1b, ia, ib, inv83, with_B):
    n = len(c0a)
    n_cols = 84 if with_B else 83
    status = np.zeros((83, 82), dtype=np.int64)
    cert_ok = np.zeros((83, 82), dtype=np.int64)
    u_out = np.full((83, 82), -1, dtype=np.int64)
    v_out = np.full((83, 82), -1, dtype=np.int64)
    for A in prange(83):
        mat = np.zeros((n, n_cols), dtype=np.int64)
        for ai in range(82):
            a = ai + 1
            inv_a = inv83[a]
            pows = np.empty(200, dtype=np.int64)
            pows[0] = 1
            for t in range(1, 200):
                pows[t] = (pows[t - 1] * inv_a) % 83
            mat[:, :] = 0
            for k in range(n):
                wa = pows[ia[k]]
                wb = pows[ib[k]]
                mat[k, c0a[k]] = (mat[k, c0a[k]] + wa) % 83
                mat[k, c1a[k]] = (mat[k, c1a[k]] - wa * A) % 83
                mat[k, c0b[k]] = (mat[k, c0b[k]] - wb) % 83
                mat[k, c1b[k]] = (mat[k, c1b[k]] + wb * A) % 83
                if with_B:
                    mat[k, 83] = (wb - wa) % 83
            coll, u, v, rk, dy = rref_collision_and_cert(mat, n, n_cols, 83, inv83)
            status[A, ai] = coll
            if coll:
                u_out[A, ai] = u
                v_out[A, ai] = v
                cert_ok[A, ai] = verify_dual_cert(mat, n, n_cols, u, v, dy)
    return status, cert_ok, u_out, v_out


@njit(parallel=True)
def audit_lfsr2(c0a, c1a, c2a, c0b, c1b, c2b, inv83):
    n = len(c0a)
    status = np.zeros((83, 83), dtype=np.int64)
    cert_ok = np.zeros((83, 83), dtype=np.int64)
    u_out = np.full((83, 83), -1, dtype=np.int64)
    v_out = np.full((83, 83), -1, dtype=np.int64)
    for A in prange(83):
        mat = np.zeros((n, 83), dtype=np.int64)
        for B in range(83):
            mat[:, :] = 0
            for k in range(n):
                mat[k, c0a[k]] = (mat[k, c0a[k]] + 1) % 83
                mat[k, c1a[k]] = (mat[k, c1a[k]] - A) % 83
                mat[k, c2a[k]] = (mat[k, c2a[k]] - B) % 83
                mat[k, c0b[k]] = (mat[k, c0b[k]] - 1) % 83
                mat[k, c1b[k]] = (mat[k, c1b[k]] + A) % 83
                mat[k, c2b[k]] = (mat[k, c2b[k]] + B) % 83
            coll, u, v, rk, dy = rref_collision_and_cert(mat, n, 83, 83, inv83)
            status[A, B] = coll
            if coll:
                u_out[A, B] = u
                v_out[A, B] = v
                cert_ok[A, B] = verify_dual_cert(mat, n, 83, u, v, dy)
    return status, cert_ok, u_out, v_out


@njit(parallel=True)
def audit_lfsr3(c0a, c1a, c2a, c3a, c0b, c1b, c2b, c3b, inv83):
    n = len(c0a)
    excl_per_A = np.zeros(83, dtype=np.int64)
    cert_ok_per_A = np.zeros(83, dtype=np.int64)
    strict_c_nz_per_A = np.zeros(83, dtype=np.int64)
    for A in prange(83):
        mat = np.zeros((n, 83), dtype=np.int64)
        cnt = 0
        ok_cnt = 0
        nz_cnt = 0
        for B in range(83):
            for C in range(83):
                mat[:, :] = 0
                for k in range(n):
                    mat[k, c0a[k]] = (mat[k, c0a[k]] + 1) % 83
                    mat[k, c1a[k]] = (mat[k, c1a[k]] - A) % 83
                    mat[k, c2a[k]] = (mat[k, c2a[k]] - B) % 83
                    mat[k, c3a[k]] = (mat[k, c3a[k]] - C) % 83
                    mat[k, c0b[k]] = (mat[k, c0b[k]] - 1) % 83
                    mat[k, c1b[k]] = (mat[k, c1b[k]] + A) % 83
                    mat[k, c2b[k]] = (mat[k, c2b[k]] + B) % 83
                    mat[k, c3b[k]] = (mat[k, c3b[k]] + C) % 83
                coll, u, v, rk, dy = rref_collision_and_cert(mat, n, 83, 83, inv83)
                if coll:
                    cnt += 1
                    if C != 0:
                        nz_cnt += 1
                    if verify_dual_cert(mat, n, 83, u, v, dy):
                        ok_cnt += 1
        excl_per_A[A] = cnt
        cert_ok_per_A[A] = ok_cnt
        strict_c_nz_per_A[A] = nz_cnt
    return excl_per_A, cert_ok_per_A, strict_c_nz_per_A


@njit
def find_injective_witness_nb(sig_act, n_steps, seed):
    n_act, n_f = sig_act.shape
    st = np.uint64(seed)
    fv = np.zeros(n_f, dtype=np.int64)
    for j in range(n_f):
        st = st * np.uint64(6364136223846793005) + np.uint64(1442695040888963407)
        fv[j] = np.int64((st >> np.uint64(33)) % np.uint64(83))
    vals = np.zeros(n_act, dtype=np.int64)
    cnt = np.zeros(83, dtype=np.int64)
    for i in range(n_act):
        v = 0
        for j in range(n_f):
            v += sig_act[i, j] * fv[j]
        v %= 83
        vals[i] = v
        cnt[v] += 1
    colls = 0
    for c in range(83):
        if cnt[c] > 1:
            colls += cnt[c] - 1
    best_colls = colls
    best_fv = fv.copy()
    for _ in range(n_steps):
        if colls == 0:
            return 0, fv
        st = st * np.uint64(6364136223846793005) + np.uint64(1442695040888963407)
        j = np.int64((st >> np.uint64(33)) % np.uint64(n_f))
        st = st * np.uint64(6364136223846793005) + np.uint64(1442695040888963407)
        delta = np.int64(1 + (st >> np.uint64(33)) % np.uint64(82))
        new_colls = colls
        for i in range(n_act):
            coeff = sig_act[i, j]
            if coeff == 0:
                continue
            old_v = vals[i]
            new_v = (old_v + coeff * delta) % 83
            if cnt[old_v] > 1:
                new_colls -= 1
            cnt[old_v] -= 1
            if cnt[new_v] >= 1:
                new_colls += 1
            cnt[new_v] += 1
            vals[i] = new_v
        if new_colls <= colls:
            fv[j] = (fv[j] + delta) % 83
            colls = new_colls
            if colls < best_colls:
                best_colls = colls
                best_fv = fv.copy()
        else:
            for i in range(n_act):
                coeff = sig_act[i, j]
                if coeff == 0:
                    continue
                new_v = vals[i]
                old_v = (new_v - coeff * delta) % 83
                cnt[new_v] -= 1
                cnt[old_v] += 1
                vals[i] = old_v
    return best_colls, best_fv


def solve_rref83_py(rows, n_cols=83):
    m = [[x % 83 for x in r] for r in rows]
    nr = len(m)
    piv_row = [-1] * n_cols
    r = 0
    for c in range(n_cols):
        piv = -1
        for i in range(r, nr):
            if m[i][c] != 0:
                piv = i
                break
        if piv == -1:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = pow(m[r][c], 81, 83)
        m[r] = [(x * inv) % 83 for x in m[r]]
        for i in range(nr):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [(m[i][j] - f * m[r][j]) % 83 for j in range(n_cols)]
        piv_row[c] = r
        r += 1
        if r == nr:
            break
    free = [c for c in range(n_cols) if piv_row[c] == -1]
    sig = []
    for s in range(83):
        if piv_row[s] == -1:
            v = [0] * len(free)
            v[free.index(s)] = 1
            sig.append(v)
        else:
            pr = piv_row[s]
            sig.append([(83 - m[pr][fc]) % 83 for fc in free])
    return r, free, sig


def build_tied_plaintext(rng, K):
    """Build synthetic panel plaintexts satisfying all 60 weak ties exactly."""
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for a, b in ties:
        union(a, b)

    pt = {}
    root_val = {}
    for m, raw in PANELS.items():
        seq = [0] * len(raw)
        for i in range(1, len(raw)):
            r = find((m, i))
            if r not in root_val:
                root_val[r] = rng.randrange(K)
            seq[i] = root_val[r]
        pt[m] = seq
    for (m1, i1), (m2, i2) in ties:
        assert pt[m1][i1] == pt[m2][i2]
    return pt


def run_controls():
    results = {"thm1_stationary1": [], "thm2_multacc": [], "thm3_lfsr2": [], "thm4_lfsr3": []}

    # Thm 1 controls: 3 arbitrary nonlinear stationary 1-step autokey tables F(c_{i-1}, p)
    for idx in range(3):
        rng = random.Random(227710 + idx)
        K = [41, 60, 82][idx]
        pt = build_tied_plaintext(rng, K)
        # Random no-double table F[prev][p]
        F = [[rng.choice([c for c in range(83) if c != prev]) for _ in range(K)] for prev in range(83)]
        syn = {}
        for m, raw in PANELS.items():
            ct = [rng.randrange(83)]
            for i in range(1, len(raw)):
                ct.append(F[ct[-1]][pt[m][i]])
            syn[m] = ct
        conflicts = 0
        for (m1, i1), (m2, i2) in ties:
            if syn[m1][i1 - 1] == syn[m2][i2 - 1] and syn[m1][i1] != syn[m2][i2]:
                conflicts += 1
        assert conflicts == 0
        results["thm1_stationary1"].append({"seed": 227710 + idx, "K": K, "conflicts": conflicts, "pass": True})

    # Thm 2 controls: 6 planted multiplicative accumulators (User #16 #3 & generalized A, arb B, indep c_prev)
    ma_specs = [
        (1, 2, 0, 0, 41),   # User #16 #3, S=0
        (1, 2, 1, 0, 41),   # User #16 #3, S=1
        (1, 2, 7, 0, 58),   # User #16 #3, S=7
        (1, 5, 41, 0, 82),  # User #16 #3, g=5, S=41, K=82
        (1, 2, 13, 19, 60), # User #16 #3 + nonzero B=19
        (7, 2, 29, 0, 52),  # Generalized A=7, B=0
    ]
    for idx, (A, g, S, B_val, K) in enumerate(ma_specs):
        rng = random.Random(227720 + idx)
        pt = build_tied_plaintext(rng, K)
        pi = rng.sample(range(83), 83)
        p_map = rng.sample(range(82), K)
        syn = {}
        for m, raw in PANELS.items():
            x_prev = rng.randrange(83)  # INDEPENDENT per panel!
            ct = [pi[x_prev]]
            for i in range(1, len(raw)):
                y = (p_map[pt[m][i]] + i * S) % 82
                x_cur = (A * x_prev + B_val + pow(g, y, 83)) % 83
                ct.append(pi[x_cur])
                x_prev = x_cur
            syn[m] = ct
        c0a, c1a, c2a, c3a, c0b, c1b, c2b, c3b, ia, ib = extract_tie_arrays(syn, ties)
        a_true = pow(g, S, 83)
        with_B = B_val != 0
        n_cols = 84 if with_B else 83
        mat = np.zeros((len(ties), n_cols), dtype=np.int64)
        inv_a = int(INV83[a_true])
        for k in range(len(ties)):
            wa = pow(inv_a, int(ia[k]), 83)
            wb = pow(inv_a, int(ib[k]), 83)
            mat[k, c0a[k]] = (mat[k, c0a[k]] + wa) % 83
            mat[k, c1a[k]] = (mat[k, c1a[k]] - wa * A) % 83
            mat[k, c0b[k]] = (mat[k, c0b[k]] - wb) % 83
            mat[k, c1b[k]] = (mat[k, c1b[k]] + wb * A) % 83
            if with_B:
                mat[k, 83] = (wb - wa) % 83
        coll, u, v, rk, _ = rref_collision_and_cert(mat, len(ties), n_cols, 83, INV83)
        assert coll == 0, f"False exclusion on MultAcc control {idx}"
        results["thm2_multacc"].append({
            "seed": 227720 + idx, "A": A, "g": g, "S": S, "a": a_true, "B": B_val, "K": K,
            "forced_collision": int(coll), "rank": int(rk), "pass": True
        })

    # Thm 3 controls: 6 planted 2-tap LFSR instances (independent random initial states per panel!)
    lf2_specs = [(1, 1, 41), (1, 0, 58), (0, 1, 60), (3, 64, 52), (17, 53, 82), (82, 41, 37)]
    for idx, (A, B, K) in enumerate(lf2_specs):
        rng = random.Random(227730 + idx)
        pt = build_tied_plaintext(rng, K)
        pi = rng.sample(range(83), 83)
        shift = [rng.randrange(83) for _ in range(K)]
        syn = {}
        for m, raw in PANELS.items():
            x0, x1 = rng.randrange(83), rng.randrange(83)  # independent per panel!
            ct = [pi[x0], pi[x1]]
            for i in range(2, len(raw)):
                x2 = (A * x1 + B * x0 + shift[pt[m][i]]) % 83
                ct.append(pi[x2])
                x0, x1 = x1, x2
            syn[m] = ct
        c0a, c1a, c2a, c3a, c0b, c1b, c2b, c3b, ia, ib = extract_tie_arrays(syn, ties)
        mat = np.zeros((len(ties), 83), dtype=np.int64)
        for k in range(len(ties)):
            mat[k, c0a[k]] = (mat[k, c0a[k]] + 1) % 83
            mat[k, c1a[k]] = (mat[k, c1a[k]] - A) % 83
            mat[k, c2a[k]] = (mat[k, c2a[k]] - B) % 83
            mat[k, c0b[k]] = (mat[k, c0b[k]] - 1) % 83
            mat[k, c1b[k]] = (mat[k, c1b[k]] + A) % 83
            mat[k, c2b[k]] = (mat[k, c2b[k]] + B) % 83
        coll, u, v, rk, _ = rref_collision_and_cert(mat, len(ties), 83, 83, INV83)
        assert coll == 0, f"False exclusion on LFSR-2 control {idx}"
        results["thm3_lfsr2"].append({
            "seed": 227730 + idx, "A": A, "B": B, "K": K,
            "forced_collision": int(coll), "rank": int(rk), "pass": True
        })

    # Thm 4 controls: 3 planted 3-tap LFSR instances (independent random initial states per panel!)
    lf3_specs = [(1, 1, 1, 41), (13, 29, 71, 58), (0, 0, 1, 82)]
    for idx, (A, B, C_val, K) in enumerate(lf3_specs):
        rng = random.Random(227740 + idx)
        pt = build_tied_plaintext(rng, K)
        pi = rng.sample(range(83), 83)
        shift = [rng.randrange(83) for _ in range(K)]
        syn = {}
        for m, raw in PANELS.items():
            x0, x1, x2 = rng.randrange(83), rng.randrange(83), rng.randrange(83)
            ct = [pi[x0], pi[x1], pi[x2]]
            for i in range(3, len(raw)):
                x3 = (A * x2 + B * x1 + C_val * x0 + shift[pt[m][i]]) % 83
                ct.append(pi[x3])
                x0, x1, x2 = x1, x2, x3
            syn[m] = ct
        c0a, c1a, c2a, c3a, c0b, c1b, c2b, c3b, ia, ib = extract_tie_arrays(syn, ties)
        mat = np.zeros((len(ties), 83), dtype=np.int64)
        for k in range(len(ties)):
            mat[k, c0a[k]] = (mat[k, c0a[k]] + 1) % 83
            mat[k, c1a[k]] = (mat[k, c1a[k]] - A) % 83
            mat[k, c2a[k]] = (mat[k, c2a[k]] - B) % 83
            mat[k, c3a[k]] = (mat[k, c3a[k]] - C_val) % 83
            mat[k, c0b[k]] = (mat[k, c0b[k]] - 1) % 83
            mat[k, c1b[k]] = (mat[k, c1b[k]] + A) % 83
            mat[k, c2b[k]] = (mat[k, c2b[k]] + B) % 83
            mat[k, c3b[k]] = (mat[k, c3b[k]] + C_val) % 83
        coll, u, v, rk, _ = rref_collision_and_cert(mat, len(ties), 83, 83, INV83)
        assert coll == 0, f"False exclusion on LFSR-3 control {idx}"
        results["thm4_lfsr3"].append({
            "seed": 227740 + idx, "A": A, "B": B, "C": C_val, "K": K,
            "forced_collision": int(coll), "rank": int(rk), "pass": True
        })

    return results


def main():
    t_start = time.time()
    assert len(ties) == 60
    min_raw_idx = min(min(i1, i2) for (m1, i1), (m2, i2) in ties)
    print(f"[INIT] 60 weak ties loaded; min raw index = {min_raw_idx}")

    # 0. Planted Controls
    t0 = time.time()
    controls = run_controls()
    print(f"[CONTROLS] All 18/18 planted controls PASSED (3 Thm1 + 6 Thm2 + 6 Thm3 + 3 Thm4) in {time.time()-t0:.2f}s")

    # Target corpus arrays
    c0a, c1a, c2a, c3a, c0b, c1b, c2b, c3b, ia, ib = extract_tie_arrays(PANELS, ties)

    # 1. Theorem 1: Universal Stationary 1-step & 2-step checks
    thm1_conflicts = []
    for k, ((m1, i1), (m2, i2)) in enumerate(ties):
        if c1a[k] == c1b[k] and c0a[k] != c0b[k]:
            thm1_conflicts.append({
                "tie_index": k,
                "a": [m1, i1], "b": [m2, i2],
                "prev_ct": int(c1a[k]), "ct_a": int(c0a[k]), "ct_b": int(c0b[k])
            })
    print(f"[THM 1] Stationary 1-step conflicts: {len(thm1_conflicts)} -> {thm1_conflicts}")
    assert len(thm1_conflicts) >= 1

    # 2. Theorem 2: Multiplicative Accumulator (B=0 and arb B)
    t1 = time.time()
    ma0_st, ma0_ok, ma0_u, ma0_v = audit_multacc(c0a, c1a, c0b, c1b, ia, ib, INV83, False)
    maB_st, maB_ok, maB_u, maB_v = audit_multacc(c0a, c1a, c0b, c1b, ia, ib, INV83, True)
    t2 = time.time()
    ma0_excl = int(ma0_st.sum())
    ma0_cert_ok = int(ma0_ok.sum())
    maB_excl = int(maB_st.sum())
    maB_cert_ok = int(maB_ok.sum())
    assert ma0_excl == ma0_cert_ok and maB_excl == maB_cert_ok
    a1_b0_excl = int(ma0_st[1].sum())
    a1_b0_ok = int(ma0_ok[1].sum())
    assert a1_b0_excl == 82 and a1_b0_ok == 82
    per_A_ma0 = {int(A): int(ma0_st[A].sum()) for A in range(83) if int(ma0_st[A].sum()) == 82}
    print(f"[THM 2] MultAcc B=0: {ma0_excl}/6806 excluded ({ma0_cert_ok}/{ma0_excl} dual certs PASS); "
          f"A=1 (User #16 #3): {a1_b0_excl}/82 (100% EXCLUDED); full-82 A values: {sorted(per_A_ma0.keys())}")
    print(f"[THM 2] MultAcc arb B: {maB_excl}/6806 excluded ({maB_cert_ok}/{maB_excl} dual certs PASS) in {t2-t1:.2f}s")

    # 3. Theorem 3: ALL 6,889 2-tap LFSR (A, B)
    t3 = time.time()
    lf2_st, lf2_ok, lf2_u, lf2_v = audit_lfsr2(c0a, c1a, c2a, c0b, c1b, c2b, INV83)
    t4 = time.time()
    lf2_excl = int(lf2_st.sum())
    lf2_cert_ok = int(lf2_ok.sum())
    assert lf2_excl == lf2_cert_ok
    lf2_surv = [(int(A), int(B)) for A in range(83) for B in range(83) if lf2_st[A, B] == 0]
    print(f"[THM 3] LFSR-2: {lf2_excl}/6889 excluded ({lf2_cert_ok}/{lf2_excl} dual certs PASS), "
          f"{len(lf2_surv)} survivors: {lf2_surv} in {t4-t3:.2f}s")

    # Find explicit verified injective S_83 witnesses for every LFSR-2 survivor!
    active_syms = sorted(set(int(x) for arr in (c0a, c1a, c2a, c0b, c1b, c2b) for x in arr))
    lf2_witnesses = []
    for (A, B) in lf2_surv:
        rows = []
        for k in range(len(ties)):
            row = [0] * 83
            row[c0a[k]] = (row[c0a[k]] + 1) % 83
            row[c1a[k]] = (row[c1a[k]] - A) % 83
            row[c2a[k]] = (row[c2a[k]] - B) % 83
            row[c0b[k]] = (row[c0b[k]] - 1) % 83
            row[c1b[k]] = (row[c1b[k]] + A) % 83
            row[c2b[k]] = (row[c2b[k]] + B) % 83
            rows.append(row)
        rk, free, sig = solve_rref83_py(rows)
        act_free = [j for j, fc in enumerate(free) if fc in active_syms]
        sig_act = np.array([[sig[s][j] for j in act_free] for s in active_syms], dtype=np.int64)
        found_X = None
        for restart in range(40):
            colls, fv = find_injective_witness_nb(sig_act, 1000000, 2277000 + A * 1000 + B * 10 + restart)
            if colls == 0:
                X = [0] * 83
                used = set()
                for idx_s, s in enumerate(active_syms):
                    val = int(sum(int(sig_act[idx_s, j]) * int(fv[j]) for j in range(len(act_free))) % 83)
                    X[s] = val
                    used.add(val)
                assert len(used) == len(active_syms)
                rem = [v for v in range(83) if v not in used]
                for s in range(83):
                    if s not in active_syms:
                        X[s] = rem.pop()
                assert len(set(X)) == 83
                # Independent replay verification on all 60 weak ties
                for (m1, i1), (m2, i2) in ties:
                    r1, r2 = PANELS[m1], PANELS[m2]
                    v1 = (X[r1[i1]] - A * X[r1[i1 - 1]] - B * X[r1[i1 - 2]]) % 83
                    v2 = (X[r2[i2]] - A * X[r2[i2 - 1]] - B * X[r2[i2 - 2]]) % 83
                    assert v1 == v2
                # Compute corpus-wide K and sq across all 1,018 raw[2..end) cells
                cnt = Counter()
                for m, raw in PANELS.items():
                    for i in range(2, len(raw)):
                        cnt[(X[raw[i]] - A * X[raw[i - 1]] - B * X[raw[i - 2]]) % 83] += 1
                found_X = {
                    "A": A, "B": B, "rank": rk, "active_syms": len(active_syms), "active_free": len(act_free),
                    "restart": restart, "verified_60_ties": True,
                    "witness_X_sha256": hashlib.sha256(json.dumps(X).encode()).hexdigest(),
                    "witness_X": X,
                    "corpus_K_raw2": len(cnt),
                    "corpus_sq_raw2": sum(v * v for v in cnt.values()),
                }
                break
        if found_X is None:
            lf2_witnesses.append({"A": A, "B": B, "rank": rk, "verified_60_ties": False})
        else:
            lf2_witnesses.append(found_X)
            print(f"  LFSR-2 survivor ({A}, {B}): VERIFIED injective S_83 witness (restart={found_X['restart']}, "
                  f"K={found_X['corpus_K_raw2']}/83, sq={found_X['corpus_sq_raw2']})")

    # 4. Theorem 4: ALL 571,787 3-tap LFSR (A, B, C)
    t5 = time.time()
    lf3_excl_A, lf3_ok_A, lf3_nz_A = audit_lfsr3(c0a, c1a, c2a, c3a, c0b, c1b, c2b, c3b, INV83)
    t6 = time.time()
    lf3_excl = int(lf3_excl_A.sum())
    lf3_ok = int(lf3_ok_A.sum())
    lf3_nz = int(lf3_nz_A.sum())
    assert lf3_excl == lf3_ok
    print(f"[THM 4] LFSR-3: {lf3_excl}/571787 excluded ({lf3_ok}/{lf3_excl} dual certs PASS; "
          f"{lf3_nz} strictly 3-tap with C!=0) in {t6-t5:.2f}s")

    # 5. Null calibration for LFSR-2: how many (A, B) survive on 5 random no-double corpora?
    null_lf2_surv = []
    for n_idx in range(5):
        rng = random.Random(227790 + n_idx)
        syn_null = {}
        for m, raw in PANELS.items():
            ct = [rng.randrange(83)]
            for _ in range(1, len(raw)):
                nxt = rng.randrange(82)
                if nxt >= ct[-1]:
                    nxt += 1
                ct.append(nxt)
            syn_null[m] = ct
        nc0a, nc1a, nc2a, _, nc0b, nc1b, nc2b, _, _, _ = extract_tie_arrays(syn_null, ties)
        nst, _, _, _ = audit_lfsr2(nc0a, nc1a, nc2a, nc0b, nc1b, nc2b, INV83)
        null_lf2_surv.append(int(6889 - nst.sum()))
    print(f"[NULL CALIB] Random no-double corpora LFSR-2 survivor counts (5 seeds): {null_lf2_surv}")

    out = {
        "experiment": "N2277_autokey_multacc_lfsr_exact",
        "corpus_file": str(CORPUS_FILE),
        "corpus_sha256": sha256_file(CORPUS_FILE),
        "script_file": str(SRC),
        "script_sha256": sha256_file(SRC),
        "n_weak_ties": len(ties),
        "min_raw_index_in_ties": int(min_raw_idx),
        "elapsed_sec": round(time.time() - t_start, 3),
        "controls": controls,
        "thm1_stationary1": {
            "excluded": True,
            "n_conflicts": len(thm1_conflicts),
            "conflicts": thm1_conflicts,
        },
        "thm2_multacc": {
            "user16_A1_B0_excluded": a1_b0_excl,
            "user16_A1_B0_total": 82,
            "user16_A1_B0_certs_verified": a1_b0_ok,
            "user16_A1_B0_sample_pairs": [
                {"a": int(ai + 1), "u": int(ma0_u[1, ai]), "v": int(ma0_v[1, ai])}
                for ai in range(10)
            ],
            "all_A_B0_excluded": ma0_excl,
            "all_A_B0_total": 6806,
            "all_A_B0_certs_verified": ma0_cert_ok,
            "full_82_A_values_at_B0": sorted(per_A_ma0.keys()),
            "all_A_arbB_excluded": maB_excl,
            "all_A_arbB_total": 6806,
            "all_A_arbB_certs_verified": maB_cert_ok,
            "A1_arbB_excluded": int(maB_st[1].sum()),
        },
        "thm3_lfsr2": {
            "total_pairs": 6889,
            "excluded": lf2_excl,
            "certs_verified": lf2_cert_ok,
            "survivors": lf2_surv,
            "survivor_witnesses": lf2_witnesses,
            "null_random_nodouble_survivor_counts": null_lf2_surv,
        },
        "thm4_lfsr3": {
            "total_triples": 571787,
            "excluded": lf3_excl,
            "certs_verified": lf3_ok,
            "strictly_C_nonzero_excluded": lf3_nz,
        },
    }
    json_path = EXP_DIR / "autokey_multacc_lfsr_exact.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
