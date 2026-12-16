"""Complete 42-orbit blind joint (d0, cls3[0..82]) SA recovery scan for Raw-83 (NO hidden
card!) Signed 3-Class Moving Swaps ({-D, 0, +D} + rot(S)) across ALL
6,806 * 3^83 = 2.72e43 ciphers:
  emit c = deck[p];
  if cls3[p] == 1: swap(deck[p], deck[(p + D) % 83])
  elif cls3[p] == 2: swap(deck[p], deck[(p - D) % 83])
  rot(deck[:83], S).

Model & Exact Symmetry Reduction:
  Common raw 1 reset, all nine exposed panels in data/corpus.json, raw zero-based
  header-inclusive [1, end) (1,027 body cells), strictly the 60 repeat-supported weak
  ties only (hold2_offset.ties). NO hidden card, NO language, head-layout, class-size,
  or extra alignment assumptions.
  - Generalizes N2272 (constant +D) and N2274 (two-class {0, +D}) on raw 83-card decks
    by adding arbitrary bidirectional / signed swaps {-D, 0, +D} (including bidirectional
    guarded Naugam-83 where vowels/consonants swap in opposite directions).
  - Exact symmetry: because 83 is PRIME, swapping class 1 <-> class 2 identifies D with
    (83 - D) % 83, and unit scaling u in Z_83* (82 units!) collapses ALL 82 * 83 = 6,806
    non-trivial (D != 0, S) pairs x 3^83 class masks losslessly into just 42 canonical orbits:
      * S = 1, D = 1..41  (41 orbits -> 6,724 pairs)
      * S = 0, D = 1      ( 1 orbit  ->    82 pairs)
      Total = 42 canonical orbits covering 6,806 / 6,806 (100.00%) pairs.

Algorithm & Calibration:
  Exact O(1)-rotation Numba 83-card raw decryptor jointly optimizing d0 (83 cards) and
  cls3[0..82] in {0, 1, 2}^83 minimizing E = 5.0 * bt + 1.5 * K - 0.022 * sum(cnt[p]^2).
  Budget: 24 restarts x 1.5M steps = 36M evals/orbit across all 42 orbits (1.512B scan
  evals) + 48 x 3M = 144M deep follow-up on top 3 orbits (1.944B target evals total).
  Calibrated under identical 24 x 1.5M budget on 6 matched Zipfian plants (K=26..60,
  balanced / +/-D-only / sparse / guarded no-double layouts) and 2 mismatched nulls.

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


def enc_raw83_signed3(pts, deck0, heads, cls3, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            cl = cls3[p]
            if cl == 1:
                q = (p + D_val) % 83
                d[p], d[q] = d[q], d[p]
            elif cl == 2:
                q = (p - D_val) % 83
                d[p], d[q] = d[q], d[p]
            if S_val:
                d[:] = d[S_val:] + d[:S_val]
        rows[k] = r
    return rows


def verify_orbit_coverage():
    orbits = [(D, 1) for D in range(1, 42)] + [(1, 0)]
    assert len(orbits) == 42
    covered = set()
    for D0, S0 in orbits:
        for u in range(1, 83):
            Ds = (u * D0) % 83
            Ss = (u * S0) % 83
            covered.add((Ds, Ss))
            covered.add(((83 - Ds) % 83, Ss))
    all_pairs = {(D, S) for D in range(1, 83) for S in range(83)}
    assert covered == all_pairs, f"Coverage mismatch: {len(covered)} vs {len(all_pairs)}"
    return orbits


@njit
def eval_raw83_signed3(d0, cls3, seqs, offs, t_u, t_v, D_val, S_val):
    n_p = len(offs) - 1
    tot = len(seqs)
    p_out = np.empty(tot, dtype=np.int32)
    cnt = np.zeros(83, dtype=np.int32)
    deck = np.empty(83, dtype=np.int32)
    pos = np.empty(83, dtype=np.int32)
    Dm = 83 - D_val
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
            cl = cls3[p]
            if cl != 0:
                q_idx = idx + (D_val if cl == 1 else Dm)
                if q_idx >= 83:
                    q_idx -= 83
                cq = deck[q_idx]
                deck[idx] = cq
                deck[q_idx] = c
                pos[cq] = idx
                pos[c] = q_idx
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
def sa_raw83_signed3(seqs, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed0):
    bEs = np.full(n_restarts, 1e18, dtype=np.float64)
    bBs = np.zeros(n_restarts, dtype=np.int32)
    bKs = np.zeros(n_restarts, dtype=np.int32)
    bSs = np.zeros(n_restarts, dtype=np.int32)
    bDecks = np.empty((n_restarts, 83), dtype=np.int32)
    bClss = np.empty((n_restarts, 83), dtype=np.int8)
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
        cls3 = np.zeros(83, dtype=np.int8)
        mode = r % 4
        for i in range(83):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            if mode == 0:
                cls3[i] = 0
            elif mode == 1:
                cls3[i] = np.int8(st % np.uint64(3))
            elif mode == 2:
                cls3[i] = 1 if (st % np.uint64(2)) == 0 else 2
            else:
                u = np.int64(st % np.uint64(100))
                cls3[i] = 0 if u < 60 else (1 if u < 80 else 2)
        cur_E, cur_b, cur_K, cur_s = eval_raw83_signed3(d0, cls3, seqs, offs, t_u, t_v, D_val, S_val)
        bE, bB, bK, bS = cur_E, cur_b, cur_K, cur_s
        bd = d0.copy()
        bc = cls3.copy()
        T0, T1 = 35.0, 0.20
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        d_tmp = np.empty(83, dtype=np.int32)
        c_tmp = np.empty(83, dtype=np.int8)
        for _ in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = np.int64(st % np.uint64(24))
            if mv < 14:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                a = np.int64(st % np.uint64(83))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                if mv < 4:
                    b = (a + D_val) % 83
                else:
                    b = np.int64(st % np.uint64(82))
                    if b >= a:
                        b += 1
                tmp = d0[a]
                d0[a] = d0[b]
                d0[b] = tmp
                nE, nb, nK, ns = eval_raw83_signed3(d0, cls3, seqs, offs, t_u, t_v, D_val, S_val)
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
                            bc[q] = cls3[q]
                else:
                    tmp = d0[a]
                    d0[a] = d0[b]
                    d0[b] = tmp
            elif mv < 23:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                p = np.int64(st % np.uint64(83))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                old_c = cls3[p]
                cls3[p] = np.int8((old_c + 1 + np.int64(st % np.uint64(2))) % 3)
                nE, nb, nK, ns = eval_raw83_signed3(d0, cls3, seqs, offs, t_u, t_v, D_val, S_val)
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
                            bc[q] = cls3[q]
                else:
                    cls3[p] = old_c
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                sh = np.int64(1 + st % np.uint64(82))
                for i in range(83):
                    d_tmp[i] = d0[(i + sh) % 83]
                    c_tmp[i] = cls3[(i + sh) % 83]
                nE, nb, nK, ns = eval_raw83_signed3(d_tmp, c_tmp, seqs, offs, t_u, t_v, D_val, S_val)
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
                        cls3[i] = c_tmp[i]
                    cur_E, cur_b, cur_K, cur_s = nE, nb, nK, ns
                    if nE < bE:
                        bE, bB, bK, bS = nE, nb, nK, ns
                        for q in range(83):
                            bd[q] = d0[q]
                            bc[q] = cls3[q]
            temp *= ratio
        bEs[r], bBs[r], bKs[r], bSs[r] = bE, bB, bK, bS
        for q in range(83):
            bDecks[r, q] = bd[q]
            bClss[r, q] = bc[q]
    return bEs, bBs, bKs, bSs, bDecks, bClss


def summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, seqs, offs, t_u, t_v, D_val, S_val):
    bi = int(np.argmin(bE))
    vE, vB, vK, vS = eval_raw83_signed3(bDecks[bi], bClss[bi], seqs, offs, t_u, t_v, D_val, S_val)
    assert abs(float(vE) - float(bE[bi])) < 1e-6
    assert int(vB) == int(bB[bi]) and int(vK) == int(bK[bi]) and int(vS) == int(bS[bi])
    c_hist = [int(np.sum(bClss[bi] == c)) for c in (0, 1, 2)]
    return {
        "best_E": round(float(bE[bi]), 3),
        "best_bt": int(bB[bi]),
        "best_K": int(bK[bi]),
        "best_sq": int(bS[bi]),
        "min_bt": int(np.min(bB)),
        "min_K": int(np.min(bK)),
        "max_sq": int(np.max(bS)),
        "n_bt0": int(np.sum(bB == 0)),
        "best_cls_counts": c_hist,
    }


def main():
    t_start = time.time()
    orbits = verify_orbit_coverage()
    print(f"[INIT] Verified 42 canonical orbits cover 100.00% of all 6,806 non-trivial raw-83 (D, S) pairs.")

    # Roundtrip check on exact true key!
    rng0 = random.Random(228100)
    pts0 = make_zipf_pts(41, 228100)
    d0_chk = rng0.sample(range(83), 83)
    heads_chk = rng0.sample(range(83), 41)
    cls_chk = [rng0.randrange(3) for _ in range(83)]
    syn_chk = enc_raw83_signed3(pts0, d0_chk, heads_chk, cls_chk, 17, 1)
    seqs_c, offs_c, ta_c, tb_c = pack_raw83(syn_chk, ties)
    Ec, btc, Kc, sqc = eval_raw83_signed3(np.array(d0_chk, dtype=np.int32), np.array(cls_chk, dtype=np.int8),
                                          seqs_c, offs_c, ta_c, tb_c, 17, 1)
    print(f"[ROUNDTRIP] True key eval: E={Ec:.2f} bt={btc} K={Kc} sq={sqc}")
    assert btc == 0

    # 1. Calibrated Controls (6 matched Zipfian plants + 2 mismatched nulls, identical 24x1.5M budget)
    ctrl_specs = [
        ("PLANT_K26_D17_S1_BAL",    26, 17, 1, 17, 1, "balanced"),
        ("PLANT_K41_D17_S1_BAL",    41, 17, 1, 17, 1, "balanced"),
        ("PLANT_K41_D23_S1_PM",     41, 23, 1, 23, 1, "pm_only"),
        ("PLANT_K41_D9_S1_SPARSE",  41,  9, 1,  9, 1, "sparse"),
        ("PLANT_K58_D11_S1_BAL",    58, 11, 1, 11, 1, "balanced"),
        ("PLANT_K60_D31_S1_BAL",    60, 31, 1, 31, 1, "balanced"),
        ("NULL_WRONG_D",            41, 17, 1, 29, 1, "balanced"),
        ("NULL_WRONG_S0",           41, 17, 1,  1, 0, "balanced"),
    ]
    controls = []
    for idx, (name, K, Dt, St, De, Se, ctype) in enumerate(ctrl_specs):
        rng = random.Random(228110 + idx)
        pts = make_zipf_pts(K, 228110 + idx)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(83), K)
        if ctype == "pm_only":
            cls3 = [1 if rng.random() < 0.5 else 2 for _ in range(83)]
        elif ctype == "sparse":
            cls3 = [0 if rng.random() < 0.7 else (1 if rng.random() < 0.5 else 2) for _ in range(83)]
        else:
            cls3 = [rng.randrange(3) for _ in range(83)]
        syn = enc_raw83_signed3(pts, d0, heads, cls3, Dt, St)
        seqs, offs, ta, tb = pack_raw83(syn, ties)
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bClss = sa_raw83_signed3(seqs, offs, ta, tb, De, Se, 24, 1500000, 1000000 + idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, seqs, offs, ta, tb, De, Se)
        res.update({
            "name": name, "K_true": K, "D_true": Dt, "S_true": St, "D_eval": De, "S_eval": Se,
            "class_profile": ctype, "elapsed_sec": round(time.time() - t0, 2),
        })
        controls.append(res)
        print(f"[CTRL] {name:24s}: E={res['best_E']:8.2f} bt={res['best_bt']:2d} K={res['best_K']:2d} "
              f"sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/24 ({res['elapsed_sec']:.1f}s)")

    # 2. Complete 42-Orbit Target Scan (24 x 1.5M = 36M evals/orbit -> 1.512B scan evals)
    seqs, offs, ta, tb = pack_raw83(CORP, ties)
    orbit_results = []
    for o_idx, (D_val, S_val) in enumerate(orbits):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bClss = sa_raw83_signed3(seqs, offs, ta, tb, D_val, S_val, 24, 1500000, 2000000 + o_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, seqs, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        orbit_results.append(res)
        if (o_idx + 1) % 7 == 0 or res["best_E"] < -950.0 or res["min_bt"] == 0:
            print(f"[SCAN {o_idx+1:2d}/42] (D={D_val:2d}, S={S_val}): E={res['best_E']:8.2f} "
                  f"bt={res['best_bt']:2d} min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    # 3. Deep 48 x 3M follow-up on top 3 orbits (+ any anomaly E < -1050 or min_bt == 0)
    ranked = sorted(orbit_results, key=lambda x: x["best_E"])
    deep_targets = [(r["D"], r["S"]) for r in ranked[:3]]
    for r in orbit_results:
        if (r["best_E"] < -1050.0 or r["min_bt"] == 0) and (r["D"], r["S"]) not in deep_targets:
            deep_targets.append((r["D"], r["S"]))
    deep_results = []
    for d_idx, (D_val, S_val) in enumerate(deep_targets):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bClss = sa_raw83_signed3(seqs, offs, ta, tb, D_val, S_val, 48, 3000000, 9000000 + d_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, seqs, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        deep_results.append(res)
        print(f"[DEEP] (D={D_val:2d}, S={S_val}): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
              f"min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    all_E = [r["best_E"] for r in orbit_results]
    out = {
        "experiment": "N2281_deck83_signed3_offset_sa_scan",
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
    json_path = EXP_DIR / "deck83_signed3_offset_sa_scan.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
