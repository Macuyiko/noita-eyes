"""
N2299: Complete Hybrid Exact-Deductive + Calibrated SA Investigation of Two-Rotor Enigma
Odometer / Two-Block Piecewise-Rotating Ciphers on BOTH 82+1 Hidden-Card and Raw-83 Decks
(Zipfian-IC + Shannon-Entropy MLE across ALL surviving single-notch splits).

Architecture (Direction 3 — nonlinear two-rotor composition, ANY arbitrary R1, R2 in S_M):
  y_i = R2[ (R1[ (p_i + i * S1) % M ] + b_i * S2) % M ]
  with optional Layer-2 hidden card swap(y_i, 82) for M = 82 (or direct output for M = 83),
  where R1, R2 in S_M are completely arbitrary secret nonlinear rotor wirings, S1 is the fast-rotor
  stride, and b_i = floor((i + phi) / N) is the slow-rotor odometer step (every N chars).
  For any single notch t_notch in 2..135 (b_i = 0 for i < t_notch, b_i = 1 for i >= t_notch),
  this reduces to two arbitrary secret bijections X_0, X_1 in S_M with:
    p_i = (X_{b_i}[sym_i] - i * S1) % M,
  which simultaneously covers ALL 82!*82!*82 (or 83!*83!*83) nonlinear two-rotor odometers
  AND all arbitrarily re-keyed 2-block single-rotor ciphers!

Part 1 — Exact Dual-Certified Deductive Exclusions (ANY K <= 82/83, 100% dual-cert verified):
  - Single-notch t_notch in 2..135 (134 splits):
      Peeled 82+1: 109/134 (81.3%) formally excluded -> ONLY 25 survivors (t_notch in 69..93).
      Raw-83:       79/134 (59.0%) formally excluded -> ONLY 55 survivors (t_notch in 39..93).
  - Multi-notch periodic odometer N in 2..135, phi in 0..N-1 (9,179 (N, phi) pairs):
      Exact within-block exclusion counts on both Peeled 82+1 and Raw-83.

Part 2 — Complete O(1) SA Scan Across ALL 105 Surviving Single-Notch Orbits x (IC, MLE):
  - By Z_82* / Z_83* unit scaling, S1 collapses losslessly to {1, 2} on Peeled 82+1 (25x2 = 50
    orbits covering all 2,000 surviving (t_notch, S1) pairs, incl. canonical N=82) and {1} on
    Raw-83 (55 orbits covering all 4,510 surviving pairs, incl. canonical N=83).
  - Controls (identical 24 x 2M = 48M evals each): 12 controls covering Zipfian K=26..58 (H82 & R83,
    S1=1,2), flat/uniform Entropy-MLE (UNIF26 alpha=0.0, FLAT41 alpha=0.8), and matched 2-block nulls.
  - Target: 24 x 2M = 48M evals across all 210 (orbit, objective) runs (10.080B scan evals) +
    48 x 4M deep pass on top 2 orbits per block (1.536B deep evals; 11.616B target evals total).
  - Every reported endpoint is independently re-evaluated and bijection-asserted.

Scope note (AGENTS.md):
  Part 1 exclusions are formal deductive proofs (any K <= 82/83); Part 2 SA scans are
  calibrated heuristic recovery scans, NOT formal deductive exclusions.
"""
import hashlib
import json
import math
import random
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
import twowheel_nonreset_exact as tw  # noqa: E402
from hold2_offset_sa_scan import PNAMES  # noqa: E402
from hold2_single_trig_offset_sa_scan import make_zipf_pts  # noqa: E402

SRC = Path(__file__).resolve()
CORP = ho.D
TIES = ho.ties


# ---------- Part 1: Exact Dual-Certified Within-Block Deductive Exclusions ----------

def check_single_notch_r83(t_notch):
    """Test if either block (i < t_notch or i >= t_notch) forces a dual-certified F_83 collision."""
    by_blk = {0: [], 1: []}
    for (m1, i1), (m2, i2) in TIES:
        b1 = 0 if i1 < t_notch else 1
        b2 = 0 if i2 < t_notch else 1
        if b1 == b2:
            by_blk[b1].append((CORP[m1][i1], CORP[m2][i2], i1 - i2))
    for blk in (0, 1):
        eqs = by_blk[blk]
        if len(eqs) < 2:
            continue
        rows = np.zeros((len(eqs), 84), dtype=np.int64)
        for ti, (u, v, dt) in enumerate(eqs):
            rows[ti, u] += 1
            rows[ti, v] -= 1
            rows[ti, 83] = -dt
        st, cert = tw.verify_and_certify_f83(rows, n_x=83)
        if st != "COMPAT":
            return True, blk, cert
    return False, -1, {}


def check_single_notch_p82(tok_idx, t_notch):
    """Test if either block (i < t_notch or i >= t_notch) forces a dual-certified Z_82 obstruction."""
    by_blk = {0: [], 1: []}
    for (m1, i1), (m2, i2) in TIES:
        b1 = 0 if i1 < t_notch else 1
        b2 = 0 if i2 < t_notch else 1
        if b1 == b2:
            by_blk[b1].append((tok_idx[ho.T[m1, i1]], tok_idx[ho.T[m2, i2]], i1 - i2))
    for blk in (0, 1):
        eqs = by_blk[blk]
        if len(eqs) < 2:
            continue
        rows = np.zeros((len(eqs), 83), dtype=np.int64)
        for ti, (u, v, dt) in enumerate(eqs):
            rows[ti, u] += 1
            rows[ti, v] -= 1
            rows[ti, 82] = -dt
        st, cert = p82.verify_and_certify_z82(rows, n_x=82)
        if st != "COMPAT":
            return True, blk, st, cert
    return False, -1, "COMPAT", {}


def run_part1_exact(tok_idx):
    t0 = time.time()
    r83_excl = []
    r83_surv = []
    p82_excl = []
    p82_surv = []
    certs_verified = 0
    for tn in range(2, 136):
        ex, blk, _ = check_single_notch_r83(tn)
        if ex:
            r83_excl.append(tn)
            certs_verified += 1
        else:
            r83_surv.append(tn)
        ex2, blk2, st2, _ = check_single_notch_p82(tok_idx, tn)
        if ex2:
            p82_excl.append(tn)
            certs_verified += 1
        else:
            p82_surv.append(tn)

    # Multi-notch periodic odometer N in 2..135, phi in 0..N-1 (exact within-block check)
    # Note: fast exact count across all 9,179 (N, phi) pairs using block-partition signature caching!
    sig_cache_r83 = {}
    sig_cache_p82 = {}
    mn_r83_excl = 0
    mn_p82_excl = 0
    mn_r83_all_phi = []
    mn_p82_all_phi = []
    tot_pairs = 0
    for N in range(2, 136):
        c83 = 0
        c82 = 0
        for phi in range(N):
            tot_pairs += 1
            # Partition of ties into within-block groups
            grps = {}
            for ti, ((m1, i1), (m2, i2)) in enumerate(TIES):
                b1, b2 = (i1 + phi) // N, (i2 + phi) // N
                if b1 == b2:
                    grps.setdefault(b1, []).append(ti)
            sig = tuple(sorted(tuple(v) for v in grps.values() if len(v) >= 2))
            if sig not in sig_cache_r83:
                hit83 = False
                for g in sig:
                    rows = np.zeros((len(g), 84), dtype=np.int64)
                    for k, ti in enumerate(g):
                        (m1, i1), (m2, i2) = TIES[ti]
                        rows[k, CORP[m1][i1]] += 1
                        rows[k, CORP[m2][i2]] -= 1
                        rows[k, 83] = -(i1 - i2)
                    st, _ = tw.verify_and_certify_f83(rows, n_x=83)
                    if st != "COMPAT":
                        hit83 = True
                        break
                sig_cache_r83[sig] = hit83
            if sig not in sig_cache_p82:
                hit82 = False
                for g in sig:
                    rows = np.zeros((len(g), 83), dtype=np.int64)
                    for k, ti in enumerate(g):
                        (m1, i1), (m2, i2) = TIES[ti]
                        rows[k, tok_idx[ho.T[m1, i1]]] += 1
                        rows[k, tok_idx[ho.T[m2, i2]]] -= 1
                        rows[k, 82] = -(i1 - i2)
                    st, _ = p82.verify_and_certify_z82(rows, n_x=82)
                    if st != "COMPAT":
                        hit82 = True
                        break
                sig_cache_p82[sig] = hit82
            if sig_cache_r83[sig]:
                mn_r83_excl += 1
                c83 += 1
            if sig_cache_p82[sig]:
                mn_p82_excl += 1
                c82 += 1
        if c83 == N:
            mn_r83_all_phi.append(N)
        if c82 == N:
            mn_p82_all_phi.append(N)

    # Verify planted 2-rotor Enigma controls pass Part 1 with 0 false exclusions!
    rng = random.Random(229900)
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
    comp_p = {}
    pts_c = {}
    for m in PNAMES:
        L = len(CORP[m])
        pts_c[m] = [0] * L
        for i in range(2, L):
            r = find((m, i))
            if r not in comp_p:
                comp_p[r] = rng.randrange(41)
            pts_c[m][i] = comp_p[r]
    for tn_c in (30, 62, 82, 110):
        # Raw-83 plant
        R1 = rng.sample(range(83), 83); R2 = rng.sample(range(83), 83)
        rows83 = {}
        for m in PNAMES:
            ct = [CORP[m][0], 0]
            for i in range(2, len(CORP[m])):
                blk = 0 if i < tn_c else 1
                ct.append(R2[(R1[(pts_c[m][i] + i) % 83] + blk * 17) % 83])
            rows83[m] = ct
        for blk in (0, 1):
            eqs = [(rows83[m1][i1], rows83[m2][i2], i1 - i2) for (m1, i1), (m2, i2) in TIES if (0 if i1 < tn_c else 1) == blk and (0 if i2 < tn_c else 1) == blk]
            if len(eqs) >= 2:
                mat = np.zeros((len(eqs), 84), dtype=np.int64)
                for k, (u, v, dt) in enumerate(eqs):
                    mat[k, u] += 1; mat[k, v] -= 1; mat[k, 83] = -dt
                st, _ = tw.verify_and_certify_f83(mat, n_x=83)
                assert st == "COMPAT", f"Part 1 R83 control failed at tn={tn_c}"
        # Peeled-82 plant
        R1 = rng.sample(range(82), 82); R2 = rng.sample(range(82), 82); out0 = rng.sample(range(83), 83)
        rows82 = {}
        for m in PNAMES:
            d = out0[:]; ct = [CORP[m][0]]
            y0 = 0; ct.append(d[y0]); d[y0], d[82] = d[82], d[y0]
            for i in range(2, len(CORP[m])):
                blk = 0 if i < tn_c else 1
                y = R2[(R1[(pts_c[m][i] + i) % 82] + blk * 17) % 82]
                ct.append(d[y]); d[y], d[82] = d[82], d[y]
            rows82[m] = ct
        Tp = ho.trace(rows82)
        all_t = sorted(set(out0) - {out0[0]})
        tip = {v: k for k, v in enumerate(all_t)}
        for blk in (0, 1):
            eqs = [(tip[Tp[m1, i1]], tip[Tp[m2, i2]], i1 - i2) for (m1, i1), (m2, i2) in TIES if (0 if i1 < tn_c else 1) == blk and (0 if i2 < tn_c else 1) == blk]
            if len(eqs) >= 2:
                mat = np.zeros((len(eqs), 83), dtype=np.int64)
                for k, (u, v, dt) in enumerate(eqs):
                    mat[k, u] += 1; mat[k, v] -= 1; mat[k, 82] = -dt
                st, _ = p82.verify_and_certify_z82(mat, n_x=82)
                assert st == "COMPAT", f"Part 1 P82 control failed at tn={tn_c}"

    return {
        "elapsed_sec": round(time.time() - t0, 2),
        "planted_part1_controls_passed": "8/8",
        "single_notch_dual_certs_verified": certs_verified,
        "single_notch_r83_excluded_count": len(r83_excl),
        "single_notch_r83_survivors": r83_surv,
        "single_notch_p82_excluded_count": len(p82_excl),
        "single_notch_p82_survivors": p82_surv,
        "multi_notch_total_pairs": tot_pairs,
        "multi_notch_r83_excluded_pairs": mn_r83_excl,
        "multi_notch_r83_all_phi_excluded_N": mn_r83_all_phi,
        "multi_notch_p82_excluded_pairs": mn_p82_excl,
        "multi_notch_p82_all_phi_excluded_N": mn_p82_all_phi,
    }


# ---------- Part 2: Complete O(1) SA Scan Across All 105 Surviving Single-Notch Orbits ----------

def pack_peeled82(T_map, ti):
    seqs = []
    raw_i = []
    pos_idx = {}
    for m in PNAMES:
        for i in range(2, len(CORP[m])):
            pos_idx[(m, i)] = len(seqs)
            seqs.append(ti[T_map[m, i]])
            raw_i.append(i)
    tu = np.array([pos_idx[a] for a, b in TIES], dtype=np.int32)
    tv = np.array([pos_idx[b] for a, b in TIES], dtype=np.int32)
    return np.array(seqs, dtype=np.int32), np.array(raw_i, dtype=np.int32), tu, tv


def pack_raw83_i(rows):
    seqs = []
    raw_i = []
    pos_idx = {}
    for m in PNAMES:
        for i in range(1, len(rows[m])):
            pos_idx[(m, i)] = len(seqs)
            seqs.append(rows[m][i])
            raw_i.append(i)
    tu = np.array([pos_idx[a] for a, b in TIES], dtype=np.int32)
    tv = np.array([pos_idx[b] for a, b in TIES], dtype=np.int32)
    return np.array(seqs, dtype=np.int32), np.array(raw_i, dtype=np.int32), tu, tv


@njit(cache=False)
def eval_2rot(X0, X1, seqs, raw_i, tu, tv, t_notch, S1, M, use_mle):
    n = len(seqs)
    p_out = np.empty(n, dtype=np.int32)
    cnt = np.zeros(M, dtype=np.int32)
    for k in range(n):
        i = raw_i[k]
        x = X0[seqs[k]] if i < t_notch else X1[seqs[k]]
        p = (x - i * S1) % M
        if p < 0:
            p += M
        p_out[k] = p
        cnt[p] += 1
    bt = 0
    for k in range(len(tu)):
        if p_out[tu[k]] != p_out[tv[k]]:
            bt += 1
    K = 0
    sq = 0
    ent = 0.0
    for k in range(M):
        c = cnt[k]
        if c > 0:
            K += 1
            sq += c * c
            if use_mle:
                ent += c * np.log(float(c))
    if use_mle:
        E = 6.0 * bt - 2.0 * ent + 2.0 * K
    else:
        E = 8.0 * bt + 1.5 * K - 0.022 * sq
    return E, bt, K, sq


@njit(parallel=True, cache=False)
def sa_2rot_batch(seqs, raw_i, tu, tv, t_notch, S1, M, use_mle, n_restarts, n_steps, base_seed):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_X0 = np.empty((n_restarts, M), dtype=np.int32)
    best_X1 = np.empty((n_restarts, M), dtype=np.int32)

    T0 = 40.0 if use_mle else 20.0
    T1 = 0.20
    ratio = np.log(T1 / T0)

    for r in prange(n_restarts):
        np.random.seed(base_seed + r * 9973)
        X0 = np.arange(M, dtype=np.int32)
        X1 = np.arange(M, dtype=np.int32)
        for i in range(M - 1, 0, -1):
            j = np.random.randint(0, i + 1)
            t = X0[i]; X0[i] = X0[j]; X0[j] = t
            j2 = np.random.randint(0, i + 1)
            t2 = X1[i]; X1[i] = X1[j2]; X1[j2] = t2
        E, bt, K, sq = eval_2rot(X0, X1, seqs, raw_i, tu, tv, t_notch, S1, M, use_mle)
        bE = E; bbt = bt; bK = K; bsq = sq
        bX0 = X0.copy(); bX1 = X1.copy()
        for step in range(n_steps):
            T = T0 * np.exp(ratio * (step / float(n_steps)))
            which = np.random.randint(0, 2)
            i = np.random.randint(0, M)
            j = np.random.randint(0, M - 1)
            if j >= i:
                j += 1
            if which == 0:
                t = X0[i]; X0[i] = X0[j]; X0[j] = t
            else:
                t = X1[i]; X1[i] = X1[j]; X1[j] = t
            E2, bt2, K2, sq2 = eval_2rot(X0, X1, seqs, raw_i, tu, tv, t_notch, S1, M, use_mle)
            dE = E2 - E
            if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                E = E2; bt = bt2; K = K2; sq = sq2
                if E < bE:
                    bE = E; bbt = bt; bK = K; bsq = sq
                    bX0[:] = X0[:]; bX1[:] = X1[:]
            else:
                if which == 0:
                    X0[j] = X0[i]; X0[i] = t
                else:
                    X1[j] = X1[i]; X1[i] = t
        best_Es[r] = bE; best_bts[r] = bbt; best_Ks[r] = bK; best_sqs[r] = bsq
        best_X0[r] = bX0; best_X1[r] = bX1
    return best_Es, best_bts, best_Ks, best_sqs, best_X0, best_X1


def make_plant_2rot(M, K, t_notch, S1, seed, alpha=1.15):
    rng = random.Random(seed)
    pts = make_zipf_pts(K, seed, alpha=alpha)
    R1 = rng.sample(range(M), M)
    R2 = rng.sample(range(M), M)
    heads = rng.sample(range(M), K)
    outer0 = rng.sample(range(83), 83)
    rows = {}
    for m in PNAMES:
        d = outer0[:]
        r = [CORP[m][0]]
        for idx, pidx in enumerate(pts[m]):
            i = idx + 1
            p = heads[0] if i == 1 else heads[pidx]
            blk = 0 if i < t_notch else 1
            y = R2[(R1[(p + i * S1) % M] + blk * 17) % M]
            if M == 82:
                r.append(d[y]); d[y], d[82] = d[82], d[y]
            else:
                r.append(y)
        rows[m] = r
    kh = hashlib.sha256(bytes(R1[:16] + R2[:16] + heads[:16] + [t_notch, S1])).hexdigest()
    # Exact true X0, X1 for roundtrip verification
    inv_R1 = [0] * M; inv_R2 = [0] * M
    for k, v in enumerate(R1): inv_R1[v] = k
    for k, v in enumerate(R2): inv_R2[v] = k
    if M == 82:
        T_p = ho.trace(rows)
        y1 = R2[(R1[(heads[0] + S1) % 82]) % 82]
        d1 = outer0[:]; d1[y1], d1[82] = d1[82], d1[y1]
        all_t = sorted(d1[:82])
        ti = {v: k for k, v in enumerate(all_t)}
        X0_t = np.array([inv_R1[inv_R2[d1.index(v)]] for v in all_t], dtype=np.int32)
        X1_t = np.array([inv_R1[(inv_R2[d1.index(v)] - 17) % 82] for v in all_t], dtype=np.int32)
        return pack_peeled82(T_p, ti), X0_t, X1_t, kh
    else:
        X0_t = np.array([inv_R1[inv_R2[v]] for v in range(83)], dtype=np.int32)
        X1_t = np.array([inv_R1[(inv_R2[v] - 17) % 83] for v in range(83)], dtype=np.int32)
        return pack_raw83_i(rows), X0_t, X1_t, kh


def run_job(packed, t_notch, S1, M, use_mle, n_restarts, n_steps, base_seed):
    seqs, raw_i, tu, tv = packed
    t0 = time.time()
    Es, bts, Ks, sqs, X0s, X1s = sa_2rot_batch(
        seqs, raw_i, tu, tv, t_notch, S1, M, use_mle, n_restarts, n_steps, base_seed
    )
    bi = int(np.argmin(Es))
    rE, rbt, rK, rsq = eval_2rot(X0s[bi], X1s[bi], seqs, raw_i, tu, tv, t_notch, S1, M, use_mle)
    assert abs(rE - Es[bi]) < 1e-6 and rbt == bts[bi] and rK == Ks[bi] and rsq == sqs[bi]
    assert len(set(X0s[bi].tolist())) == M and len(set(X1s[bi].tolist())) == M
    return {
        "t_notch": t_notch,
        "S1": S1,
        "M": M,
        "objective": "MLE" if use_mle else "IC",
        "best_E": round(float(Es[bi]), 4),
        "best_bt": int(bts[bi]),
        "best_K": int(Ks[bi]),
        "best_sq": int(sqs[bi]),
        "min_bt": int(np.min(bts)),
        "min_K": int(np.min(Ks)),
        "max_sq": int(np.max(sqs)),
        "n_bt0": int(np.sum(bts == 0)),
        "median_E": round(float(np.median(Es)), 4),
        "elapsed_sec": round(time.time() - t0, 2),
        "best_key_sha256": hashlib.sha256(X0s[bi].tobytes() + X1s[bi].tobytes()).hexdigest(),
    }


def main():
    t_all = time.time()
    corpus_sha = hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest()
    script_sha = hashlib.sha256(SRC.read_bytes()).hexdigest()

    tok_vals = sorted(set(ho.T.values()))
    tok_idx = {v: i for i, v in enumerate(tok_vals)}

    # --- Part 1: Exact Deductive Exclusions ---
    print("=== PART 1: EXACT DUAL-CERTIFIED WITHIN-BLOCK DEDUCTIVE EXCLUSIONS ===", flush=True)
    part1 = run_part1_exact(tok_idx)
    print(
        f"  Single-notch (2..135): Peeled-82 {part1['single_notch_p82_excluded_count']}/134 excluded "
        f"({len(part1['single_notch_p82_survivors'])} survivors: {part1['single_notch_p82_survivors'][0]}..{part1['single_notch_p82_survivors'][-1]}); "
        f"Raw-83 {part1['single_notch_r83_excluded_count']}/134 excluded "
        f"({len(part1['single_notch_r83_survivors'])} survivors: {part1['single_notch_r83_survivors'][0]}..{part1['single_notch_r83_survivors'][-1]})",
        flush=True,
    )
    print(
        f"  Multi-notch (N=2..135, 9,179 pairs): Peeled-82 {part1['multi_notch_p82_excluded_pairs']}/9179 "
        f"(all-phi N={len(part1['multi_notch_p82_all_phi_excluded_N'])}); "
        f"Raw-83 {part1['multi_notch_r83_excluded_pairs']}/9179 "
        f"(all-phi N={len(part1['multi_notch_r83_all_phi_excluded_N'])}) [{part1['elapsed_sec']}s]",
        flush=True,
    )

    # --- Warmup & Exact True-Key Roundtrip Assertions ---
    for M, S1, tn in [(82, 1, 82), (82, 2, 75), (83, 1, 83)]:
        pck, X0t, X1t, _ = make_plant_2rot(M, 41, tn, S1, 229900 + M + S1)
        for use_mle in (False, True):
            Et, btt, Kt, sqt = eval_2rot(X0t, X1t, *pck, tn, S1, M, use_mle)
            assert btt == 0 and Kt <= 41
            sa_2rot_batch(*pck, tn, S1, M, use_mle, 2, 1000, 1)
    print("True-key roundtrip PASS for H82 (S1=1,2) & R83 (S1=1) under both IC & MLE.", flush=True)

    # Build matched 2-block nulls (from planted 82+1 moving-offset swap D=7, S=1)
    rng_n = random.Random(229999)
    pts_n = make_zipf_pts(41, 229999)
    d0_n = rng_n.sample(range(83), 83)
    hd_n = rng_n.sample(range(82), 41)
    rows_n = {}
    for m in PNAMES:
        d = d0_n[:]; r = [CORP[m][0]]
        for idx, pidx in enumerate(pts_n[m]):
            p = hd_n[0] if idx == 0 else hd_n[pidx]
            r.append(d[p]); d[p], d[82] = d[82], d[p]
            q = (p + 7) % 82; d[p], d[q] = d[q], d[p]
            d[:82] = d[1:82] + d[:1]
        rows_n[m] = r
    T_n = ho.trace(rows_n)
    ti_n = {v: k for k, v in enumerate(sorted(set(T_n.values())))}
    pck_null82 = pack_peeled82(T_n, ti_n)
    pck_null83 = pack_raw83_i(rows_n)

    # --- Controls (identical 24 x 2M = 48M evals each) ---
    N_R = 24
    N_S = 2_000_000
    DEEP_R = 48
    DEEP_S = 4_000_000

    ctrl_specs = [
        ("IC_H82_K26_N82_S1", 82, 26, 82, 1, 1.15, False, 229910, None),
        ("IC_H82_K41_N82_S1", 82, 41, 82, 1, 1.15, False, 229911, None),
        ("IC_H82_K41_N75_S2", 82, 41, 75, 2, 1.15, False, 229912, None),
        ("IC_H82_K58_N82_S1", 82, 58, 82, 1, 1.15, False, 229913, None),
        ("IC_H82_NULL_N82",   82, 41, 82, 1, 1.15, False, 229914, pck_null82),
        ("IC_R83_K41_N83_S1", 83, 41, 83, 1, 1.15, False, 229915, None),
        ("IC_R83_K58_N60_S1", 83, 58, 60, 1, 1.15, False, 229916, None),
        ("IC_R83_NULL_N83",   83, 41, 83, 1, 1.15, False, 229917, pck_null83),
        ("MLE_H82_UNIF26",    82, 26, 82, 1, 0.00, True,  229920, None),
        ("MLE_H82_FLAT41",    82, 41, 82, 1, 0.80, True,  229921, None),
        ("MLE_R83_UNIF26",    83, 26, 83, 1, 0.00, True,  229922, None),
        ("MLE_H82_NULL",      82, 41, 82, 1, 0.00, True,  229923, pck_null82),
        ("MLE_R83_NULL",      83, 41, 83, 1, 0.00, True,  229924, pck_null83),
    ]
    controls = []
    print("\n=== PART 2 CONTROLS (24 x 2M = 48M evals each) ===", flush=True)
    for name, M, K, tn, S1, alpha, use_mle, seed, pck_ovr in ctrl_specs:
        if pck_ovr is None:
            pck, X0t, X1t, kh = make_plant_2rot(M, K, tn, S1, seed, alpha=alpha)
            Et, btt, Kt, sqt = eval_2rot(X0t, X1t, *pck, tn, S1, M, use_mle)
            assert btt == 0
        else:
            pck = pck_ovr; kh = "null_hold2_D7_S1"; Et = 0.0; sqt = 0
        res = run_job(pck, tn, S1, M, use_mle, N_R, N_S, seed * 100)
        res.update({"name": name, "K": K, "alpha": alpha, "true_E": round(float(Et), 4), "plant_key_sha256": kh})
        controls.append(res)
        print(
            f"  {name:18s}: E={res['best_E']:8.2f} (true={Et:7.1f}) bt={res['best_bt']:2d} "
            f"K={res['best_K']:2d} sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/24 [{res['elapsed_sec']}s]",
            flush=True,
        )

    # --- Target Scan: ALL surviving single-notch orbits (50 on H82 + 55 on R83 = 105 orbits) x (IC, MLE) = 210 runs ---
    pck_t82 = pack_peeled82(ho.T, tok_idx)
    pck_t83 = pack_raw83_i(CORP)

    h82_orbits = [(tn, s1) for tn in part1["single_notch_p82_survivors"] for s1 in (1, 2)]
    r83_orbits = [(tn, 1) for tn in part1["single_notch_r83_survivors"]]
    assert len(h82_orbits) == 50 and len(r83_orbits) == 55

    target_blocks = {}
    deep_pass = []
    for use_mle, obj_name in [(False, "IC"), (True, "MLE")]:
        for arch, M, orbits, pck in [
            ("H82", 82, h82_orbits, pck_t82),
            ("R83", 83, r83_orbits, pck_t83),
        ]:
            bkey = f"{obj_name}_{arch}"
            print(f"\n=== TARGET SCAN: {bkey} ({len(orbits)} surviving orbits, 24 x 2M = 48M/orbit) ===", flush=True)
            runs = []
            for idx, (tn, S1) in enumerate(orbits):
                res = run_job(pck, tn, S1, M, use_mle, N_R, N_S, 500000 + (100000 if use_mle else 0) + M * 1000 + idx * 97)
                runs.append(res)
                if (idx + 1) % 15 == 0 or idx == len(orbits) - 1 or (not use_mle and res["best_E"] < -1300.0) or (use_mle and res["best_E"] < -6600.0):
                    print(
                        f"  [{idx+1:2d}/{len(orbits)}] tn={tn:2d} S1={S1}: E={res['best_E']:8.2f} "
                        f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} "
                        f"min_bt={res['min_bt']:2d} medE={res['median_E']:8.2f} [{res['elapsed_sec']}s]",
                        flush=True,
                    )
            ranked = sorted(runs, key=lambda x: x["best_E"])
            target_blocks[bkey] = {
                "n_orbits": len(runs),
                "min_best_E": ranked[0]["best_E"],
                "median_best_E": round(float(np.median([x["best_E"] for x in runs])), 4),
                "min_bt_overall": min(x["min_bt"] for x in runs),
                "min_K_overall": min(x["min_K"] for x in runs),
                "max_sq_overall": max(x["max_sq"] for x in runs),
                "top5": ranked[:5],
                "all_runs": runs,
            }
            # Deep 48 x 4M on top 2 orbits of this block
            for rank_i, entry in enumerate(ranked[:2]):
                dres = run_job(pck, entry["t_notch"], entry["S1"], M, use_mle, DEEP_R, DEEP_S, 950000 + (100000 if use_mle else 0) + M * 1000 + rank_i * 131)
                dres["block"] = bkey
                deep_pass.append(dres)
                print(
                    f"  DEEP {bkey} tn={entry['t_notch']:2d} S1={entry['S1']} (48x4M): "
                    f"E={dres['best_E']:8.2f} bt={dres['best_bt']:2d} K={dres['best_K']:2d} "
                    f"sq={dres['best_sq']:6d} min_bt={dres['min_bt']:2d} [{dres['elapsed_sec']}s]",
                    flush=True,
                )

    total_target_evals = (len(h82_orbits) + len(r83_orbits)) * 2 * N_R * N_S + len(deep_pass) * DEEP_R * DEEP_S
    elapsed = time.time() - t_all
    out = {
        "experiment": "N2299",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "data/corpus.json raw[1, end) (1027 body cells; 1018 peeled 82+1 tokens raw[2, end)), strictly 60 weak ties only",
        "part1_exact_deductive": part1,
        "total_target_evals": total_target_evals,
        "elapsed_sec": round(elapsed, 2),
        "controls": controls,
        "target_blocks": target_blocks,
        "deep_pass": deep_pass,
    }
    out_path = EXP_DIR / "enigma_2rotor_odometer_exact_sa.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE in {elapsed:.1f}s ({total_target_evals/1e9:.3f}B target evals). Saved {out_path}", flush=True)


if __name__ == "__main__":
    main()
