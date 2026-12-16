"""
N2288: Exact weak-policy & Layer-1-reset-free algebraic exclusions for peeled 82+1
hidden-card two-layer ciphers over Z_82 ~= F_41 x F_2 (any K <= 82, 100% dual-cert verified).

Architecture (User #16 #2/#6 separated two-layer model):
  Layer 1 produces inner symbol y_i in Z_82 from plaintext p_i.
  Layer 2 emits c_i = outer_deck[y_i] and swaps outer_deck[y_i] <-> outer_deck[82].
  Under common raw1 reset of outer_deck, tracing swap(y, 82) across raw[2, end)
  yields the exact peeled inner token stream T[m, i] (1,018 cells, 82 distinct tokens)
  up to a single secret bijection X: V_82 -> Z_82 (y_{m,i} = X[T_{m,i}]).

Because Z_82 -> Z_41 is strictly 2-to-1 and Z_82 ~= Z_41 x Z_2 by CRT, any bijection
X: V_82 -> Z_82 MUST satisfy:
  (A) No 3 distinct tokens u, v, w can satisfy X[u] == X[v] == X[w] (mod 41) [FIB3];
  (B) Every forced mod-41 pair X[u] == X[v] (mod 41) (u != v) MUST satisfy
      X[u] + X[v] == 1 (mod 2), which must be consistent with all mod-2 linear
      equations [CRT_PARITY].

Every single exclusion is independently verified by explicit dual vectors (lam41 over F_41,
lam2 over F_2) multiplied directly against the raw tie-equation matrix M.
All tests use strictly data/corpus.json raw[1, end) and the 60 repeat-supported weak ties
only, with NO alphabet cap (any K <= 82) and NO language/class/layout assumptions.
"""
import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))
import hold2_offset as ho  # noqa: E402


# ---------- Exact Modular Linear Algebra with Dual-Certificate Extraction ----------

def rref_with_transform(M, p):
    """
    Compute RREF of M (m x n) over F_p together with transformation matrix U (m x m)
    such that (U @ M) % p == R.
    """
    A = np.array(M, dtype=np.int64) % p
    m, n = A.shape
    U = np.eye(m, dtype=np.int64)
    r = 0
    pivs = []
    for c in range(n):
        piv = -1
        for i in range(r, m):
            if A[i, c] != 0:
                piv = i
                break
        if piv == -1:
            continue
        if piv != r:
            A[[r, piv]] = A[[piv, r]]
            U[[r, piv]] = U[[piv, r]]
        if p > 2:
            inv = pow(int(A[r, c]), p - 2, p)
            A[r] = (A[r] * inv) % p
            U[r] = (U[r] * inv) % p
        for i in range(m):
            if i != r and A[i, c] != 0:
                fac = int(A[i, c])
                A[i] = (A[i] - fac * A[r]) % p
                U[i] = (U[i] - fac * U[r]) % p
        pivs.append(c)
        r += 1
        if r == m:
            break
    return A[:r], U[:r], pivs


def extract_pure_x_system(M_raw, n_x, p):
    """
    M_raw has shape (m, n_x + n_ext): first n_x cols are X[0..n_x-1], last n_ext cols
    are auxiliary unknowns (key[r], A_d, B, C, etc.).
    Eliminate auxiliary unknowns first, returning:
      P_x   : pure-X reduced equations (k x n_x)
      U_x   : dual rows (k x m) such that (U_x @ M_raw) % p == [P_x | 0]
      piv_x : pivot columns in 0..n_x-1
      eq_classes : list of equivalence classes (size >= 2) of forced X[u] == X[v] (mod p)
    """
    A = np.array(M_raw, dtype=np.int64) % p
    m, tot = A.shape
    n_ext = tot - n_x
    B = np.hstack([A[:, n_x:], A[:, :n_x]]) if n_ext > 0 else A.copy()
    R, U, pivs = rref_with_transform(B, p)
    pure_rows = []
    pure_U = []
    pure_pivs = []
    for i, c in enumerate(pivs):
        if c >= n_ext:
            pure_rows.append(R[i, n_ext:])
            pure_U.append(U[i])
            pure_pivs.append(c - n_ext)
    if not pure_rows:
        return (
            np.zeros((0, n_x), dtype=np.int64),
            np.zeros((0, m), dtype=np.int64),
            [],
            [],
        )
    P_x = np.array(pure_rows, dtype=np.int64)
    U_x = np.array(pure_U, dtype=np.int64)
    # Nullspace of P_x to group tokens u, v with forced X[u] == X[v] (mod p)
    piv_set = set(pure_pivs)
    free_cols = [c for c in range(n_x) if c not in piv_set]
    N = np.zeros((n_x, len(free_cols)), dtype=np.int64)
    for fi, fc in enumerate(free_cols):
        N[fc, fi] = 1
        for ri, pc in enumerate(pure_pivs):
            N[pc, fi] = (-P_x[ri, fc]) % p
    groups = {}
    for u in range(n_x):
        groups.setdefault(tuple(N[u].tolist()), []).append(u)
    eq_classes = [sorted(g) for g in groups.values() if len(g) >= 2]
    return P_x, U_x, pure_pivs, eq_classes


def dual_for_diff(P_x, U_x, piv_x, u, v, p):
    """
    Find dual vector lam in F_p^m such that (lam @ M_raw) % p == e_u - e_v (and 0 on extra cols).
    Since P_x is in RREF with pivot cols piv_x and e_u - e_v is in rowspace(P_x),
    the unique combination weights on rows of P_x are simply the entries of (e_u - e_v)
    at pivot columns piv_x!
    """
    n_x = P_x.shape[1]
    target = np.zeros(n_x, dtype=np.int64)
    target[u] = (target[u] + 1) % p
    target[v] = (target[v] - 1) % p
    w = np.array([target[c] for c in piv_x], dtype=np.int64) % p
    check = (w @ P_x) % p
    assert np.array_equal(check, target), f"Diff ({u},{v}) not in rowspace mod {p}"
    lam = (w @ U_x) % p
    return lam


def verify_and_certify_z82(M_raw, n_x=82, return_cert=False):
    """
    Decide if the linear system M_raw * [X; aux] == 0 (mod 82) is provably incompatible
    with EVERY bijection X: {0..n_x-1} -> Z_82, via:
      1. FIB3: 3 distinct tokens forced equal mod 41;
      2. CRT_PARITY: forced mod-41 pairs X[u]+X[v]=1 (mod 2) inconsistent with mod-2 equations.
    Every exclusion is independently verified by multiplying dual vectors against M_raw.
    """
    M = np.array(M_raw, dtype=np.int64)
    m, tot = M.shape
    P41, U41, piv41, eq41 = extract_pure_x_system(M, n_x, 41)
    max_fib = max((len(g) for g in eq41), default=1)

    if max_fib >= 3:
        g = max(eq41, key=len)
        u, v, w = g[0], g[1], g[2]
        assert len({u, v, w}) == 3
        lam1 = dual_for_diff(P41, U41, piv41, u, v, 41)
        lam2 = dual_for_diff(P41, U41, piv41, u, w, 41)
        # Independent raw verification against M_raw
        lhs1 = (lam1 @ M) % 41
        lhs2 = (lam2 @ M) % 41
        exp1 = np.zeros(tot, dtype=np.int64); exp1[u] = 1; exp1[v] = 40
        exp2 = np.zeros(tot, dtype=np.int64); exp2[u] = 1; exp2[w] = 40
        assert np.array_equal(lhs1, exp1), "FIB3 dual cert 1 failed!"
        assert np.array_equal(lhs2, exp2), "FIB3 dual cert 2 failed!"
        cert = {
            "type": "FIB3",
            "tokens": [int(u), int(v), int(w)],
            "max_fib41": int(max_fib),
        }
        if return_cert:
            cert["lam1_mod41"] = lam1.tolist()
            cert["lam2_mod41"] = lam2.tolist()
        return "EXCL_FIB3", cert

    # Check CRT_PARITY over F_2: combine raw mod-2 rows M%2 with parity rows (e_u + e_v = 1)
    # for each forced mod-41 pair (u, v).
    if eq41:
        pairs = [(g[0], g[1]) for g in eq41]
        M2 = M % 2
        n_pairs = len(pairs)
        aug = np.zeros((m + n_pairs, tot + 1), dtype=np.int64)
        aug[:m, :tot] = M2
        for k, (u, v) in enumerate(pairs):
            aug[m + k, u] = 1
            aug[m + k, v] = 1
            aug[m + k, tot] = 1
        R_aug, U_aug, piv_aug = rref_with_transform(aug, 2)
        if tot in piv_aug:
            row_idx = piv_aug.index(tot)
            u_vec = U_aug[row_idx]
            lam2 = u_vec[:m] % 2
            mu = u_vec[m:] % 2
            # Independent raw verification:
            # 1) Every active pair (mu[k]==1) has a verified mod-41 dual cert lam41_k
            active_pairs = []
            sum_vec = (lam2 @ M) % 2
            for k, (u, v) in enumerate(pairs):
                if mu[k]:
                    assert u != v
                    lam41_k = dual_for_diff(P41, U41, piv41, u, v, 41)
                    lhs41 = (lam41_k @ M) % 41
                    exp41 = np.zeros(tot, dtype=np.int64); exp41[u] = 1; exp41[v] = 40
                    assert np.array_equal(lhs41, exp41), "CRT mod-41 pair cert failed!"
                    sum_vec[u] = (sum_vec[u] + 1) % 2
                    sum_vec[v] = (sum_vec[v] + 1) % 2
                    active_pairs.append((int(u), int(v), lam41_k.tolist()))
            # 2) Mod-2 combination vanishes identically on all (X, aux) cols while RHS parity is odd!
            assert np.all(sum_vec % 2 == 0), "CRT mod-2 combination nonzero!"
            assert (int(np.sum(mu)) % 2) == 1, "CRT RHS parity even!"
            cert = {
                "type": "CRT_PARITY",
                "n_active_mod41_pairs": len(active_pairs),
                "active_pairs": [(u, v) for u, v, _ in active_pairs],
            }
            if return_cert:
                cert["lam2_mod2"] = lam2.tolist()
                cert["pair_certs_mod41"] = active_pairs
            return "EXCL_CRT_PARITY", cert

    return "COMPAT", {"max_fib41": int(max_fib), "n_pairs41": len(eq41)}


# ---------- Equation Builders (work on any token map T_map & ties) ----------

def build_tok_index(T_map):
    tok_vals = sorted(set(T_map.values()))
    tok_idx = {v: i for i, v in enumerate(tok_vals)}
    return tok_vals, tok_idx


def eqs_periodic_vig(T_map, tok_idx, ties, P, n_x=82):
    rows = []
    for (m1, i1), (m2, i2) in ties:
        u, v = tok_idx[T_map[m1, i1]], tok_idx[T_map[m2, i2]]
        r = [0] * (n_x + P)
        r[u] += 1; r[v] -= 1
        r[n_x + (i1 % P)] -= 1; r[n_x + (i2 % P)] += 1
        rows.append(r)
    return rows


def eqs_poly_drift(T_map, tok_idx, ties, deg, n_x=82):
    rows = []
    for (m1, i1), (m2, i2) in ties:
        u, v = tok_idx[T_map[m1, i1]], tok_idx[T_map[m2, i2]]
        r = [0] * (n_x + deg)
        r[u] += 1; r[v] -= 1
        for d in range(1, deg + 1):
            r[n_x + d - 1] = -(pow(i1, d, 82) - pow(i2, d, 82))
        rows.append(r)
    return rows


def eqs_poly_acc(T_map, tok_idx, ties, deg, n_x=82):
    rows = []
    for (m1, i1), (m2, i2) in ties:
        if (m1, i1 - 1) not in T_map or (m2, i2 - 1) not in T_map:
            continue
        u1, u0 = tok_idx[T_map[m1, i1]], tok_idx[T_map[m1, i1 - 1]]
        v1, v0 = tok_idx[T_map[m2, i2]], tok_idx[T_map[m2, i2 - 1]]
        r = [0] * (n_x + deg)
        r[u1] += 1; r[u0] -= 1; r[v1] -= 1; r[v0] += 1
        for d in range(1, deg + 1):
            r[n_x + d - 1] = -(pow(i1, d, 82) - pow(i2, d, 82))
        rows.append(r)
    return rows


def eqs_mult_affine(T_map, tok_idx, ties, a_z82, with_linear_clock=False, n_x=82):
    """
    Model: X[T_i] == a^i * shift[p_i] + B*i + C (mod 82), where gcd(a, 82) = 1.
    Multiply tie equation by a^{-i} mod 82 (exists since gcd(a, 82) = 1, order divides 40):
      a^{-i1}*X[u] - a^{-i2}*X[v] + C*(a^{-i2} - a^{-i1}) + B*(i2*a^{-i2} - i1*a^{-i1}) == 0 (mod 82).
    """
    n_ext = 2 if with_linear_clock else 1
    rows = []
    for (m1, i1), (m2, i2) in ties:
        u, v = tok_idx[T_map[m1, i1]], tok_idx[T_map[m2, i2]]
        c1 = pow(a_z82, (-i1) % 40, 82)
        c2 = pow(a_z82, (-i2) % 40, 82)
        r = [0] * (n_x + n_ext)
        r[u] = (r[u] + c1) % 82
        r[v] = (r[v] - c2) % 82
        r[n_x] = (c2 - c1) % 82
        if with_linear_clock:
            r[n_x + 1] = (i2 * c2 - i1 * c1) % 82
        rows.append(r)
    return rows


def eqs_1step(T_map, tok_idx, ties, A, with_linear_clock=False, n_x=82):
    n_ext = 1 if with_linear_clock else 0
    rows = []
    for (m1, i1), (m2, i2) in ties:
        if (m1, i1 - 1) not in T_map or (m2, i2 - 1) not in T_map:
            continue
        u1, u0 = tok_idx[T_map[m1, i1]], tok_idx[T_map[m1, i1 - 1]]
        v1, v0 = tok_idx[T_map[m2, i2]], tok_idx[T_map[m2, i2 - 1]]
        r = [0] * (n_x + n_ext)
        r[u1] += 1; r[u0] -= A; r[v1] -= 1; r[v0] += A
        if with_linear_clock:
            r[n_x] = -(i1 - i2)
        rows.append(r)
    return rows


def eqs_periodic_acc(T_map, tok_idx, ties, P, n_x=82):
    rows = []
    for (m1, i1), (m2, i2) in ties:
        if (m1, i1 - 1) not in T_map or (m2, i2 - 1) not in T_map:
            continue
        u1, u0 = tok_idx[T_map[m1, i1]], tok_idx[T_map[m1, i1 - 1]]
        v1, v0 = tok_idx[T_map[m2, i2]], tok_idx[T_map[m2, i2 - 1]]
        r = [0] * (n_x + P)
        r[u1] += 1; r[u0] -= 1; r[v1] -= 1; r[v0] += 1
        r[n_x + (i1 % P)] -= 1; r[n_x + (i2 % P)] += 1
        rows.append(r)
    return rows


def eqs_2tap_lfsr(T_map, tok_idx, ties, A, B, n_x=82):
    rows = []
    for (m1, i1), (m2, i2) in ties:
        if (m1, i1 - 2) not in T_map or (m2, i2 - 2) not in T_map:
            continue
        u2, u1, u0 = tok_idx[T_map[m1, i1]], tok_idx[T_map[m1, i1 - 1]], tok_idx[T_map[m1, i1 - 2]]
        v2, v1, v0 = tok_idx[T_map[m2, i2]], tok_idx[T_map[m2, i2 - 1]], tok_idx[T_map[m2, i2 - 2]]
        r = [0] * n_x
        r[u2] += 1; r[u1] -= A; r[u0] -= B
        r[v2] -= 1; r[v1] += A; r[v0] += B
        rows.append(r)
    return rows


# ---------- Planted Compatibility Controls (0 false exclusions required!) ----------

def make_planted_corpus(mode, param, seed, K=41):
    """
    Generate a genuine 82+1 hidden-card two-layer ciphertext on all 9 panel lengths,
    obeying all 60 weak ties, then peel Layer 2 with ho.trace() and verify COMPAT!
    """
    rng = random.Random(seed)
    outer0 = rng.sample(range(83), 83)
    # Build plaintext obeying all 60 weak ties via union-find
    parent = {}
    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x
    for a, b in ho.ties:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    # Assign plaintext symbols in 0..K-1 (ensure all 82 tokens appear by using K=41 + shift)
    comp_val = {}
    pts = {}
    for m, row in ho.D.items():
        pts[m] = [None] * len(row)
        for i in range(1, len(row)):
            if i == 1:
                pts[m][i] = 0
            else:
                r = find((m, i))
                if r not in comp_val:
                    comp_val[r] = rng.randrange(K)
                pts[m][i] = comp_val[r]

    shift = rng.sample(range(82), K)
    # Secret bijection inv_X: Z_82 -> slot index in outer_deck[0..81]
    inv_X = rng.sample(range(82), 82)

    rows_ct = {}
    for m, row in ho.D.items():
        d = outer0[:]
        ct = [None]
        y_hist = {}
        # Initialize y_hist[0], y_hist[1] arbitrarily for 1-step/2-tap models
        y_hist[0] = rng.randrange(82)
        y_hist[1] = rng.randrange(82)
        for i in range(1, len(row)):
            if i == 1:
                # Common raw1 emission so all 9 panels share outer_deck[0..81] after raw1
                y = 0
                slot = inv_X[y]
                ct.append(d[slot])
                d[slot], d[82] = d[82], d[slot]
                continue
            p_val = pts[m][i]
            if mode == "vig":
                key = param
                y = (shift[p_val] + key[i % len(key)]) % 82
            elif mode == "poly":
                coeffs = param
                drift = sum(c * pow(i, d_idx + 1, 82) for d_idx, c in enumerate(coeffs)) % 82
                y = (shift[p_val] + drift) % 82
            elif mode == "poly_acc":
                coeffs = param
                drift = sum(c * pow(i, d_idx + 1, 82) for d_idx, c in enumerate(coeffs)) % 82
                y = (y_hist[i - 1] + shift[p_val] + drift) % 82
            elif mode == "mult_affine":
                a_z82, B, C = param
                y = (pow(a_z82, i, 82) * shift[p_val] + B * i + C) % 82
            elif mode == "1step":
                A, B = param
                y = (A * y_hist[i - 1] + B * i + shift[p_val]) % 82
            elif mode == "pacc":
                key = param
                y = (y_hist[i - 1] + shift[p_val] + key[i % len(key)]) % 82
            elif mode == "2tap":
                A, B = param
                y = (A * y_hist[i - 1] + B * y_hist[i - 2] + shift[p_val]) % 82
            else:
                raise ValueError(mode)
            y_hist[i] = y
            slot = inv_X[y]
            ct.append(d[slot])
            d[slot], d[82] = d[82], d[slot]
        rows_ct[m] = ct

    T_plant = ho.trace(rows_ct)
    # Pad tok_idx to 82 symbols even if a few tokens weren't hit
    all_toks = sorted(set(outer0) - {outer0[inv_X[0]]})
    assert len(all_toks) == 82
    tok_idx = {v: i for i, v in enumerate(all_toks)}
    key_hash = hashlib.sha256(json.dumps({"mode": mode, "seed": seed, "outer0": outer0[:8]}).encode()).hexdigest()
    return T_plant, tok_idx, key_hash


def run_controls():
    rng = random.Random(228800)
    ctrl_specs = [
        ("vig_P5", "vig", [rng.randrange(82) for _ in range(5)], lambda T, ti: eqs_periodic_vig(T, ti, ho.ties, 5)),
        ("vig_P16", "vig", [rng.randrange(82) for _ in range(16)], lambda T, ti: eqs_periodic_vig(T, ti, ho.ties, 16)),
        ("vig_P30", "vig", [rng.randrange(82) for _ in range(30)], lambda T, ti: eqs_periodic_vig(T, ti, ho.ties, 30)),
        ("poly_D1", "poly", [rng.randrange(82)], lambda T, ti: eqs_poly_drift(T, ti, ho.ties, 1)),
        ("poly_D7", "poly", [rng.randrange(82) for _ in range(7)], lambda T, ti: eqs_poly_drift(T, ti, ho.ties, 7)),
        ("poly_D14", "poly", [rng.randrange(82) for _ in range(14)], lambda T, ti: eqs_poly_drift(T, ti, ho.ties, 14)),
        ("poly_acc_D1", "poly_acc", [rng.randrange(82)], lambda T, ti: eqs_poly_acc(T, ti, ho.ties, 1)),
        ("poly_acc_D3", "poly_acc", [rng.randrange(82) for _ in range(3)], lambda T, ti: eqs_poly_acc(T, ti, ho.ties, 3)),
        ("mult_aff_a3", "mult_affine", (3, 0, 17), lambda T, ti: eqs_mult_affine(T, ti, ho.ties, 3, False)),
        ("mult_aff_clk_a13", "mult_affine", (13, 29, 7), lambda T, ti: eqs_mult_affine(T, ti, ho.ties, 13, True)),
        ("mult_aff_clk_a1", "mult_affine", (1, 11, 5), lambda T, ti: eqs_mult_affine(T, ti, ho.ties, 1, True)),
        ("1step_A1", "1step", (1, 0), lambda T, ti: eqs_1step(T, ti, ho.ties, 1, False)),
        ("1step_A37", "1step", (37, 0), lambda T, ti: eqs_1step(T, ti, ho.ties, 37, False)),
        ("1step_clk_A19", "1step", (19, 23), lambda T, ti: eqs_1step(T, ti, ho.ties, 19, True)),
        ("pacc_P3", "pacc", [rng.randrange(82) for _ in range(3)], lambda T, ti: eqs_periodic_acc(T, ti, ho.ties, 3)),
        ("pacc_P6", "pacc", [rng.randrange(82) for _ in range(6)], lambda T, ti: eqs_periodic_acc(T, ti, ho.ties, 6)),
        ("2tap_A0_B1", "2tap", (0, 1), lambda T, ti: eqs_2tap_lfsr(T, ti, ho.ties, 0, 1)),
        ("2tap_A5_B11", "2tap", (5, 11), lambda T, ti: eqs_2tap_lfsr(T, ti, ho.ties, 5, 11)),
    ]
    results = []
    for idx, (name, mode, param, eq_fn) in enumerate(ctrl_specs):
        T_p, ti_p, kh = make_planted_corpus(mode, param, seed=228810 + idx)
        rows = eq_fn(T_p, ti_p)
        st, info = verify_and_certify_z82(rows, n_x=82)
        assert st == "COMPAT", f"Control {name} falsely excluded: {st} {info}"
        results.append({"name": name, "status": st, "key_hash": kh, "info": info})
    return results


# ---------- Main Target Analysis ----------

def main():
    t0 = time.time()
    corpus_path = ROOT / "data" / "corpus.json"
    corpus_sha = hashlib.sha256(corpus_path.read_bytes()).hexdigest()
    script_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

    tok_vals, tok_idx = build_tok_index(ho.T)
    assert len(tok_vals) == 82
    assert len(ho.ties) == 60

    print("Running 18 planted compatibility controls...")
    controls = run_controls()
    print(f"  All {len(controls)}/18 planted compatibility controls PASSED (0 false exclusions).")

    total_certs_verified = 0

    # --- Thm 1: Conjugated Periodic Vigenere on Peeled 82+1 (P = 1..150) ---
    vig_excl = []
    vig_fib3 = []
    vig_crt = []
    for P in range(1, 151):
        rows = eqs_periodic_vig(ho.T, tok_idx, ho.ties, P)
        st, cert = verify_and_certify_z82(rows, return_cert=(P in (1, 16, 40)))
        if st != "COMPAT":
            total_certs_verified += 1
            vig_excl.append({"P": P, "status": st, "cert": cert})
            if st == "EXCL_FIB3":
                vig_fib3.append(P)
            else:
                vig_crt.append(P)
    print(f"Thm 1 (Peeled 82+1 Periodic Vigenere P=1..150): {len(vig_excl)}/150 excluded "
          f"(FIB3={len(vig_fib3)}, CRT={len(vig_crt)}): {[x['P'] for x in vig_excl]}")

    # --- Thm 2: Conjugated Polynomial-Drift Direct & Accumulator on Peeled 82+1 ---
    poly_excl = []
    for deg in range(1, 31):
        rows = eqs_poly_drift(ho.T, tok_idx, ho.ties, deg)
        st, cert = verify_and_certify_z82(rows, return_cert=(deg in (1, 14)))
        if st != "COMPAT":
            total_certs_verified += 1
            poly_excl.append({"deg": deg, "status": st, "cert": cert})
    poly_acc_excl = []
    for deg in range(1, 11):
        rows = eqs_poly_acc(ho.T, tok_idx, ho.ties, deg)
        st, cert = verify_and_certify_z82(rows, return_cert=(deg in (1, 3)))
        if st != "COMPAT":
            total_certs_verified += 1
            poly_acc_excl.append({"deg": deg, "status": st, "cert": cert})
    print(f"Thm 2a (Peeled 82+1 Direct Poly-Drift D=1..30): {len(poly_excl)}/30 excluded "
          f"(degrees {[x['deg'] for x in poly_excl]})")
    print(f"Thm 2b (Peeled 82+1 Poly-Drift Acc D=1..10): {len(poly_acc_excl)}/10 excluded "
          f"(degrees {[x['deg'] for x in poly_acc_excl]})")

    # --- Thm 3: Conjugated Multiplicative Scaling + Affine Clock on Peeled 82+1 (all 40 units a in Z_82*) ---
    units_z82 = [a for a in range(1, 82) if (a % 2 != 0 and a % 41 != 0)]
    assert len(units_z82) == 40
    mult_c_excl = []
    mult_bc_excl = []
    for a in units_z82:
        rows_c = eqs_mult_affine(ho.T, tok_idx, ho.ties, a, with_linear_clock=False)
        st_c, cert_c = verify_and_certify_z82(rows_c, return_cert=(a in (1, 3)))
        if st_c != "COMPAT":
            total_certs_verified += 1
            mult_c_excl.append({"a": a, "status": st_c})
        rows_bc = eqs_mult_affine(ho.T, tok_idx, ho.ties, a, with_linear_clock=True)
        st_bc, cert_bc = verify_and_certify_z82(rows_bc, return_cert=(a in (1, 3)))
        if st_bc != "COMPAT":
            total_certs_verified += 1
            mult_bc_excl.append({"a": a, "status": st_bc})
    print(f"Thm 3a (Peeled 82+1 a^i*shift[p_i]+C, all 40 units Z_82*): {len(mult_c_excl)}/40 excluded")
    print(f"Thm 3b (Peeled 82+1 a^i*shift[p_i]+B*i+C, all 40 units Z_82*): {len(mult_bc_excl)}/40 excluded")

    # --- Thm 4: Layer-1-Reset-Free 1-Step, 1-Step+Clock, Periodic-Acc, and 2-Tap LFSRs ---
    s1_excl = []
    s1_clk_excl = []
    s1_clk_surv = []
    for A in range(82):
        r1 = eqs_1step(ho.T, tok_idx, ho.ties, A, with_linear_clock=False)
        st1, c1 = verify_and_certify_z82(r1)
        if st1 != "COMPAT":
            total_certs_verified += 1
            s1_excl.append({"A": A, "status": st1})
        r1c = eqs_1step(ho.T, tok_idx, ho.ties, A, with_linear_clock=True)
        st1c, c1c = verify_and_certify_z82(r1c)
        if st1c != "COMPAT":
            total_certs_verified += 1
            s1_clk_excl.append({"A": A, "status": st1c})
        else:
            s1_clk_surv.append(A)

    pacc_excl = []
    for P in range(1, 151):
        rows = eqs_periodic_acc(ho.T, tok_idx, ho.ties, P)
        st, cert = verify_and_certify_z82(rows, return_cert=(P in (1, 2, 6)))
        if st != "COMPAT":
            total_certs_verified += 1
            pacc_excl.append({"P": P, "status": st, "cert": cert})

    print(f"Thm 4a (Peeled 82+1 1-step Autokey A=0..81): {len(s1_excl)}/82 excluded")
    print(f"Thm 4b (Peeled 82+1 1-step + B*i clock A=0..81): {len(s1_clk_excl)}/82 excluded; survivors={s1_clk_surv}")
    print(f"Thm 4c (Peeled 82+1 Periodic-Key Accumulator P=1..150): {len(pacc_excl)}/150 excluded: {[x['P'] for x in pacc_excl]}")

    # Thm 4d: Full 6,724 (A, B) in Z_82^2 2-Tap LFSRs (100% dual-cert verified!)
    t_lfsr = time.time()
    lfsr_fib3 = 0
    lfsr_crt = 0
    lfsr_compat = 0
    # Cache mod-41 RREF per (a41, b41) and mod-2 RREF per (a2, b2) while STILL dual-certifying EVERY excluded (A, B) against raw M!
    mod41_cache = {}
    for a41 in range(41):
        for b41 in range(41):
            rows41 = eqs_2tap_lfsr(ho.T, tok_idx, ho.ties, a41, b41)
            M41 = np.array(rows41, dtype=np.int64)
            P41, U41, piv41, eq41 = extract_pure_x_system(M41, 82, 41)
            mf = max((len(g) for g in eq41), default=1)
            mod41_cache[(a41, b41)] = (P41, U41, piv41, eq41, mf)

    sample_lfsr_certs = {}
    for A in range(82):
        a41, a2 = A % 41, A % 2
        for B in range(82):
            b41, b2 = B % 41, B % 2
            P41, U41, piv41, eq41, mf = mod41_cache[(a41, b41)]
            if mf >= 3:
                # Verify dual cert directly on raw Z_82 matrix M(A, B)!
                M_raw = np.array(eqs_2tap_lfsr(ho.T, tok_idx, ho.ties, A, B), dtype=np.int64)
                g = max(eq41, key=len)
                u, v, w = g[0], g[1], g[2]
                lam1 = dual_for_diff(P41, U41, piv41, u, v, 41)
                lam2 = dual_for_diff(P41, U41, piv41, u, w, 41)
                exp1 = np.zeros(82, dtype=np.int64); exp1[u] = 1; exp1[v] = 40
                exp2 = np.zeros(82, dtype=np.int64); exp2[u] = 1; exp2[w] = 40
                assert np.array_equal((lam1 @ M_raw) % 41, exp1)
                assert np.array_equal((lam2 @ M_raw) % 41, exp2)
                lfsr_fib3 += 1
                total_certs_verified += 1
                if (A, B) in ((0, 0), (1, 0), (0, 1)):
                    sample_lfsr_certs[f"({A},{B})"] = {"type": "FIB3", "tokens": [u, v, w]}
            elif eq41:
                M_raw = np.array(eqs_2tap_lfsr(ho.T, tok_idx, ho.ties, A, B), dtype=np.int64)
                st, cert = verify_and_certify_z82(M_raw)
                if st == "EXCL_CRT_PARITY":
                    lfsr_crt += 1
                    total_certs_verified += 1
                    if len(sample_lfsr_certs) < 6:
                        sample_lfsr_certs[f"({A},{B})"] = cert
                else:
                    lfsr_compat += 1
            else:
                lfsr_compat += 1

    print(f"Thm 4d (Peeled 82+1 2-Tap LFSR, all 6,724 (A,B) in Z_82^2): "
          f"{lfsr_fib3 + lfsr_crt}/6724 excluded ({100*(lfsr_fib3+lfsr_crt)/6724:.2f}%; "
          f"FIB3={lfsr_fib3}, CRT={lfsr_crt}, compat={lfsr_compat}) [{time.time()-t_lfsr:.2f}s]")
    elapsed = time.time() - t0
    print(f"TOTAL dual-certified exclusions verified: {total_certs_verified}/{total_certs_verified} (100%) in {elapsed:.2f}s")

    out = {
        "experiment": "N2288",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "raw[1, end) body (1027 cells); peeled 82+1 tokens raw[2, end) (1018 cells, 82 distinct tokens); strictly 60 weak ties only",
        "elapsed_sec": round(elapsed, 2),
        "total_dual_certs_verified": total_certs_verified,
        "controls": controls,
        "thm1_periodic_vig_P1_150": {
            "tested": 150,
            "excluded_count": len(vig_excl),
            "excluded_periods": [x["P"] for x in vig_excl],
            "fib3_periods": vig_fib3,
            "crt_periods": vig_crt,
            "sample_certs": [x for x in vig_excl if "lam1_mod41" in x["cert"] or "lam2_mod2" in x["cert"]],
        },
        "thm2_poly_drift": {
            "direct_tested_deg": 30,
            "direct_excluded_count": len(poly_excl),
            "direct_excluded_degrees": [x["deg"] for x in poly_excl],
            "direct_sample_certs": [x for x in poly_excl if "lam2_mod2" in x["cert"] or "lam1_mod41" in x["cert"]],
            "acc_tested_deg": 10,
            "acc_excluded_count": len(poly_acc_excl),
            "acc_excluded_degrees": [x["deg"] for x in poly_acc_excl],
            "acc_sample_certs": [x for x in poly_acc_excl if "lam1_mod41" in x["cert"]],
        },
        "thm3_mult_affine_scaling_z82_units": {
            "tested_units": len(units_z82),
            "with_const_C_excluded": len(mult_c_excl),
            "with_linear_Bi_plus_C_excluded": len(mult_bc_excl),
            "with_const_C_breakdown": {
                "FIB3": sum(1 for x in mult_c_excl if x["status"] == "EXCL_FIB3"),
                "CRT_PARITY": sum(1 for x in mult_c_excl if x["status"] == "EXCL_CRT_PARITY"),
            },
            "with_Bi_C_breakdown": {
                "FIB3": sum(1 for x in mult_bc_excl if x["status"] == "EXCL_FIB3"),
                "CRT_PARITY": sum(1 for x in mult_bc_excl if x["status"] == "EXCL_CRT_PARITY"),
            },
        },
        "thm4_reset_free_autokey_lfsr": {
            "step1_tested": 82,
            "step1_excluded": len(s1_excl),
            "step1_breakdown": {
                "FIB3": sum(1 for x in s1_excl if x["status"] == "EXCL_FIB3"),
                "CRT_PARITY": sum(1 for x in s1_excl if x["status"] == "EXCL_CRT_PARITY"),
            },
            "step1_linear_clock_tested": 82,
            "step1_linear_clock_excluded": len(s1_clk_excl),
            "step1_linear_clock_survivors": s1_clk_surv,
            "periodic_acc_tested": 150,
            "periodic_acc_excluded_count": len(pacc_excl),
            "periodic_acc_excluded_periods": [x["P"] for x in pacc_excl],
            "lfsr2_tested": 6724,
            "lfsr2_excluded": lfsr_fib3 + lfsr_crt,
            "lfsr2_fib3": lfsr_fib3,
            "lfsr2_crt": lfsr_crt,
            "lfsr2_compat": lfsr_compat,
            "lfsr2_sample_certs": sample_lfsr_certs,
        },
    }
    out_path = ROOT / "experiments" / "peeled82_z82_exact.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
