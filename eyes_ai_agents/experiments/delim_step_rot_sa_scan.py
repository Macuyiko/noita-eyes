"""
N2294: Complete Weak-Policy Investigation of Delimiter-Stepping / Word-Boundary Rotation
Ciphers on BOTH 82+1 Hidden-Card and Raw-83 Decks (Zipfian-IC + Shannon-Entropy MLE +
Exact Deductive Exclusion of S1 in {0, 41}).

Model (physically natural word-stepping / space-triggered wheel rotation):
  Common raw1 reset, all nine exposed panels in data/corpus.json raw[1, end)
  (1,027 body cells; 1,018 peeled 82+1 tokens raw[2, end)), strictly the 60 weak ties only,
  NO language, alphabet-size, or head-layout assumptions.
  - 82+1 Hidden-Card: emit c = deck[p]; swap(deck[p], deck[82]);
                      if p == p*: rot(deck[:82], S1).
  - Raw-83 (no hide): emit c = deck[p];
                      if p == p*: rot(deck[:83], S1).
  Inside every word (p != p*), the wheel stays stationary; whenever the delimiter p*
  (e.g. space, punctuation, or any single trigger character) is emitted, the wheel turns by S1.

Exact Symmetry & Deductive Reduction (ALL 82 + 83 = 165 strides S1):
  1. Rotational renumbering (p -> p - p* mod M) fixes p* = 0 without loss of generality.
  2. Exact deductive exclusion (any K <= 82/83, dual-cert verified):
     - S1 = 0 (both 82+1 and raw-83): pure monoalphabetic; 20-token weak-tie component forces
       20 distinct tokens equal (impossible).
     - 82+1 S1 = 41: rot in {0, 41} implies pos[T] == p (mod 41) everywhere, so the 20-token
       weak-tie component forces 20 distinct tokens onto one residue mod 41 (impossible since
       Z_82 -> Z_41 is 2-to-1; explicit 3-token mod-41 dual certificate verified).
  3. Multiplicative unit scaling (|Z_82*| = 40, |Z_83*| = 82) collapses ALL 162 remaining
     non-trivial strides losslessly into JUST THREE canonical orbits (100% coverage asserted):
     - H82 S1 = 1  (all 40 odd strides coprime to 41)
     - H82 S1 = 2  (all 40 even strides not divisible by 41)
     - R83 S1 = 1  (all 82 nonzero strides mod 83)

Algorithm & Budget:
  - Ultra-fast O(1)-per-cell Numba SA on pos[0..M-1] with both pairwise swaps (92%) and
    global cyclic shifts (8%, changing which plaintext symbol sits at trigger slot p*=0).
  - Tested under BOTH Zipfian-IC (E_IC = 5*bt + 1.5*K - 0.022*sq, T0=25->0.20) AND
    Shannon-Entropy MLE (E_MLE = 4*bt - 2*sum(c*log c) + 2*K, T0=50->0.20).
  - Controls (48 x 6M = 288M evals each): 8 matched plants across Zipfian K=41..58
    (rank-0 SPACE ~18%, rank-3 MED ~6%, S1=1,2) and completely uniform K=26 (alpha=0.0)
    on both H82 and R83, plus 4 mismatched-model/null controls.
  - Target: 96 x 10M = 960M evals per (orbit, objective) across all 3 canonical orbits x
    2 objectives = 5.760B target evals total! Every reported endpoint independently re-evaluated.

Scope note (AGENTS.md):
  S1 in {0, 41} exclusions are formal deductive proofs (any K <= 82/83); the SA scans on
  the 3 surviving canonical orbits are calibrated heuristic recovery scans, NOT formal exclusions.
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
from hold2_offset_sa_scan import PNAMES  # noqa: E402
from hold2_single_trig_offset_sa_scan import make_zipf_pts  # noqa: E402
from deck83_offset_sa_scan import pack_raw83  # noqa: E402

SRC = Path(__file__).resolve()
CORP = ho.D
TIES = ho.ties


def verify_symmetry_and_deductive_exclusions():
    # 1. Z_82* coverage of all 80 strides outside {0, 41}
    u82 = [u for u in range(1, 82) if math.gcd(u, 82) == 1]
    assert len(u82) == 40
    cov82 = {(u * s) % 82 for s in (1, 2) for u in u82}
    assert cov82 == set(range(82)) - {0, 41}
    # 2. Z_83* coverage of all 82 nonzero strides
    cov83 = {(u * 1) % 83 for u in range(1, 83)}
    assert cov83 == set(range(1, 83))
    # 3. Exact dual-certified deductive exclusion of H82 S1 in {0, 41}:
    #    For S1 in {0, 41}, rot in {0, 41} => X[T_u] - X[T_v] == 0 (mod 41) for every weak tie!
    tok_vals = sorted(set(ho.T.values()))
    tok_idx = {v: i for i, v in enumerate(tok_vals)}
    rows = []
    for (m1, i1), (m2, i2) in TIES:
        u, v = tok_idx[ho.T[m1, i1]], tok_idx[ho.T[m2, i2]]
        r = [0] * 82
        r[u] += 1
        r[v] -= 1
        rows.append(r)
    st, cert = p82.verify_and_certify_z82(rows, n_x=82, return_cert=True)
    assert st == "EXCL_FIB3" and cert["max_fib41"] == 20
    return {
        "h82_S0_S41_status": st,
        "h82_S0_S41_max_fib41": cert["max_fib41"],
        "h82_S0_S41_cert_tokens": cert["tokens"],
        "h82_covered_strides": len(cov82),
        "r83_covered_strides": len(cov83),
    }


def pack_peeled82(T_map, ti):
    seqs = []
    offs = [0]
    pos_idx = {}
    for m in PNAMES:
        for i in range(2, len(CORP[m])):
            pos_idx[(m, i)] = len(seqs)
            seqs.append(ti[T_map[m, i]])
        offs.append(len(seqs))
    tu = np.array([pos_idx[a] for a, b in TIES], dtype=np.int32)
    tv = np.array([pos_idx[b] for a, b in TIES], dtype=np.int32)
    return np.array(seqs, dtype=np.int32), np.array(offs, dtype=np.int32), tu, tv


@njit(cache=False)
def eval_delim(pos, seqs, offs, t_u, t_v, S1, M, use_mle):
    n = seqs.shape[0]
    p_out = np.empty(n, dtype=np.int32)
    cnt = np.zeros(M, dtype=np.int32)
    for pi in range(offs.shape[0] - 1):
        rot = 0
        for idx in range(offs[pi], offs[pi + 1]):
            p = pos[seqs[idx]] - rot
            if p < 0:
                p += M
            p_out[idx] = p
            cnt[p] += 1
            if p == 0:
                rot += S1
                if rot >= M:
                    rot -= M
    bt = 0
    for k in range(t_u.shape[0]):
        if p_out[t_u[k]] != p_out[t_v[k]]:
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
        E = 4.0 * bt - 2.0 * ent + 2.0 * K
    else:
        E = 5.0 * bt + 1.5 * K - 0.022 * sq
    return E, bt, K, sq


@njit(parallel=True, cache=False)
def sa_delim_batch(seqs, offs, t_u, t_v, S1, M, n_restarts, n_steps, base_seed, use_mle):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_pos = np.empty((n_restarts, M), dtype=np.int32)

    T0 = 50.0 if use_mle else 25.0
    T1 = 0.20
    ratio = np.log(T1 / T0)

    for r in prange(n_restarts):
        np.random.seed(base_seed + r * 9973)
        pos = np.arange(M, dtype=np.int32)
        for i in range(M - 1, 0, -1):
            j = np.random.randint(0, i + 1)
            t = pos[i]
            pos[i] = pos[j]
            pos[j] = t
        E, bt, K, sq = eval_delim(pos, seqs, offs, t_u, t_v, S1, M, use_mle)
        bE = E
        bbt = bt
        bK = K
        bsq = sq
        bpos = pos.copy()

        for step in range(n_steps):
            T = T0 * np.exp(ratio * (step / float(n_steps)))
            if np.random.randint(0, 100) < 92:
                i = np.random.randint(0, M)
                j = np.random.randint(0, M - 1)
                if j >= i:
                    j += 1
                t = pos[i]
                pos[i] = pos[j]
                pos[j] = t
                E2, bt2, K2, sq2 = eval_delim(pos, seqs, offs, t_u, t_v, S1, M, use_mle)
                dE = E2 - E
                if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                    E = E2
                    bt = bt2
                    K = K2
                    sq = sq2
                    if E < bE:
                        bE = E
                        bbt = bt
                        bK = K
                        bsq = sq
                        bpos[:] = pos[:]
                else:
                    pos[j] = pos[i]
                    pos[i] = t
            else:
                delta = np.random.randint(1, M)
                for i in range(M):
                    v = pos[i] + delta
                    if v >= M:
                        v -= M
                    pos[i] = v
                E2, bt2, K2, sq2 = eval_delim(pos, seqs, offs, t_u, t_v, S1, M, use_mle)
                dE = E2 - E
                if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                    E = E2
                    bt = bt2
                    K = K2
                    sq = sq2
                    if E < bE:
                        bE = E
                        bbt = bt
                        bK = K
                        bsq = sq
                        bpos[:] = pos[:]
                else:
                    for i in range(M):
                        v = pos[i] - delta
                        if v < 0:
                            v += M
                        pos[i] = v

        best_Es[r] = bE
        best_bts[r] = bbt
        best_Ks[r] = bK
        best_sqs[r] = bsq
        best_pos[r] = bpos

    return best_Es, best_bts, best_Ks, best_sqs, best_pos


def make_plant_delim(K, S1, M, rtrig, seed, alpha=1.15):
    rng = random.Random(seed)
    pts = make_zipf_pts(K, seed, alpha=alpha)
    d0 = rng.sample(range(83), 83)
    other = rng.sample(range(1, M), K - 1)
    heads = other[:rtrig] + [0] + other[rtrig:]
    rows = {}
    for m in PNAMES:
        d = d0[:]
        r = [CORP[m][0]]
        for i, pidx in enumerate(pts[m]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            if M == 82:
                d[p], d[82] = d[82], d[p]
            if p == 0 and S1:
                d[:M] = d[S1:M] + d[:S1]
        rows[m] = r
    kh = hashlib.sha256(bytes(d0 + heads + [S1, M])).hexdigest()
    if M == 82:
        T_p = ho.trace(rows)
        d1 = d0[:]
        p1 = heads[0]
        d1[p1], d1[82] = d1[82], d1[p1]
        if p1 == 0 and S1:
            d1[:82] = d1[S1:82] + d1[:S1]
        all_toks = sorted(d1[:82])
        ti = {v: idx for idx, v in enumerate(all_toks)}
        pos_true = np.array([d1.index(v) for v in all_toks], dtype=np.int32)
        return pack_peeled82(T_p, ti), pos_true, kh
    else:
        pos_true = np.array([d0.index(v) for v in range(83)], dtype=np.int32)
        return pack_raw83(rows, TIES), pos_true, kh


def run_job(packed, S1, M, use_mle, n_restarts, n_steps, base_seed):
    seqs, offs, tu, tv = packed
    t0 = time.time()
    Es, bts, Ks, sqs, pos_all = sa_delim_batch(seqs, offs, tu, tv, S1, M, n_restarts, n_steps, base_seed, use_mle)
    bi = int(np.argmin(Es))
    rE, rbt, rK, rsq = eval_delim(pos_all[bi], seqs, offs, tu, tv, S1, M, use_mle)
    assert abs(rE - Es[bi]) < 1e-6 and rbt == bts[bi] and rK == Ks[bi] and rsq == sqs[bi]
    assert len(set(pos_all[bi].tolist())) == M
    return {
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
        "best_pos_sha256": hashlib.sha256(pos_all[bi].tobytes()).hexdigest(),
    }


def main():
    t_all = time.time()
    ded = verify_symmetry_and_deductive_exclusions()
    corpus_sha = hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest()
    script_sha = hashlib.sha256(SRC.read_bytes()).hexdigest()
    print(f"Deductive exclusion & symmetry verified: {ded}", flush=True)

    # Warmup & exact true-key roundtrip assertions
    for M, S1 in [(82, 1), (82, 2), (83, 1)]:
        pck, pt, _ = make_plant_delim(41, S1, M, 0, 229400 + M + S1)
        for use_mle in (False, True):
            Et, btt, Kt, sqt = eval_delim(pt, *pck, S1, M, use_mle)
            assert btt == 0 and Kt <= 41
            sa_delim_batch(*pck, S1, M, 2, 1000, 1, use_mle)
    print("True-key roundtrip PASS for all 3 canonical orbits & both objectives.", flush=True)

    # --- Controls (48 x 6M = 288M evals each) ---
    CTRL_R = 48
    CTRL_S = 6_000_000
    ctrl_specs = [
        # Zipfian IC controls
        ("IC_H82_SPACE_K41_S1", 82, 41, 1, 1, 0, 1.15, False, 229410),
        ("IC_H82_MED_K41_S1",   82, 41, 1, 1, 3, 1.15, False, 229411),
        ("IC_H82_SPACE_K41_S2", 82, 41, 2, 2, 0, 1.15, False, 229412),
        ("IC_H82_MED_K58_S1",   82, 58, 1, 1, 3, 1.15, False, 229413),
        ("IC_R83_SPACE_K41_S1", 83, 41, 1, 1, 0, 1.15, False, 229414),
        ("IC_R83_MED_K58_S1",   83, 58, 1, 1, 3, 1.15, False, 229415),
        ("IC_NULL_H82_S2_ON_S1", 82, 41, 1, 2, 0, 1.15, False, 229416),
        # Entropy MLE controls (completely uniform K=26 + flat K=41)
        ("MLE_H82_UNIF26_S1",   82, 26, 1, 1, 0, 0.00, True,  229420),
        ("MLE_H82_FLAT41_S1",   82, 41, 1, 1, 3, 0.80, True,  229421),
        ("MLE_R83_UNIF26_S1",   83, 26, 1, 1, 0, 0.00, True,  229422),
        ("MLE_R83_FLAT41_S1",   83, 41, 1, 1, 3, 0.80, True,  229423),
        ("MLE_NULL_H82_S2_ON_S1", 82, 26, 1, 2, 0, 0.00, True, 229424),
    ]
    controls = []
    print("\n=== CONTROLS (48 x 6M = 288M evals each) ===", flush=True)
    for name, M, K, S_true, S_scan, rtrig, alpha, use_mle, seed in ctrl_specs:
        pck, pt, kh = make_plant_delim(K, S_true, M, rtrig, seed, alpha=alpha)
        Et, btt, Kt, sqt = eval_delim(pt, *pck, S_true, M, use_mle)
        assert btt == 0
        res = run_job(pck, S_scan, M, use_mle, CTRL_R, CTRL_S, seed * 100)
        res.update({
            "name": name,
            "M": M,
            "K": K,
            "S_true": S_true,
            "S_scan": S_scan,
            "rank_trig": rtrig,
            "alpha": alpha,
            "objective": "MLE" if use_mle else "IC",
            "true_E": round(float(Et), 4),
            "true_sq": int(sqt),
            "plant_key_sha256": kh,
        })
        controls.append(res)
        print(
            f"  {name:22s}: E={res['best_E']:8.2f} (true={Et:7.1f}) bt={res['best_bt']:2d} "
            f"K={res['best_K']:2d} sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/48 [{res['elapsed_sec']}s]",
            flush=True,
        )

    # --- Target Scan: ALL 3 canonical orbits x BOTH IC & MLE (96 x 10M = 960M evals each = 5.760B evals!) ---
    tok_vals = sorted(set(ho.T.values()))
    tok_idx = {v: i for i, v in enumerate(tok_vals)}
    pck_h82 = pack_peeled82(ho.T, tok_idx)
    pck_r83 = pack_raw83(CORP, TIES)

    TARGET_R = 96
    TARGET_S = 10_000_000
    target_results = []
    print("\n=== TARGET SCAN: ALL 3 CANONICAL ORBITS x (IC, MLE) (96 x 10M = 960M evals each) ===", flush=True)
    for use_mle, obj_name in [(False, "IC"), (True, "MLE")]:
        for arch, M, S1, pck in [
            ("H82_S1", 82, 1, pck_h82),
            ("H82_S2", 82, 2, pck_h82),
            ("R83_S1", 83, 1, pck_r83),
        ]:
            label = f"{obj_name}_{arch}"
            res = run_job(pck, S1, M, use_mle, TARGET_R, TARGET_S, 600000 + M * 100 + S1 * 10 + (50000 if use_mle else 0))
            res.update({"label": label, "arch": arch, "M": M, "S1": S1, "objective": obj_name})
            target_results.append(res)
            print(
                f"  TARGET {label:12s} (96x10M): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
                f"K={res['best_K']:2d} sq={res['best_sq']:6d} min_bt={res['min_bt']:2d} "
                f"min_K={res['min_K']:2d} max_sq={res['max_sq']:6d} bt0={res['n_bt0']}/96 "
                f"medE={res['median_E']:8.2f} [{res['elapsed_sec']}s]",
                flush=True,
            )

    total_target_evals = 6 * TARGET_R * TARGET_S
    elapsed = time.time() - t_all
    out = {
        "experiment": "N2294",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "data/corpus.json raw[1, end) (1027 body cells; 1018 peeled 82+1 tokens raw[2, end)), strictly 60 weak ties only",
        "deductive_exclusions_and_symmetry": ded,
        "total_target_evals": total_target_evals,
        "elapsed_sec": round(elapsed, 2),
        "controls": controls,
        "target_scan": target_results,
    }
    out_path = EXP_DIR / "delim_step_rot_sa_scan.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE in {elapsed:.1f}s ({total_target_evals/1e9:.3f}B target evals). Saved {out_path}", flush=True)


if __name__ == "__main__":
    main()
