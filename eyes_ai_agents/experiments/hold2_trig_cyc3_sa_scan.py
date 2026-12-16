"""
N2295: Complete 164-orbit blind joint (d0, trig[0..81]) SA scan for 82+1 hidden-card
binary-triggered moving 3-cycles / local 3-card slides (hidden-card twin of N2285):
  emit c = deck[p]; swap(deck[p], deck[82]);
  if trig[p]: (deck[p], deck[(p+D)%82], deck[(p+2D)%82]) <- (deck[(p+D)%82], deck[(p+2D)%82], deck[p]);
  rot(deck[:82], S).

Architecture (even order-3 inner permutation A_82 + hidden card no-double layer):
  - Common raw1 reset, all nine exposed panels in data/corpus.json raw[1, end)
    (1,027 body cells), strictly the 60 repeat-supported weak ties only,
    NO language/layout/class-size assumptions.
  - Guarantees lag-1 == 0, all 83 symbols, exact reversibility, perfect isomorphs,
    and even order-3 local slides (distinct from all odd 2-cycle swap families).
  - Non-degenerate 3-cycles require D not in {0, 41} (for D=41, p+2D == p mod 82).

Exact Symmetry Reduction (all 6,560 * 2^82 = 3.17e28 ciphers):
  Multiplicative unit scaling u in Z_82* (40 odd units coprime to 41) preserves arbitrary
  trigger subsets trig[0..81] and maps (D, S) -> (u*D, u*S) mod 82, collapsing all 6,560
  non-degenerate (D not in {0, 41}, S) pairs losslessly into EXACTLY 164 canonical orbits:
    - (D in 1..81 \ {41}, S = 1)  [80 orbits x 40 = 3,200 pairs]
    - (D in 1..81 \ {41}, S = 2)  [80 orbits x 40 = 3,200 pairs]
    - (1, 41), (2, 41)            [ 2 orbits x 40 =    80 pairs]
    - (1, 0),  (2, 0)             [ 2 orbits x 40 =    80 pairs]
  (100% coverage of all 6,560 pairs and exact true-key roundtrip ill=0, bt=0 asserted.)

Algorithm & Budget:
  - O(1)-rotation Numba homotopy SA (stratified initial trigger densities 0%, 16%, ..., 80%)
    minimizing E(d0, trig) = 25.0 * n_ill + 5.0 * bt + 1.5 * K - 0.022 * sq (T0 = 25.0 -> 0.25).
  - Controls (identical 24 x 1.2M = 28.8M evals each):
      6 matched triggered Zipfian plants across K = 26..58 (S=1, S=2, S=0; densities 15%..35%),
      1 100%-unconditional boundary plant, and 2 mismatched-orbit nulls.
  - Target: 24 x 1.2M = 28.8M evals/orbit across all 164 orbits (4.7232B scan evals) +
    48 x 3.0M = 144M deep pass on top 3 orbits (+ any anomaly ill=0, bt=0 or E<-1000)
    = 5.1552B+ target evals total. Every reported endpoint is independently re-evaluated.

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

SRC = Path(__file__).resolve()


def build_canonical_orbits():
    d_list = [d for d in range(1, 82) if d != 41]
    orbits = (
        [(d, 1) for d in d_list]
        + [(d, 2) for d in d_list]
        + [(1, 41), (2, 41), (1, 0), (2, 0)]
    )
    units = [u for u in range(1, 82) if math.gcd(u, 82) == 1]
    assert len(units) == 40
    covered = set()
    for d, s in orbits:
        for u in units:
            covered.add(((u * d) % 82, (u * s) % 82))
    expected = {(d, s) for d in d_list for s in range(82)}
    assert covered == expected and len(covered) == 6560 and len(orbits) == 164
    return orbits


def enc_cyc3_82(pts, deck0, heads, trig_set, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            if p in trig_set:
                q1 = (p + D_val) % 82
                q2 = (p + 2 * D_val) % 82
                d[p], d[q1], d[q2] = d[q1], d[q2], d[p]
            if S_val:
                d[:82] = d[S_val:82] + d[:S_val]
        rows[k] = r
    return rows


@njit(cache=False)
def eval_cyc3_82(d0, trig, seqs, offs, t_u, t_v, D_val, S_val):
    n_tot = seqs.shape[0]
    p_out = np.empty(n_tot, dtype=np.int32)
    cnt = np.zeros(82, dtype=np.int32)
    d = np.empty(83, dtype=np.int32)
    inv = np.empty(83, dtype=np.int32)
    n_ill = 0
    D2 = (2 * D_val) % 82
    for pi in range(offs.shape[0] - 1):
        for j in range(83):
            v = d0[j]
            d[j] = v
            inv[v] = j
        rot = 0
        for idx in range(offs[pi], offs[pi + 1]):
            c = seqs[idx]
            phys = inv[c]
            if phys == 82:
                n_ill += 1
                p_out[idx] = -1 - n_ill
            else:
                p = phys - rot
                if p < 0:
                    p += 82
                p_out[idx] = p
                cnt[p] += 1
                v82 = d[82]
                d[phys] = v82
                d[82] = c
                inv[v82] = phys
                inv[c] = 82
                if trig[p] == 1:
                    q1 = phys + D_val
                    if q1 >= 82:
                        q1 -= 82
                    q2 = phys + D2
                    if q2 >= 82:
                        q2 -= 82
                    vp = d[phys]
                    v1 = d[q1]
                    v2 = d[q2]
                    d[phys] = v1
                    d[q1] = v2
                    d[q2] = vp
                    inv[v1] = phys
                    inv[v2] = q1
                    inv[vp] = q2
            rot += S_val
            if rot >= 82:
                rot -= 82
    bt = 0
    for k in range(t_u.shape[0]):
        if p_out[t_u[k]] != p_out[t_v[k]]:
            bt += 1
    K = 0
    sq = 0
    for k in range(82):
        c = cnt[k]
        if c > 0:
            K += 1
            sq += c * c
    E = 25.0 * n_ill + 5.0 * bt + 1.5 * K - 0.022 * sq
    return E, n_ill, bt, K, sq


@njit(parallel=True, cache=False)
def sa_cyc3_82_batch(seqs, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, base_seed):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_ills = np.empty(n_restarts, dtype=np.int32)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_d0s = np.empty((n_restarts, 83), dtype=np.int32)
    best_trigs = np.empty((n_restarts, 82), dtype=np.int32)

    T0 = 25.0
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
        p_init = 0.16 * (r % 6)
        trig = np.zeros(82, dtype=np.int32)
        for i in range(82):
            if np.random.random() < p_init:
                trig[i] = 1
        E, ni, bt, K, sq = eval_cyc3_82(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
        bE = E
        bni = ni
        bbt = bt
        bK = K
        bsq = sq
        bd0 = d0.copy()
        btrig = trig.copy()

        for step in range(n_steps):
            T = T0 * np.exp(ratio * (step / float(n_steps)))
            if np.random.randint(0, 100) < 75:
                i = np.random.randint(0, 83)
                j = np.random.randint(0, 82)
                if j >= i:
                    j += 1
                t = d0[i]
                d0[i] = d0[j]
                d0[j] = t
                E2, ni2, bt2, K2, sq2 = eval_cyc3_82(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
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
                        btrig[:] = trig[:]
                else:
                    d0[j] = d0[i]
                    d0[i] = t
            else:
                i = np.random.randint(0, 82)
                trig[i] = 1 - trig[i]
                E2, ni2, bt2, K2, sq2 = eval_cyc3_82(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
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
                        btrig[:] = trig[:]
                else:
                    trig[i] = 1 - trig[i]

        best_Es[r] = bE
        best_ills[r] = bni
        best_bts[r] = bbt
        best_Ks[r] = bK
        best_sqs[r] = bsq
        best_d0s[r] = bd0
        best_trigs[r] = btrig

    return best_Es, best_ills, best_bts, best_Ks, best_sqs, best_d0s, best_trigs


def run_orbit(seqs, offs, tu, tv, D_val, S_val, n_restarts, n_steps, base_seed):
    t0 = time.time()
    Es, ills, bts, Ks, sqs, d0s, trigs = sa_cyc3_82_batch(
        seqs, offs, tu, tv, D_val, S_val, n_restarts, n_steps, base_seed
    )
    bi = int(np.argmin(Es))
    rE, rni, rbt, rK, rsq = eval_cyc3_82(d0s[bi], trigs[bi], seqs, offs, tu, tv, D_val, S_val)
    assert abs(rE - Es[bi]) < 1e-6 and rni == ills[bi] and rbt == bts[bi] and rK == Ks[bi] and rsq == sqs[bi]
    mask0 = ills == 0
    return {
        "D": D_val,
        "S": S_val,
        "best_E": round(float(Es[bi]), 4),
        "best_ill": int(ills[bi]),
        "best_bt": int(bts[bi]),
        "best_K": int(Ks[bi]),
        "best_sq": int(sqs[bi]),
        "min_bt_ill0": int(np.min(bts[mask0])) if np.any(mask0) else 999,
        "min_K": int(np.min(Ks)),
        "max_sq": int(np.max(sqs)),
        "n_exact_bt0": int(np.sum((ills == 0) & (bts == 0))),
        "median_E": round(float(np.median(Es)), 4),
        "elapsed_sec": round(time.time() - t0, 2),
        "best_key_sha256": hashlib.sha256(d0s[bi].tobytes() + trigs[bi].tobytes()).hexdigest(),
    }


def main():
    t_all = time.time()
    orbits = build_canonical_orbits()
    corpus_sha = hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest()
    script_sha = hashlib.sha256(SRC.read_bytes()).hexdigest()

    # Warmup & exact true-key roundtrip verification
    rng = random.Random(229500)
    pts0 = make_zipf_pts(41, 229500)
    d0 = rng.sample(range(83), 83)
    heads = rng.sample(range(82), 41)
    tset = set(rng.sample(range(82), 20))
    rows0 = enc_cyc3_82(pts0, d0, heads, tset, 7, 1)
    seqs0, offs0, tu0, tv0 = pack_raw83(rows0, ties)
    tarr0 = np.array([1 if i in tset else 0 for i in range(82)], dtype=np.int32)
    Et, nit, btt, Kt, sqt = eval_cyc3_82(np.array(d0, dtype=np.int32), tarr0, seqs0, offs0, tu0, tv0, 7, 1)
    assert nit == 0 and btt == 0 and Kt <= 41
    sa_cyc3_82_batch(seqs0, offs0, tu0, tv0, 7, 1, 2, 1000, 1)
    print(f"Z_82* coverage=6560/6560 ({len(orbits)} orbits) & true-key roundtrip PASS.", flush=True)

    N_RESTARTS = 24
    N_STEPS = 1_200_000
    DEEP_RESTARTS = 48
    DEEP_STEPS = 3_000_000

    # --- Controls (identical 24 x 1.2M = 28.8M evals each) ---
    ctrl_specs = [
        ("K26_D1_S1_T20", 26, 1, 1, 1, 1, 0.20, 229510),
        ("K37_D5_S2_T25", 37, 5, 2, 5, 2, 0.25, 229511),
        ("K41_D7_S1_T30", 41, 7, 1, 7, 1, 0.30, 229512),
        ("K41_D1_S0_T30", 41, 1, 0, 1, 0, 0.30, 229513),
        ("K58_D11_S1_T20", 58, 11, 1, 11, 1, 0.20, 229514),
        ("K58_D13_S2_T20", 58, 13, 2, 13, 2, 0.20, 229515),
        ("BOUNDARY_UNCOND100", 41, 7, 1, 7, 1, 1.00, 229516),
        ("NULL_WRONG_D", 41, 7, 1, 19, 1, 0.30, 229517),
        ("NULL_WRONG_S2", 41, 7, 1, 7, 2, 0.30, 229518),
    ]
    controls = []
    print("\n=== CONTROLS (24 x 1.2M = 28.8M evals each) ===", flush=True)
    for name, K, Dt, St, Ds, Ss, dens, seed in ctrl_specs:
        rng = random.Random(seed)
        pts = make_zipf_pts(K, seed)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(82), K)
        tset = set(rng.sample(range(82), int(round(82 * dens))))
        rows = enc_cyc3_82(pts, d0, heads, tset, Dt, St)
        seqs, offs, tu, tv = pack_raw83(rows, ties)
        tarr = np.array([1 if i in tset else 0 for i in range(82)], dtype=np.int32)
        Et, nit, btt, Kt, sqt = eval_cyc3_82(np.array(d0, dtype=np.int32), tarr, seqs, offs, tu, tv, Dt, St)
        assert nit == 0 and btt == 0
        res = run_orbit(seqs, offs, tu, tv, Ds, Ss, N_RESTARTS, N_STEPS, seed * 100)
        res.update({
            "name": name,
            "K": K,
            "D_true": Dt,
            "S_true": St,
            "trig_density": dens,
            "true_E": round(float(Et), 4),
            "true_sq": int(sqt),
            "plant_key_sha256": hashlib.sha256(bytes(d0 + heads + sorted(tset))).hexdigest(),
        })
        controls.append(res)
        print(
            f"  {name:20s}: E={res['best_E']:8.2f} (true={Et:7.1f}) ill={res['best_ill']:2d} "
            f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} "
            f"exact={res['n_exact_bt0']:2d}/24 [{res['elapsed_sec']}s]",
            flush=True,
        )

    # --- Target Scan (all 164 canonical orbits, 24 x 1.2M = 28.8M evals/orbit) ---
    t_seqs, t_offs, t_u, t_v = pack_raw83(CORP, ties)
    target_scan = []
    print(f"\n=== TARGET SCAN: ALL {len(orbits)} CANONICAL ORBITS (24 x 1.2M = 28.8M evals/orbit) ===", flush=True)
    for idx, (D_val, S_val) in enumerate(orbits):
        res = run_orbit(t_seqs, t_offs, t_u, t_v, D_val, S_val, N_RESTARTS, N_STEPS, 600000 + idx * 1009)
        target_scan.append(res)
        if (idx + 1) % 15 == 0 or idx == len(orbits) - 1 or res["best_E"] < -900.0 or res["min_bt_ill0"] == 0:
            print(
                f"  [{idx+1:3d}/164] (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} ill={res['best_ill']:2d} "
                f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} "
                f"min_bt0={res['min_bt_ill0']:2d} medE={res['median_E']:7.2f} [{res['elapsed_sec']}s]",
                flush=True,
            )

    # --- Deep 48 x 3M pass on top 3 orbits + any anomaly ---
    ranked = sorted(target_scan, key=lambda x: x["best_E"])
    deep_targets = [(x["D"], x["S"]) for x in ranked[:3]]
    for x in ranked[3:]:
        if (x["min_bt_ill0"] == 0 or x["best_E"] < -1000.0) and (x["D"], x["S"]) not in deep_targets:
            deep_targets.append((x["D"], x["S"]))
    deep_targets = deep_targets[:6]
    deep_pass = []
    print(f"\n=== DEEP PASS: {deep_targets} (48 x 3M = 144M evals/orbit) ===", flush=True)
    for idx, (D_val, S_val) in enumerate(deep_targets):
        res = run_orbit(t_seqs, t_offs, t_u, t_v, D_val, S_val, DEEP_RESTARTS, DEEP_STEPS, 960000 + idx * 1009)
        deep_pass.append(res)
        print(
            f"  DEEP (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} ill={res['best_ill']:2d} "
            f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} "
            f"min_bt0={res['min_bt_ill0']:2d} [{res['elapsed_sec']}s]",
            flush=True,
        )

    total_target_evals = len(orbits) * N_RESTARTS * N_STEPS + len(deep_pass) * DEEP_RESTARTS * DEEP_STEPS
    elapsed = time.time() - t_all
    all_Es = [x["best_E"] for x in target_scan]
    out = {
        "experiment": "N2295",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "data/corpus.json raw[1, end) (1027 body cells), strictly 60 weak ties only, 82+1 hidden card",
        "z82_coverage": "6560/6560 (164 canonical orbits)",
        "total_target_evals": total_target_evals,
        "elapsed_sec": round(elapsed, 2),
        "summary": {
            "min_best_E": min(all_Es),
            "median_best_E": round(float(np.median(all_Es)), 4),
            "min_bt_ill0_overall": min(x["min_bt_ill0"] for x in target_scan),
            "min_K_overall": min(x["min_K"] for x in target_scan),
            "max_sq_overall": max(x["max_sq"] for x in target_scan),
            "top5_orbits": ranked[:5],
        },
        "controls": controls,
        "target_scan": target_scan,
        "deep_pass": deep_pass,
    }
    out_path = EXP_DIR / "hold2_trig_cyc3_sa_scan.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE in {elapsed:.1f}s ({total_target_evals/1e9:.3f}B target evals). Saved {out_path}", flush=True)


if __name__ == "__main__":
    main()
