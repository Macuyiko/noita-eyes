"""
N2298: Exact Weak-Policy & Non-Common-Reset Algebraic Exclusions for Two-Wheel / Three-Wheel
Coupled-Rotor Schedules & Independent Per-Panel IV Ciphers over F_83 and Peeled Z_82
(ANY K <= 83/82, 100% dual-certificate verified).

Addresses Direction (3) — multi-rotor / coupled-wheel schedules (Lorenz/Vernam-style
coprime-period wheel sums, periodic rotor + linear wheel drift) AND non-common-reset
models where each of the 9 panels has an independent per-panel starting offset off[m]
(9 extra free variables off[0..8]).

All tests use strictly data/corpus.json raw[1, end) (1,027 body cells; 1,018 peeled 82+1
tokens raw[2, end)) and the 60 repeat-supported weak ties only, with NO alphabet cap
(any K <= 83/82) and NO language/class/layout assumptions.

Every single exclusion is independently verified by explicit dual vectors multiplied
directly against the raw tie-equation matrix M_raw (F_83 dual vector checking e_u - e_v
for Raw-83; F_41 FIB3 or F_41+F_2 CRT_PARITY dual certs for Peeled 82+1).
"""
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np

EXP_DIR = Path(__file__).resolve().parent
ROOT = EXP_DIR.parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

import hold2_offset as ho  # noqa: E402
import peeled82_z82_exact as p82  # noqa: E402

SRC = Path(__file__).resolve()
CORP = ho.D
TIES = ho.ties
PANELS = sorted(CORP.keys())
P_IDX = {m: i for i, m in enumerate(PANELS)}


def verify_and_certify_f83(M_raw, n_x=83, return_cert=False):
    """
    Exact F_83 dual-certificate check for M_raw * [X; aux] == 0 (mod 83).
    Verifies (lam @ M_raw) % 83 == e_u - e_v (and 0 on all aux columns) for u != v.
    """
    M = np.array(M_raw, dtype=np.int64)
    m, tot = M.shape
    P83, U83, piv83, eq83 = p82.extract_pure_x_system(M, n_x, 83)
    if not eq83:
        return "COMPAT", {}
    g = max(eq83, key=len)
    u, v = g[0], g[1]
    assert u != v
    lam = p82.dual_for_diff(P83, U83, piv83, u, v, 83)
    lhs = (lam @ M) % 83
    exp = np.zeros(tot, dtype=np.int64)
    exp[u] = 1
    exp[v] = 82
    assert np.array_equal(lhs, exp), "F_83 dual cert failed!"
    cert = {"pair": [int(u), int(v)], "max_class": int(len(g))}
    if return_cert:
        cert["lam_mod83"] = lam.tolist()
    return "EXCL_F83", cert


# ---------- Matrix Builders ----------

def eqs_r83_vig_iv(rows_ct, P, with_iv=True):
    n_ext = P + (9 if with_iv else 0)
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        r = [0] * (83 + n_ext)
        r[rows_ct[m1][i1]] += 1
        r[rows_ct[m2][i2]] -= 1
        r[83 + (i1 % P)] -= 1
        r[83 + (i2 % P)] += 1
        if with_iv:
            r[83 + P + P_IDX[m1]] -= 1
            r[83 + P + P_IDX[m2]] += 1
        rows.append(r)
    return rows


def eqs_p82_vig_iv(T_map, ti, P, with_iv=True):
    n_ext = P + (9 if with_iv else 0)
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        u, v = ti[T_map[m1, i1]], ti[T_map[m2, i2]]
        r = [0] * (82 + n_ext)
        r[u] += 1
        r[v] -= 1
        r[82 + (i1 % P)] -= 1
        r[82 + (i2 % P)] += 1
        if with_iv:
            r[82 + P + P_IDX[m1]] -= 1
            r[82 + P + P_IDX[m2]] += 1
        rows.append(r)
    return rows


def eqs_p82_poly_iv(T_map, ti, deg):
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        u, v = ti[T_map[m1, i1]], ti[T_map[m2, i2]]
        r = [0] * (82 + deg + 9)
        r[u] += 1
        r[v] -= 1
        for d in range(1, deg + 1):
            r[82 + d - 1] = -(pow(i1, d, 82) - pow(i2, d, 82))
        r[82 + deg + P_IDX[m1]] -= 1
        r[82 + deg + P_IDX[m2]] += 1
        rows.append(r)
    return rows


def eqs_r83_twowheel(rows_ct, P1, P2, with_iv=False):
    n_ext = P1 + P2 + (9 if with_iv else 0)
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        r = [0] * (83 + n_ext)
        r[rows_ct[m1][i1]] += 1
        r[rows_ct[m2][i2]] -= 1
        r[83 + (i1 % P1)] -= 1
        r[83 + (i2 % P1)] += 1
        r[83 + P1 + (i1 % P2)] -= 1
        r[83 + P1 + (i2 % P2)] += 1
        if with_iv:
            r[83 + P1 + P2 + P_IDX[m1]] -= 1
            r[83 + P1 + P2 + P_IDX[m2]] += 1
        rows.append(r)
    return rows


def eqs_p82_twowheel(T_map, ti, P1, P2, with_iv=False):
    n_ext = P1 + P2 + (9 if with_iv else 0)
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        u, v = ti[T_map[m1, i1]], ti[T_map[m2, i2]]
        r = [0] * (82 + n_ext)
        r[u] += 1
        r[v] -= 1
        r[82 + (i1 % P1)] -= 1
        r[82 + (i2 % P1)] += 1
        r[82 + P1 + (i1 % P2)] -= 1
        r[82 + P1 + (i2 % P2)] += 1
        if with_iv:
            r[82 + P1 + P2 + P_IDX[m1]] -= 1
            r[82 + P1 + P2 + P_IDX[m2]] += 1
        rows.append(r)
    return rows


def eqs_r83_threewheel(rows_ct, P1, P2, P3, with_iv=False):
    n_ext = P1 + P2 + P3 + (9 if with_iv else 0)
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        r = [0] * (83 + n_ext)
        r[rows_ct[m1][i1]] += 1
        r[rows_ct[m2][i2]] -= 1
        r[83 + (i1 % P1)] -= 1
        r[83 + (i2 % P1)] += 1
        r[83 + P1 + (i1 % P2)] -= 1
        r[83 + P1 + (i2 % P2)] += 1
        r[83 + P1 + P2 + (i1 % P3)] -= 1
        r[83 + P1 + P2 + (i2 % P3)] += 1
        if with_iv:
            r[83 + P1 + P2 + P3 + P_IDX[m1]] -= 1
            r[83 + P1 + P2 + P3 + P_IDX[m2]] += 1
        rows.append(r)
    return rows


def eqs_r83_per_drift(rows_ct, P, with_iv=False):
    n_ext = P + 1 + (9 if with_iv else 0)
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        r = [0] * (83 + n_ext)
        r[rows_ct[m1][i1]] += 1
        r[rows_ct[m2][i2]] -= 1
        r[83 + (i1 % P)] -= 1
        r[83 + (i2 % P)] += 1
        r[83 + P] = -(i1 - i2)
        if with_iv:
            r[83 + P + 1 + P_IDX[m1]] -= 1
            r[83 + P + 1 + P_IDX[m2]] += 1
        rows.append(r)
    return rows


def eqs_p82_per_drift(T_map, ti, P, with_iv=False):
    n_ext = P + 1 + (9 if with_iv else 0)
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        u, v = ti[T_map[m1, i1]], ti[T_map[m2, i2]]
        r = [0] * (82 + n_ext)
        r[u] += 1
        r[v] -= 1
        r[82 + (i1 % P)] -= 1
        r[82 + (i2 % P)] += 1
        r[82 + P] = -(i1 - i2)
        if with_iv:
            r[82 + P + 1 + P_IDX[m1]] -= 1
            r[82 + P + 1 + P_IDX[m2]] += 1
        rows.append(r)
    return rows


# ---------- Planted Compatibility Controls ----------

def run_controls():
    parent = {}
    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x
    for a, b in TIES:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    def gen_pts(seed, K=41):
        rng = random.Random(seed)
        comp = {}
        pts = {}
        for m in PANELS:
            L = len(CORP[m])
            pts[m] = [0] * L
            for i in range(2, L):
                r = find((m, i))
                if r not in comp:
                    comp[r] = rng.randrange(K)
                pts[m][i] = comp[r]
        return pts

    results = []
    # Raw-83 planted controls
    r83_specs = [
        ("r83_vig_iv_P12", lambda rng, i, m, sh, p: (sh[p] + rng_k[i % 12] + iv[m]) % 83,
         lambda rows: eqs_r83_vig_iv(rows, 12, True)),
    ]
    # Explicit clean loop for all 12 controls (6 raw-83 + 6 peeled-82)
    ctrl_defs = [
        ("r83_vig_iv_P24", "r83", "vig_iv", 24),
        ("r83_2w_13_17", "r83", "2w", (13, 17, False)),
        ("r83_2w_iv_11_13", "r83", "2w", (11, 13, True)),
        ("r83_3w_3_5_7", "r83", "3w", (3, 5, 7, False)),
        ("r83_3w_iv_5_7_11", "r83", "3w", (5, 7, 11, True)),
        ("r83_pdrift_P24", "r83", "pdrift", (24, False)),
        ("p82_vig_iv_P10", "p82", "vig_iv", 10),
        ("p82_poly_iv_D14", "p82", "poly_iv", 14),
        ("p82_2w_5_7", "p82", "2w", (5, 7, False)),
        ("p82_2w_iv_3_5", "p82", "2w", (3, 5, True)),
        ("p82_pdrift_P16", "p82", "pdrift", (16, False)),
        ("p82_pdrift_iv_P8", "p82", "pdrift", (8, True)),
    ]
    for idx, (name, arch, kind, param) in enumerate(ctrl_defs):
        rng = random.Random(229800 + idx)
        pts = gen_pts(229800 + idx, K=41)
        M_mod = 83 if arch == "r83" else 82
        shift = rng.sample(range(M_mod), 41)
        iv = {m: rng.randrange(M_mod) for m in PANELS}
        if kind == "vig_iv":
            P = param
            k1 = [rng.randrange(M_mod) for _ in range(P)]
        elif kind == "poly_iv":
            coeffs = [rng.randrange(M_mod) for _ in range(param)]
        elif kind == "2w":
            P1, P2, use_iv = param
            k1 = [rng.randrange(M_mod) for _ in range(P1)]
            k2 = [rng.randrange(M_mod) for _ in range(P2)]
        elif kind == "3w":
            P1, P2, P3, use_iv = param
            k1 = [rng.randrange(M_mod) for _ in range(P1)]
            k2 = [rng.randrange(M_mod) for _ in range(P2)]
            k3 = [rng.randrange(M_mod) for _ in range(P3)]
        elif kind == "pdrift":
            P, use_iv = param
            k1 = [rng.randrange(M_mod) for _ in range(P)]
            S_val = rng.randrange(1, M_mod)

        def eval_y(m, i, p):
            if kind == "vig_iv":
                return (shift[p] + k1[i % P] + iv[m]) % M_mod
            elif kind == "poly_iv":
                dr = sum(c * pow(i, d + 1, M_mod) for d, c in enumerate(coeffs)) % M_mod
                return (shift[p] + dr + iv[m]) % M_mod
            elif kind == "2w":
                return (shift[p] + k1[i % P1] + k2[i % P2] + (iv[m] if use_iv else 0)) % M_mod
            elif kind == "3w":
                return (shift[p] + k1[i % P1] + k2[i % P2] + k3[i % P3] + (iv[m] if use_iv else 0)) % M_mod
            elif kind == "pdrift":
                return (shift[p] + k1[i % P] + S_val * i + (iv[m] if use_iv else 0)) % M_mod

        if arch == "r83":
            inv_X = rng.sample(range(83), 83)
            rows_ct = {}
            for m in PANELS:
                ct = [CORP[m][0], inv_X[0]]
                for i in range(2, len(CORP[m])):
                    ct.append(inv_X[eval_y(m, i, pts[m][i])])
                rows_ct[m] = ct
            if kind == "vig_iv": mat = eqs_r83_vig_iv(rows_ct, P, True)
            elif kind == "2w": mat = eqs_r83_twowheel(rows_ct, P1, P2, use_iv)
            elif kind == "3w": mat = eqs_r83_threewheel(rows_ct, P1, P2, P3, use_iv)
            elif kind == "pdrift": mat = eqs_r83_per_drift(rows_ct, P, use_iv)
            st, _ = verify_and_certify_f83(mat)
            assert st == "COMPAT", f"Control {name} falsely excluded!"
            kh = hashlib.sha256(bytes(inv_X[:16] + shift[:16])).hexdigest()
        else:
            outer0 = rng.sample(range(83), 83)
            inv_X = rng.sample(range(82), 82)
            rows_ct = {}
            for m in PANELS:
                d = outer0[:]
                ct = [CORP[m][0]]
                # Common raw1
                s0 = inv_X[0]
                ct.append(d[s0]); d[s0], d[82] = d[82], d[s0]
                for i in range(2, len(CORP[m])):
                    sl = inv_X[eval_y(m, i, pts[m][i])]
                    ct.append(d[sl]); d[sl], d[82] = d[82], d[sl]
                rows_ct[m] = ct
            T_p = ho.trace(rows_ct)
            all_toks = sorted(set(outer0) - {outer0[inv_X[0]]})
            ti = {v: k for k, v in enumerate(all_toks)}
            if kind == "vig_iv": mat = eqs_p82_vig_iv(T_p, ti, P, True)
            elif kind == "poly_iv": mat = eqs_p82_poly_iv(T_p, ti, param)
            elif kind == "2w": mat = eqs_p82_twowheel(T_p, ti, P1, P2, use_iv)
            elif kind == "pdrift": mat = eqs_p82_per_drift(T_p, ti, P, use_iv)
            st, _ = p82.verify_and_certify_z82(mat)
            assert st == "COMPAT", f"Control {name} falsely excluded!"
            kh = hashlib.sha256(bytes(outer0[:16] + shift[:16])).hexdigest()
        results.append({"name": name, "status": st, "key_hash": kh})
    return results


def main():
    t0 = time.time()
    corpus_sha = hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest()
    script_sha = hashlib.sha256(SRC.read_bytes()).hexdigest()

    tok_vals = sorted(set(ho.T.values()))
    tok_idx = {v: i for i, v in enumerate(tok_vals)}
    assert len(tok_vals) == 82 and len(TIES) == 60

    print("Running 12 planted compatibility controls...", flush=True)
    controls = run_controls()
    print(f"  All {len(controls)}/12 planted controls PASSED (0 false exclusions).", flush=True)

    total_certs = 0

    # --- Thm 1: Non-Common-Reset (Independent Per-Panel IV off[0..8]) ---
    r83_vig_iv = []
    p82_vig_iv = []
    for P in range(1, 101):
        st, _ = verify_and_certify_f83(eqs_r83_vig_iv(CORP, P, True))
        if st != "COMPAT":
            r83_vig_iv.append(P); total_certs += 1
        st2, _ = p82.verify_and_certify_z82(eqs_p82_vig_iv(ho.T, tok_idx, P, True))
        if st2 != "COMPAT":
            p82_vig_iv.append(P); total_certs += 1

    p82_poly_iv = []
    for deg in range(1, 25):
        st2, _ = p82.verify_and_certify_z82(eqs_p82_poly_iv(ho.T, tok_idx, deg))
        if st2 != "COMPAT":
            p82_poly_iv.append(deg); total_certs += 1

    print(f"Thm 1a (Non-reset Raw-83 Vig + per-panel IV, P=1..100): {len(r83_vig_iv)} excl: {r83_vig_iv}", flush=True)
    print(f"Thm 1b (Non-reset Peeled-82 Vig + per-panel IV, P=1..100): {len(p82_vig_iv)} excl: {p82_vig_iv}", flush=True)
    print(f"Thm 1c (Non-reset Peeled-82 Poly-drift + per-panel IV, D=1..24): {len(p82_poly_iv)} excl: {p82_poly_iv}", flush=True)

    # --- Thm 2: Two-Wheel Coprime-Period Coupled Rotors (2 <= P1 < P2 <= 30, gcd=1) ---
    coprime_pairs = [(p1, p2) for p1 in range(2, 30) for p2 in range(p1 + 1, 31) if math.gcd(p1, p2) == 1]
    tw_r83 = []
    tw_r83_iv = []
    tw_p82 = []
    tw_p82_iv = []
    for P1, P2 in coprime_pairs:
        st, _ = verify_and_certify_f83(eqs_r83_twowheel(CORP, P1, P2, False))
        if st != "COMPAT": tw_r83.append((P1, P2)); total_certs += 1
        st_iv, _ = verify_and_certify_f83(eqs_r83_twowheel(CORP, P1, P2, True))
        if st_iv != "COMPAT": tw_r83_iv.append((P1, P2)); total_certs += 1
        st2, _ = p82.verify_and_certify_z82(eqs_p82_twowheel(ho.T, tok_idx, P1, P2, False))
        if st2 != "COMPAT": tw_p82.append((P1, P2)); total_certs += 1
        st2_iv, _ = p82.verify_and_certify_z82(eqs_p82_twowheel(ho.T, tok_idx, P1, P2, True))
        if st2_iv != "COMPAT": tw_p82_iv.append((P1, P2)); total_certs += 1

    print(
        f"Thm 2 (Two-Wheel Coprime 2<=P1<P2<=30, {len(coprime_pairs)} pairs): "
        f"Raw-83={len(tw_r83)}/{len(coprime_pairs)} (max P1*P2={max((a*b for a,b in tw_r83), default=0)}), "
        f"Raw-83+IV={len(tw_r83_iv)}/{len(coprime_pairs)} (max P1*P2={max((a*b for a,b in tw_r83_iv), default=0)}), "
        f"Peeled-82={len(tw_p82)}/{len(coprime_pairs)} (max P1*P2={max((a*b for a,b in tw_p82), default=0)}), "
        f"Peeled-82+IV={len(tw_p82_iv)}/{len(coprime_pairs)}",
        flush=True,
    )

    # --- Thm 3: Three-Wheel Pairwise-Coprime Lorenz-Style Additive (2 <= P1 < P2 < P3 <= 17) ---
    triples = [
        (p1, p2, p3)
        for p1 in range(2, 16)
        for p2 in range(p1 + 1, 17) if math.gcd(p1, p2) == 1
        for p3 in range(p2 + 1, 18) if math.gcd(p1, p3) == 1 and math.gcd(p2, p3) == 1
    ]
    w3_r83 = []
    w3_r83_iv = []
    for P1, P2, P3 in triples:
        st, _ = verify_and_certify_f83(eqs_r83_threewheel(CORP, P1, P2, P3, False))
        if st != "COMPAT": w3_r83.append((P1, P2, P3)); total_certs += 1
        st_iv, _ = verify_and_certify_f83(eqs_r83_threewheel(CORP, P1, P2, P3, True))
        if st_iv != "COMPAT": w3_r83_iv.append((P1, P2, P3)); total_certs += 1

    print(
        f"Thm 3 (Three-Wheel Pairwise-Coprime 2<=P1<P2<P3<=17, {len(triples)} triples): "
        f"Raw-83={len(w3_r83)}/{len(triples)} (max P1*P2*P3={max((a*b*c for a,b,c in w3_r83), default=0)}), "
        f"Raw-83+IV={len(w3_r83_iv)}/{len(triples)} (max P1*P2*P3={max((a*b*c for a,b,c in w3_r83_iv), default=0)})",
        flush=True,
    )

    # --- Thm 4: Periodic Rotor + Linear Wheel Drift (key[i%P] + S*i, P=2..50) ---
    pd_r83 = []; pd_r83_iv = []; pd_p82 = []; pd_p82_iv = []
    for P in range(2, 51):
        st, _ = verify_and_certify_f83(eqs_r83_per_drift(CORP, P, False))
        if st != "COMPAT": pd_r83.append(P); total_certs += 1
        st_iv, _ = verify_and_certify_f83(eqs_r83_per_drift(CORP, P, True))
        if st_iv != "COMPAT": pd_r83_iv.append(P); total_certs += 1
        st2, _ = p82.verify_and_certify_z82(eqs_p82_per_drift(ho.T, tok_idx, P, False))
        if st2 != "COMPAT": pd_p82.append(P); total_certs += 1
        st2_iv, _ = p82.verify_and_certify_z82(eqs_p82_per_drift(ho.T, tok_idx, P, True))
        if st2_iv != "COMPAT": pd_p82_iv.append(P); total_certs += 1

    print(
        f"Thm 4 (Periodic Rotor + Linear Drift P=2..50): "
        f"Raw-83={len(pd_r83)} ({pd_r83}), Raw-83+IV={len(pd_r83_iv)} ({pd_r83_iv}), "
        f"Peeled-82={len(pd_p82)} ({pd_p82}), Peeled-82+IV={len(pd_p82_iv)} ({pd_p82_iv})",
        flush=True,
    )

    elapsed = time.time() - t0
    print(f"TOTAL dual-certified exclusions verified: {total_certs}/{total_certs} (100%, 0 failures) in {elapsed:.2f}s", flush=True)

    out = {
        "experiment": "N2298",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "data/corpus.json raw[1, end) (1027 body cells; 1018 peeled 82+1 tokens raw[2, end)), strictly 60 weak ties only, NO alphabet cap (any K <= 83/82)",
        "elapsed_sec": round(elapsed, 2),
        "total_dual_certs_verified": total_certs,
        "controls": controls,
        "thm1_non_common_reset_per_panel_iv": {
            "raw83_vig_iv_P1_100": r83_vig_iv,
            "peeled82_vig_iv_P1_100": p82_vig_iv,
            "peeled82_poly_iv_D1_24": p82_poly_iv,
        },
        "thm2_two_wheel_coprime_P2_30": {
            "tested_pairs": len(coprime_pairs),
            "raw83_excluded": len(tw_r83),
            "raw83_max_combined_period": max((a * b for a, b in tw_r83), default=0),
            "raw83_iv_excluded": len(tw_r83_iv),
            "raw83_iv_max_combined_period": max((a * b for a, b in tw_r83_iv), default=0),
            "peeled82_excluded": len(tw_p82),
            "peeled82_max_combined_period": max((a * b for a, b in tw_p82), default=0),
            "peeled82_iv_excluded": len(tw_p82_iv),
            "peeled82_iv_max_combined_period": max((a * b for a, b in tw_p82_iv), default=0),
            "peeled82_excluded_pairs": tw_p82,
        },
        "thm3_three_wheel_coprime_P2_17": {
            "tested_triples": len(triples),
            "raw83_excluded": len(w3_r83),
            "raw83_max_combined_period": max((a * b * c for a, b, c in w3_r83), default=0),
            "raw83_iv_excluded": len(w3_r83_iv),
            "raw83_iv_max_combined_period": max((a * b * c for a, b, c in w3_r83_iv), default=0),
            "raw83_excluded_sample": w3_r83[:25],
        },
        "thm4_periodic_plus_linear_drift_P2_50": {
            "raw83_excluded": pd_r83,
            "raw83_iv_excluded": pd_r83_iv,
            "peeled82_excluded": pd_p82,
            "peeled82_iv_excluded": pd_p82_iv,
        },
    }
    out_path = EXP_DIR / "twowheel_nonreset_exact.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Saved {out_path}", flush=True)


if __name__ == "__main__":
    main()
