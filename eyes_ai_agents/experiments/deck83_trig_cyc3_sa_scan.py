"""Complete 83-orbit blind joint (d0, trig[0..82]) SA recovery scan for Raw-83 (NO hidden
card!) Triggered Moving 3-Cycles / Local 3-Card Slides (even order-3 permutations in A_83)
across ALL 6,806 * 2^83 = 6.58e28 ciphers:
  emit c = deck[p];
  if trig[p]:
      deck[p], deck[(p + D) % 83], deck[(p + 2*D) % 83] =
          deck[(p + D) % 83], deck[(p + 2*D) % 83], deck[p]
  rot(deck[:83], S).

Model & Exact Symmetry Reduction:
  Common raw 1 reset, all nine exposed panels in data/corpus.json, raw zero-based
  header-inclusive [1, end) (1,027 body cells), strictly the 60 repeat-supported weak
  ties only (hold2_offset.ties). NO hidden card, NO language, head-layout, class-size,
  or extra alignment assumptions.
  - First order-3 even-permutation (A_83) local-slide / mini-Chaocipher family tested
    under the weak policy (all prior moving-swap scans used order-2 transpositions).
  - For D = 1, shifts the 3-card local window (p, p+1, p+2) left by 1; for D = 82 = -1,
    shifts (p, p-1, p-2) right by 1; generalizes to every nonzero step D in 1..82.
  - Exact symmetry: because 83 is PRIME, unit scaling u in Z_83* (82 units) collapses
    ALL 82 * 83 = 6,806 non-trivial (D != 0, S) pairs x 2^83 triggers losslessly into
    exactly 83 canonical orbits:
      * S = 1, D = 1..82  (82 orbits -> 6,724 pairs, covering both +D and -D slides)
      * S = 0, D = 1      ( 1 orbit  ->    82 pairs)
      Total = 83 canonical orbits covering 6,806 / 6,806 (100.00%) pairs.

Algorithm & Calibration:
  Exact O(1)-rotation Numba raw-83 decryptor jointly optimizing d0 (83 cards) and
  trig[0..82] in {0, 1}^83 with homotopy stratified trigger init (0%, 16%, ..., 80%)
  minimizing E = 5.0 * bt + 1.5 * K - 0.022 * sum(cnt[p]^2).
  Budget: 24 restarts x 1.5M steps = 36M evals/orbit across all 83 orbits (2.988B scan
  evals) + 48 x 3M = 144M deep follow-up on top 3 orbits (3.420B target evals total).
  Calibrated under identical 24 x 1.5M budget on 6 matched Zipfian plants (K=26..60,
  trigger densities 15%..50%), 1 explicit 100%-unconditional boundary control, and
  2 mismatched nulls.

Scope note (AGENTS.md):
  Calibrated heuristic recovery scan, NOT a formal deductive exclusion.
"""
import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit, prange

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C as CORPUS_FILE, D as CORP, ties
from hold2_offset_sa_scan import PNAMES
from hold2_single_trig_offset_sa_scan import make_zipf_pts
from deck83_offset_sa_scan import pack_raw83

SRC = Path(__file__).resolve()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def enc_raw83_cyc3(pts, deck0, heads, trig, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            if trig[p]:
                q1 = (p + D_val) % 83
                q2 = (p + 2 * D_val) % 83
                d[p], d[q1], d[q2] = d[q1], d[q2], d[p]
            if S_val:
                d[:] = d[S_val:] + d[:S_val]
        rows[k] = r
    return rows


def verify_orbit_coverage():
    orbits = [(D, 1) for D in range(1, 83)] + [(1, 0)]
    assert len(orbits) == 83
    covered = set()
    for D0, S0 in orbits:
        for u in range(1, 83):
            covered.add(((u * D0) % 83, (u * S0) % 83))
    all_pairs = {(D, S) for D in range(1, 83) for S in range(83)}
    assert covered == all_pairs, f"Coverage mismatch: {len(covered)} vs {len(all_pairs)}"
    return orbits


@njit
def eval_raw83_cyc3(d0, trig, seqs, offs, t_u, t_v, D_val, S_val):
    n_p = len(offs) - 1
    tot = len(seqs)
    p_out = np.empty(tot, dtype=np.int32)
    cnt = np.zeros(83, dtype=np.int32)
    deck = np.empty(83, dtype=np.int32)
    pos = np.empty(83, dtype=np.int32)
    D2 = (2 * D_val) % 83
    for pi in range(n_p):
        for j in range(83):
            c = d0[j]
            deck[j] = c
            pos[c] = j
        rot = 0
        for idx_s in range(offs[pi], offs[pi + 1]):
            c = seqs[idx_s]
            idx = pos[c]
            p = idx - rot
            if p < 0:
                p += 83
            p_out[idx_s] = p
            cnt[p] += 1
            if trig[p]:
                i1 = idx + D_val
                if i1 >= 83:
                    i1 -= 83
                i2 = idx + D2
                if i2 >= 83:
                    i2 -= 83
                c1 = deck[i1]
                c2 = deck[i2]
                deck[idx] = c1
                deck[i1] = c2
                deck[i2] = c
                pos[c1] = idx
                pos[c2] = i1
                pos[c] = i2
            rot += S_val
            if rot >= 83:
                rot -= 83
    bt = 0
    for k in range(len(t_u)):
        if p_out[t_u[k]] != p_out[t_v[k]]:
            bt += 1
    K = 0
    sq = 0
    for p in range(83):
        v = cnt[p]
        if v > 0:
            K += 1
            sq += v * v
    return 5.0 * bt + 1.5 * K - 0.022 * sq, bt, K, sq


@njit(parallel=True)
def sa_raw83_cyc3(seqs, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed0):
    bEs = np.full(n_restarts, 1e18, dtype=np.float64)
    bBs = np.zeros(n_restarts, dtype=np.int32)
    bKs = np.zeros(n_restarts, dtype=np.int32)
    bSs = np.zeros(n_restarts, dtype=np.int32)
    bDecks = np.empty((n_restarts, 83), dtype=np.int32)
    bTrigs = np.empty((n_restarts, 83), dtype=np.int8)
    for r in prange(n_restarts):
        st = np.uint64(seed0 + r * 1000003 + 1234567)
        d0 = np.arange(83, dtype=np.int32)
        for i in range(82, 0, -1):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            j = np.int64(st % np.uint64(i + 1))
            tmp = d0[i]
            d0[i] = d0[j]
            d0[j] = tmp
        trig = np.zeros(83, dtype=np.int8)
        thresh = (r % 6) * 16
        for i in range(83):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            trig[i] = 1 if np.int64(st % np.uint64(100)) < thresh else 0
        cur_E, cur_b, cur_K, cur_s = eval_raw83_cyc3(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
        bE, bB, bK, bS = cur_E, cur_b, cur_K, cur_s
        bd = d0.copy()
        bt_arr = trig.copy()
        T0, T1 = 35.0, 0.20
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        d_tmp = np.empty(83, dtype=np.int32)
        t_tmp = np.empty(83, dtype=np.int8)
        for _ in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = np.int64(st % np.uint64(24))
            if mv < 7:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                p = np.int64(st % np.uint64(83))
                trig[p] = 1 - trig[p]
                nE, nb, nK, ns = eval_raw83_cyc3(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
                dE = nE - cur_E
                acc = dE <= 0.0
                if not acc:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    acc = (np.float64(st & np.uint64(0xFFFFFFFF)) / 4294967296.0) < np.exp(-dE / temp)
                if acc:
                    cur_E, cur_b, cur_K, cur_s = nE, nb, nK, ns
                    if nE < bE:
                        bE, bB, bK, bS = nE, nb, nK, ns
                        for q in range(83):
                            bd[q] = d0[q]
                            bt_arr[q] = trig[q]
                else:
                    trig[p] = 1 - trig[p]
            elif mv == 23:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                sh = np.int64(1 + st % np.uint64(82))
                for i in range(83):
                    d_tmp[i] = d0[(i + sh) % 83]
                    t_tmp[i] = trig[(i + sh) % 83]
                nE, nb, nK, ns = eval_raw83_cyc3(d_tmp, t_tmp, seqs, offs, t_u, t_v, D_val, S_val)
                dE = nE - cur_E
                acc = dE <= 0.0
                if not acc:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    acc = (np.float64(st & np.uint64(0xFFFFFFFF)) / 4294967296.0) < np.exp(-dE / temp)
                if acc:
                    for i in range(83):
                        d0[i] = d_tmp[i]
                        trig[i] = t_tmp[i]
                    cur_E, cur_b, cur_K, cur_s = nE, nb, nK, ns
                    if nE < bE:
                        bE, bB, bK, bS = nE, nb, nK, ns
                        for q in range(83):
                            bd[q] = d0[q]
                            bt_arr[q] = trig[q]
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                a = np.int64(st % np.uint64(83))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                if mv < 12:
                    b = (a + D_val) % 83
                else:
                    b = np.int64(st % np.uint64(82))
                    if b >= a:
                        b += 1
                tmp = d0[a]
                d0[a] = d0[b]
                d0[b] = tmp
                nE, nb, nK, ns = eval_raw83_cyc3(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
                dE = nE - cur_E
                acc = dE <= 0.0
                if not acc:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    acc = (np.float64(st & np.uint64(0xFFFFFFFF)) / 4294967296.0) < np.exp(-dE / temp)
                if acc:
                    cur_E, cur_b, cur_K, cur_s = nE, nb, nK, ns
                    if nE < bE:
                        bE, bB, bK, bS = nE, nb, nK, ns
                        for q in range(83):
                            bd[q] = d0[q]
                            bt_arr[q] = trig[q]
                else:
                    tmp = d0[a]
                    d0[a] = d0[b]
                    d0[b] = tmp
            temp *= ratio
        bEs[r], bBs[r], bKs[r], bSs[r] = bE, bB, bK, bS
        for q in range(83):
            bDecks[r, q] = bd[q]
            bTrigs[r, q] = bt_arr[q]
    return bEs, bBs, bKs, bSs, bDecks, bTrigs


def summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, seqs, offs, t_u, t_v, D_val, S_val):
    bi = int(np.argmin(bE))
    vE, vB, vK, vS = eval_raw83_cyc3(bDecks[bi], bTrigs[bi], seqs, offs, t_u, t_v, D_val, S_val)
    assert abs(float(vE) - float(bE[bi])) < 1e-6
    assert int(vB) == int(bB[bi]) and int(vK) == int(bK[bi]) and int(vS) == int(bS[bi])
    return {
        "best_E": round(float(bE[bi]), 3),
        "best_bt": int(bB[bi]),
        "best_K": int(bK[bi]),
        "best_sq": int(bS[bi]),
        "min_bt": int(np.min(bB)),
        "min_K": int(np.min(bK)),
        "max_sq": int(np.max(bS)),
        "n_bt0": int(np.sum(bB == 0)),
        "best_n_trig": int(np.sum(bTrigs[bi])),
    }


def main():
    t_start = time.time()
    orbits = verify_orbit_coverage()
    print(f"[INIT] Verified 83 canonical orbits cover 100.00% of all 6,806 non-trivial raw-83 (D, S) pairs.")

    # Exact true-key roundtrip check
    rng0 = random.Random(228500)
    pts0 = make_zipf_pts(41, 228500)
    d0_c = rng0.sample(range(83), 83)
    h_c = rng0.sample(range(83), 41)
    tr_c = [1 if rng0.random() < 0.3 else 0 for _ in range(83)]
    syn_c = enc_raw83_cyc3(pts0, d0_c, h_c, tr_c, 1, 1)
    seqs_c, offs_c, ta_c, tb_c = pack_raw83(syn_c, ties)
    Ec, btc, Kc, sqc = eval_raw83_cyc3(np.array(d0_c, dtype=np.int32), np.array(tr_c, dtype=np.int8),
                                       seqs_c, offs_c, ta_c, tb_c, 1, 1)
    print(f"[ROUNDTRIP] True key eval: E={Ec:.2f} bt={btc} K={Kc} sq={sqc}")
    assert btc == 0

    # 1. Calibrated Controls (identical 24 x 1.5M budget)
    ctrl_specs = [
        ("PLANT_K26_D1_S1_30PCT",   26,  1, 1,  1, 1, 0.30),
        ("PLANT_K41_D1_S1_30PCT",   41,  1, 1,  1, 1, 0.30),
        ("PLANT_K41_D5_S1_50PCT",   41,  5, 1,  5, 1, 0.50),
        ("PLANT_K41_D82_S1_25PCT",  41, 82, 1, 82, 1, 0.25),
        ("PLANT_K58_D7_S1_20PCT",   58,  7, 1,  7, 1, 0.20),
        ("PLANT_K60_D17_S1_15PCT",  60, 17, 1, 17, 1, 0.15),
        ("BOUNDARY_K41_D1_S1_100P", 41,  1, 1,  1, 1, 1.00),
        ("NULL_WRONG_D",            41,  5, 1, 29, 1, 0.30),
        ("NULL_WRONG_S0",           41,  5, 1,  1, 0, 0.30),
    ]
    controls = []
    for idx, (name, K, Dt, St, De, Se, p_tr) in enumerate(ctrl_specs):
        rng = random.Random(228510 + idx)
        pts = make_zipf_pts(K, 228510 + idx)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(83), K)
        trig = [1 if rng.random() < p_tr else 0 for _ in range(83)]
        syn = enc_raw83_cyc3(pts, d0, heads, trig, Dt, St)
        seqs, offs, ta, tb = pack_raw83(syn, ties)
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_raw83_cyc3(seqs, offs, ta, tb, De, Se, 24, 1500000, 1000000 + idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, seqs, offs, ta, tb, De, Se)
        res.update({
            "name": name, "K_true": K, "D_true": Dt, "S_true": St, "D_eval": De, "S_eval": Se,
            "p_trig": p_tr, "elapsed_sec": round(time.time() - t0, 2),
        })
        controls.append(res)
        print(f"[CTRL] {name:24s}: E={res['best_E']:8.2f} bt={res['best_bt']:2d} K={res['best_K']:2d} "
              f"sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/24 ({res['elapsed_sec']:.1f}s)")

    # 2. Complete 83-Orbit Target Scan (24 x 1.5M = 36M evals/orbit -> 2.988B scan evals)
    seqs, offs, ta, tb = pack_raw83(CORP, ties)
    orbit_results = []
    for o_idx, (D_val, S_val) in enumerate(orbits):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_raw83_cyc3(seqs, offs, ta, tb, D_val, S_val, 24, 1500000, 2000000 + o_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, seqs, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        orbit_results.append(res)
        if (o_idx + 1) % 12 == 0 or o_idx == 82 or res["best_E"] < -900.0 or res["min_bt"] == 0:
            print(f"[SCAN {o_idx+1:2d}/83] (D={D_val:2d}, S={S_val}): E={res['best_E']:8.2f} "
                  f"bt={res['best_bt']:2d} min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    # 3. Deep 48 x 3M follow-up on top 3 orbits (+ any anomaly E < -950 or min_bt == 0)
    ranked = sorted(orbit_results, key=lambda x: x["best_E"])
    deep_targets = [(r["D"], r["S"]) for r in ranked[:3]]
    for r in orbit_results:
        if (r["best_E"] < -950.0 or r["min_bt"] == 0) and (r["D"], r["S"]) not in deep_targets:
            deep_targets.append((r["D"], r["S"]))
    deep_results = []
    for d_idx, (D_val, S_val) in enumerate(deep_targets):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_raw83_cyc3(seqs, offs, ta, tb, D_val, S_val, 48, 3000000, 9000000 + d_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, seqs, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        deep_results.append(res)
        print(f"[DEEP] (D={D_val:2d}, S={S_val}): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
              f"min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    all_E = [r["best_E"] for r in orbit_results]
    out = {
        "experiment": "N2285_deck83_trig_cyc3_sa_scan",
        "corpus_file": str(CORPUS_FILE),
        "corpus_sha256": sha256_file(CORPUS_FILE),
        "script_file": str(SRC),
        "script_sha256": sha256_file(SRC),
        "n_weak_ties": len(ties),
        "n_canonical_orbits": len(orbits),
        "total_pairs_covered": 6806,
        "budget_per_orbit": "24 x 1.5M = 36M evals",
        "deep_budget": "48 x 3M = 144M evals",
        "total_target_evals": len(orbits) * 24 * 1500000 + len(deep_results) * 48 * 3000000,
        "elapsed_sec": round(time.time() - t_start, 2),
        "controls": controls,
        "target_summary": {
            "min_best_E": min(all_E),
            "median_best_E": round(float(np.median(all_E)), 3),
            "max_best_E": max(all_E),
            "min_bt_across_orbits": min(r["min_bt"] for r in orbit_results),
            "min_K_across_orbits": min(r["min_K"] for r in orbit_results),
            "max_sq_across_orbits": max(r["max_sq"] for r in orbit_results),
            "top5_orbits": ranked[:5],
        },
        "deep_results": deep_results,
        "orbit_results": orbit_results,
    }
    json_path = EXP_DIR / "deck83_trig_cyc3_sa_scan.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
