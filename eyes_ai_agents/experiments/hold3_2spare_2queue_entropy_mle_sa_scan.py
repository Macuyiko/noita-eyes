"""
N2290: Complete 10-orbit Shannon-Entropy MLE blind joint (deck0, bits[0..80]) SA scan
reopening BOTH 81+2 two-hidden-card architectures (N2275 input-selected 2-spare AND
N2276 toggle-queue 2-spare) in the flat/uniform/homophonic plaintext regime.

Models (all 2 * 81 * 2^81 = 3.92e26 two-hidden-card ciphers):
  Common raw1 reset, all nine exposed panels in data/corpus.json raw[1, end)
  (1,027 body cells), strictly the 60 repeat-supported weak ties only (hold2_offset.ties),
  NO language, layout, or class-size assumptions.
  - Family A (2SPARE, N2275): emit deck[p]; h = 81 + cls[p]; swap(deck[p], deck[h]); rot(deck[:81], S).
  - Family B (2QUEUE, N2276): emit deck[p]; swap(deck[p], deck[81]);
                              if trig[p]: swap(deck[81], deck[82]); rot(deck[:81], S).

Exact Symmetry Reduction:
  Unit scaling u in Z_81* (54 units coprime to 3) preserves arbitrary subsets of 0..80
  and collapses all 81 strides S in 0..80 losslessly into 5 canonical strides
  S in {1, 3, 9, 27, 0} per family (10 canonical orbits total; 100% coverage asserted).

Objective (Shannon-Entropy MLE — replaces quadratic IC which is blind to flat/uniform plaintexts):
  E_MLE(d0, bits) = 20.0 * n_illegal + 8.0 * bad_ties - 2.0 * sum_{c>0} c*log(c) + 2.0 * K
  Temperature schedule T0 = 45.0 -> T1 = 0.25 with stratified bit-density initialization.

Budget:
  - Controls (identical 48 x 4M = 192M evals each):
      2SPARE: UNIF K=26 (alpha=0.0), FLAT K=32 (alpha=0.5), ZIPF K=58 (alpha=1.15), + mismatched null (S=3 on S=1 plant).
      2QUEUE: UNIF K=26 (alpha=0.0), FLAT K=32 (alpha=0.5), FLAT K=41 (alpha=0.8), ZIPF K=58 (alpha=1.15), + mismatched null.
  - Target scan: 48 x 4M = 192M evals/orbit across all 10 orbits (1.920B scan evals)
    + 48 x 8M = 384M deep pass on top 2 strides per family (1.536B deep evals; 3.456B target evals total).
  - Every reported endpoint is independently re-evaluated to assert exact (E, n_ill, bt, K, sq) identity.

Scope note (AGENTS.md):
  Calibrated heuristic recovery scan, NOT a formal deductive exclusion.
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

from hold2_offset import D as CORP, ties  # noqa: E402
from hold2_offset_sa_scan import PNAMES  # noqa: E402
from hold2_single_trig_offset_sa_scan import make_zipf_pts  # noqa: E402
from deck83_offset_sa_scan import pack_raw83  # noqa: E402
from hold3_2spare_rot_sa_scan import enc_2spare  # noqa: E402
from hold3_2queue_rot_sa_scan import enc_2queue  # noqa: E402

SRC = Path(__file__).resolve()
CANON_STRIDES = [1, 3, 9, 27, 0]


def verify_z81_coverage():
    units = [u for u in range(1, 81) if math.gcd(u, 81) == 1]
    assert len(units) == 54
    covered = set()
    for s in CANON_STRIDES:
        for u in units:
            covered.add((u * s) % 81)
    assert covered == set(range(81)), f"Incomplete Z_81* coverage: {len(covered)}"
    return len(covered)


@njit(cache=False)
def eval_mle_81p2(d0, bits, seqs, offs, t_u, t_v, S_val, kind):
    """
    kind = 0: 2SPARE (input-selected spare h = 81 + bits[p])
    kind = 1: 2QUEUE (toggle-queue: swap(p,81); if bits[p]: swap(81,82))
    """
    n_tot = seqs.shape[0]
    p_out = np.empty(n_tot, dtype=np.int32)
    cnt = np.zeros(81, dtype=np.int32)
    n_p = offs.shape[0] - 1
    d = np.empty(83, dtype=np.int32)
    inv = np.empty(83, dtype=np.int32)
    n_ill = 0
    for pi in range(n_p):
        lo = offs[pi]
        hi = offs[pi + 1]
        for j in range(83):
            v = d0[j]
            d[j] = v
            inv[v] = j
        rot = 0
        for idx in range(lo, hi):
            c = seqs[idx]
            phys = inv[c]
            if phys >= 81:
                n_ill += 1
                p_out[idx] = -1 - n_ill
            else:
                p = phys - rot
                if p < 0:
                    p += 81
                p_out[idx] = p
                cnt[p] += 1
                if kind == 0:
                    h = 82 if bits[p] == 1 else 81
                    vh = d[h]
                    d[phys] = vh
                    d[h] = c
                    inv[vh] = phys
                    inv[c] = h
                else:
                    v81 = d[81]
                    d[phys] = v81
                    d[81] = c
                    inv[v81] = phys
                    inv[c] = 81
                    if bits[p] == 1:
                        v82 = d[82]
                        d[81] = v82
                        d[82] = c
                        inv[v82] = 81
                        inv[c] = 82
            rot += S_val
            if rot >= 81:
                rot -= 81
    bt = 0
    for k in range(t_u.shape[0]):
        if p_out[t_u[k]] != p_out[t_v[k]]:
            bt += 1
    K = 0
    sq = 0
    ent = 0.0
    for k in range(81):
        c = cnt[k]
        if c > 0:
            K += 1
            sq += c * c
            ent += c * np.log(float(c))
    E = 20.0 * n_ill + 8.0 * bt - 2.0 * ent + 2.0 * K
    return E, n_ill, bt, K, sq


@njit(parallel=True, cache=False)
def sa_batch_mle_81p2(seqs, offs, t_u, t_v, S_val, kind, n_restarts, n_steps, base_seed):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_ills = np.empty(n_restarts, dtype=np.int32)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_d0s = np.empty((n_restarts, 83), dtype=np.int32)
    best_bits = np.empty((n_restarts, 81), dtype=np.int32)

    T0 = 45.0
    T1 = 0.25
    ratio = np.log(T1 / T0)

    for r in prange(n_restarts):
        np.random.seed(base_seed + r * 9973)
        d0 = np.arange(83, dtype=np.int32)
        for i in range(82, 0, -1):
            j = np.random.randint(0, i + 1)
            t = d0[i]
            d0[i] = d0[j]
            d0[j] = t
        p_init = 0.1 + 0.8 * ((r % 6) / 5.0)
        bits = np.zeros(81, dtype=np.int32)
        for i in range(81):
            if np.random.random() < p_init:
                bits[i] = 1
        E, ni, bt, K, sq = eval_mle_81p2(d0, bits, seqs, offs, t_u, t_v, S_val, kind)
        bE = E
        bni = ni
        bbt = bt
        bK = K
        bsq = sq
        bd0 = d0.copy()
        bbits = bits.copy()

        for step in range(n_steps):
            T = T0 * np.exp(ratio * (step / float(n_steps)))
            if np.random.randint(0, 100) < 72:
                i = np.random.randint(0, 83)
                j = np.random.randint(0, 82)
                if j >= i:
                    j += 1
                t = d0[i]
                d0[i] = d0[j]
                d0[j] = t
                E2, ni2, bt2, K2, sq2 = eval_mle_81p2(d0, bits, seqs, offs, t_u, t_v, S_val, kind)
                dE = E2 - E
                if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                    E = E2
                    ni = ni2
                    bt = bt2
                    K = K2
                    sq = sq2
                    if E < bE:
                        bE = E
                        bni = ni
                        bbt = bt
                        bK = K
                        bsq = sq
                        bd0[:] = d0[:]
                        bbits[:] = bits[:]
                else:
                    d0[j] = d0[i]
                    d0[i] = t
            else:
                i = np.random.randint(0, 81)
                bits[i] = 1 - bits[i]
                E2, ni2, bt2, K2, sq2 = eval_mle_81p2(d0, bits, seqs, offs, t_u, t_v, S_val, kind)
                dE = E2 - E
                if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                    E = E2
                    ni = ni2
                    bt = bt2
                    K = K2
                    sq = sq2
                    if E < bE:
                        bE = E
                        bni = ni
                        bbt = bt
                        bK = K
                        bsq = sq
                        bd0[:] = d0[:]
                        bbits[:] = bits[:]
                else:
                    bits[i] = 1 - bits[i]

        best_Es[r] = bE
        best_ills[r] = bni
        best_bts[r] = bbt
        best_Ks[r] = bK
        best_sqs[r] = bsq
        best_d0s[r] = bd0
        best_bits[r] = bbits

    return best_Es, best_ills, best_bts, best_Ks, best_sqs, best_d0s, best_bits


def run_job(seqs, offs, tu, tv, S_val, kind, n_restarts, n_steps, base_seed):
    t0 = time.time()
    Es, ills, bts, Ks, sqs, d0s, bits_all = sa_batch_mle_81p2(
        seqs, offs, tu, tv, S_val, kind, n_restarts, n_steps, base_seed
    )
    bi = int(np.argmin(Es))
    # Independent re-evaluation assertion on best endpoint
    rE, rni, rbt, rK, rsq = eval_mle_81p2(d0s[bi], bits_all[bi], seqs, offs, tu, tv, S_val, kind)
    assert abs(rE - Es[bi]) < 1e-6 and rni == ills[bi] and rbt == bts[bi] and rK == Ks[bi] and rsq == sqs[bi]
    n_exact = int(np.sum((ills == 0) & (bts == 0)))
    return {
        "best_E": round(float(Es[bi]), 4),
        "best_ill": int(ills[bi]),
        "best_bt": int(bts[bi]),
        "best_K": int(Ks[bi]),
        "best_sq": int(sqs[bi]),
        "n_exact_bt0": n_exact,
        "min_bt_ill0": int(np.min(bts[ills == 0])) if np.any(ills == 0) else 999,
        "median_E": round(float(np.median(Es)), 4),
        "elapsed_sec": round(time.time() - t0, 2),
        "best_key_sha256": hashlib.sha256(d0s[bi].tobytes() + bits_all[bi].tobytes()).hexdigest(),
    }


def main():
    t_all = time.time()
    n_cov = verify_z81_coverage()
    corpus_sha = hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest()
    script_sha = hashlib.sha256(SRC.read_bytes()).hexdigest()

    # Warmup + true-key roundtrip assertions for both families
    for kind, enc_fn in [(0, enc_2spare), (1, enc_2queue)]:
        rng = random.Random(228900 + kind)
        pts = make_zipf_pts(26, 228900 + kind, alpha=0.0)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(81), 26)
        bset = set(rng.sample(range(81), 40))
        rows = enc_fn(pts, d0, heads, bset, 1)
        seqs, offs, tu, tv = pack_raw83(rows, ties)
        bits_arr = np.array([1 if i in bset else 0 for i in range(81)], dtype=np.int32)
        Et, nit, btt, Kt, sqt = eval_mle_81p2(np.array(d0, dtype=np.int32), bits_arr, seqs, offs, tu, tv, 1, kind)
        assert nit == 0 and btt == 0 and Kt <= 26
        sa_batch_mle_81p2(seqs, offs, tu, tv, 1, kind, 2, 1000, 1)
    print(f"Z_81* coverage={n_cov}/81 & true-key roundtrip PASS for both 2SPARE and 2QUEUE.", flush=True)

    N_RESTARTS = 48
    N_STEPS = 4_000_000
    DEEP_STEPS = 8_000_000

    # --- Controls (identical 48 x 4M budget) ---
    ctrl_specs = [
        # 2SPARE matched plants + mismatched null
        ("2SPARE_UNIF26_S1", 0, 26, 0.0, 1, 1, 228910),
        ("2SPARE_FLAT32_S1", 0, 32, 0.5, 1, 1, 228911),
        ("2SPARE_FLAT41_S1", 0, 41, 0.8, 1, 1, 228912),
        ("2SPARE_ZIPF58_S1", 0, 58, 1.15, 1, 1, 228913),
        ("2SPARE_NULL_S3_ON_S1", 0, 26, 0.0, 1, 3, 228914),
        # 2QUEUE matched plants + mismatched null
        ("2QUEUE_UNIF26_S1", 1, 26, 0.0, 1, 1, 228920),
        ("2QUEUE_FLAT32_S1", 1, 32, 0.5, 1, 1, 228921),
        ("2QUEUE_FLAT41_S1", 1, 41, 0.8, 1, 1, 228922),
        ("2QUEUE_ZIPF58_S1", 1, 58, 1.15, 1, 1, 228923),
        ("2QUEUE_NULL_S3_ON_S1", 1, 26, 0.0, 1, 3, 228924),
    ]
    controls = []
    print("\n=== CONTROLS (48 x 4M = 192M evals each) ===", flush=True)
    for name, kind, K, alpha, S_true, S_scan, seed in ctrl_specs:
        rng = random.Random(seed)
        pts = make_zipf_pts(K, seed, alpha=alpha)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(81), K)
        bset = set(rng.sample(range(81), 40))
        enc_fn = enc_2spare if kind == 0 else enc_2queue
        rows = enc_fn(pts, d0, heads, bset, S_true)
        seqs, offs, tu, tv = pack_raw83(rows, ties)
        bits_arr = np.array([1 if i in bset else 0 for i in range(81)], dtype=np.int32)
        Et, nit, btt, Kt, sqt = eval_mle_81p2(np.array(d0, dtype=np.int32), bits_arr, seqs, offs, tu, tv, S_true, kind)
        assert nit == 0 and btt == 0
        res = run_job(seqs, offs, tu, tv, S_scan, kind, N_RESTARTS, N_STEPS, seed * 100)
        res.update({
            "name": name,
            "kind": "2SPARE" if kind == 0 else "2QUEUE",
            "K": K,
            "alpha": alpha,
            "S_true": S_true,
            "S_scan": S_scan,
            "true_E": round(float(Et), 4),
            "true_sq": int(sqt),
            "plant_key_sha256": hashlib.sha256(bytes(d0 + heads + sorted(bset))).hexdigest(),
        })
        controls.append(res)
        print(
            f"  {name:22s}: E={res['best_E']:8.2f} (true={Et:7.1f}) ill={res['best_ill']:2d} "
            f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:5d} "
            f"exact={res['n_exact_bt0']}/48 [{res['elapsed_sec']}s]",
            flush=True,
        )

    # --- Target Scan (all 5 canonical strides x 2 families = 10 orbits) ---
    t_seqs, t_offs, t_u, t_v = pack_raw83(CORP, ties)
    target_scan = {"2SPARE": [], "2QUEUE": []}
    deep_pass = {"2SPARE": [], "2QUEUE": []}

    for kind, kname in [(0, "2SPARE"), (1, "2QUEUE")]:
        print(f"\n=== TARGET SCAN: {kname} (5 canonical strides, 48 x 4M = 192M evals/stride) ===", flush=True)
        for idx, S_val in enumerate(CANON_STRIDES):
            res = run_job(t_seqs, t_offs, t_u, t_v, S_val, kind, N_RESTARTS, N_STEPS, 300000 + kind * 50000 + S_val * 97)
            res["S"] = S_val
            target_scan[kname].append(res)
            print(
                f"  {kname} S={S_val:2d}: E={res['best_E']:8.2f} ill={res['best_ill']:2d} "
                f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:5d} "
                f"min_bt(ill0)={res['min_bt_ill0']:2d} medE={res['median_E']:8.2f} [{res['elapsed_sec']}s]",
                flush=True,
            )
        # Deep 48 x 8M pass on top 2 strides + any anomaly
        ranked = sorted(target_scan[kname], key=lambda x: x["best_E"])
        deep_strides = []
        for entry in ranked[:2]:
            deep_strides.append(entry["S"])
        for entry in ranked[2:]:
            if entry["min_bt_ill0"] == 0 or entry["best_E"] < -6100.0:
                deep_strides.append(entry["S"])
        print(f"\n=== DEEP PASS: {kname} strides {deep_strides} (48 x 8M = 384M evals/stride) ===", flush=True)
        for S_val in deep_strides:
            res = run_job(t_seqs, t_offs, t_u, t_v, S_val, kind, N_RESTARTS, DEEP_STEPS, 800000 + kind * 50000 + S_val * 131)
            res["S"] = S_val
            deep_pass[kname].append(res)
            print(
                f"  DEEP {kname} S={S_val:2d}: E={res['best_E']:8.2f} ill={res['best_ill']:2d} "
                f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:5d} "
                f"min_bt(ill0)={res['min_bt_ill0']:2d} [{res['elapsed_sec']}s]",
                flush=True,
            )

    total_target_evals = (
        len(CANON_STRIDES) * 2 * N_RESTARTS * N_STEPS
        + (len(deep_pass["2SPARE"]) + len(deep_pass["2QUEUE"])) * N_RESTARTS * DEEP_STEPS
    )
    elapsed = time.time() - t_all
    out = {
        "experiment": "N2290",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "data/corpus.json raw[1, end) (1027 body cells), strictly 60 weak ties only",
        "objective": "E_MLE = 20*n_ill + 8*bt - 2*sum(c*log(c)) + 2*K (T0=45.0 -> T1=0.25)",
        "z81_coverage": f"{n_cov}/81",
        "scan_budget_per_orbit": f"{N_RESTARTS}x{N_STEPS//1_000_000}M",
        "deep_budget_per_orbit": f"{N_RESTARTS}x{DEEP_STEPS//1_000_000}M",
        "total_target_evals": total_target_evals,
        "elapsed_sec": round(elapsed, 2),
        "controls": controls,
        "target_scan": target_scan,
        "deep_pass": deep_pass,
    }
    out_path = EXP_DIR / "hold3_2spare_2queue_entropy_mle_sa_scan.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE in {elapsed:.1f}s ({total_target_evals/1e9:.3f}B target evals). Saved {out_path}", flush=True)


if __name__ == "__main__":
    main()
