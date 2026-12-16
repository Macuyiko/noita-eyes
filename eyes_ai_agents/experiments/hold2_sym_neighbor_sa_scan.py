"""Complete 84-orbit blind joint (d1, trig[0..81]) SA recovery scan for 82+1 Triggered
Symmetric-Neighbor Swaps (User #16 #4's "Exchange symmetric neighbours") across ALL
6,560 * 2^82 = 3.17e28 ciphers:
  emit c = deck[p]; swap(deck[p], deck[82]);
  if trig[p]: swap(deck[(p - D) % 82], deck[(p + D) % 82]);
  rot(deck[:82], S).

Model & Exact Symmetry Reduction:
  Common raw 1 reset, all nine exposed panels in data/corpus.json, raw zero-based
  header-inclusive [1, end) (1,027 body cells; 1,018 peeled tokens raw[2, end)),
  strictly the 60 repeat-supported weak ties only (hold2_offset.ties).
  NO language, head-layout, class-size, or extra alignment assumptions.
  - Unlike moving swaps swap(p, p+D) (N2263/N2268/N2269/N2278), symmetric-neighbor
    swap leaves the newly inserted hidden card at slot p untouched and exchanges its
    two symmetric neighbors (p - D) and (p + D) around p.
  - D in {0, 41} is a no-op (p - 41 == p + 41 mod 82; excluded by N2260/N2271).
  - Exact symmetry: D and (82 - D) are identical, and odd unit scaling u in Z_82*
    (40 units) collapses ALL 80 * 82 = 6,560 non-trivial (D, S) pairs x 2^82 triggers
    losslessly into exactly 84 canonical orbits:
      * S = 1,  D = 1..40  (40 orbits -> 3,200 pairs)
      * S = 2,  D = 1..40  (40 orbits -> 3,200 pairs)
      * S = 41, D in {1, 2} (2 orbits ->    80 pairs)
      * S = 0,  D in {1, 2} (2 orbits ->    80 pairs)
      Total = 84 canonical orbits covering 6,560 / 6,560 (100.00%) pairs.

Algorithm & Calibration:
  Exact O(1)-rotation Numba 82-token decryptor jointly optimizing d1 (82 tokens) and
  trig[0..81] in {0, 1}^82 minimizing E = 5.0 * bt + 1.5 * K - 0.022 * sum(cnt[p]^2)
  with homotopy stratified trigger initialization (0%, 16%, 32%, 48%, 64%, 80%).
  Budget: 24 restarts x 1.5M steps = 36M evals/orbit across all 84 orbits (3.024B scan
  evals) + 48 x 3M = 144M deep follow-up on top 3 orbits (3.456B target evals total).
  Calibrated under identical 24 x 1.5M budget on 6 matched Zipfian plants (K=30..60,
  trigger densities 15%..50%), 1 explicit 100%-unconditional boundary control, and
  2 mismatched nulls.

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
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C as CORPUS_FILE, D as CORP, ties
from hold2_offset_sa_scan import PNAMES
from hold2_single_trig_offset_sa_scan import make_zipf_pts
from hold2_sched import trace

SRC = Path(__file__).resolve()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack_tokens(T, tie_list):
    used = sorted(set(T.values()))
    assert len(used) <= 82
    tmap = {c: i for i, c in enumerate(used)}
    seqs = []
    offs = [0]
    pos_map = {}
    for k in PNAMES:
        for i in range(2, len(CORP[k])):
            pos_map[(k, i)] = len(seqs)
            seqs.append(tmap[T[(k, i)]])
        offs.append(len(seqs))
    return (
        np.array(seqs, dtype=np.int32),
        np.array(offs, dtype=np.int32),
        np.array([pos_map[a] for a, b in tie_list], dtype=np.int32),
        np.array([pos_map[b] for a, b in tie_list], dtype=np.int32),
        tmap,
    )


def enc_sym_neighbor(pts, deck0, heads, trig, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            if trig[p]:
                a = (p - D_val) % 82
                b = (p + D_val) % 82
                d[a], d[b] = d[b], d[a]
            if S_val:
                d[:82] = d[S_val:82] + d[:S_val]
        rows[k] = r
    return rows


def verify_orbit_coverage():
    units = [u for u in range(1, 82) if math.gcd(u, 82) == 1]
    assert len(units) == 40
    orbits = (
        [(D, 1) for D in range(1, 41)]
        + [(D, 2) for D in range(1, 41)]
        + [(1, 41), (2, 41), (1, 0), (2, 0)]
    )
    assert len(orbits) == 84
    covered = set()
    for D0, S0 in orbits:
        for u in units:
            Ds = (u * D0) % 82
            Ss = (u * S0) % 82
            covered.add((Ds, Ss))
            covered.add(((82 - Ds) % 82, Ss))
    all_pairs = {(D, S) for D in range(1, 82) if D != 41 for S in range(82)}
    assert covered == all_pairs, f"Coverage mismatch: {len(covered)} vs {len(all_pairs)}"
    return orbits


@njit
def eval_sym_neighbor(d1, trig, toks, offs, t_u, t_v, D_val, S_val):
    n_p = len(offs) - 1
    tot = len(toks)
    p_out = np.empty(tot, dtype=np.int32)
    cnt = np.zeros(82, dtype=np.int32)
    deck = np.empty(82, dtype=np.int32)
    pos = np.empty(82, dtype=np.int32)
    Dm = 82 - D_val
    for pi in range(n_p):
        for j in range(82):
            c = d1[j]
            deck[j] = c
            pos[c] = j
        rot = 0
        for idx_s in range(offs[pi], offs[pi + 1]):
            c = toks[idx_s]
            idx = pos[c]
            p = idx - rot
            if p < 0:
                p += 82
            p_out[idx_s] = p
            cnt[p] += 1
            if trig[p]:
                ia = idx + Dm
                if ia >= 82:
                    ia -= 82
                ib = idx + D_val
                if ib >= 82:
                    ib -= 82
                ca = deck[ia]
                cb = deck[ib]
                deck[ia] = cb
                deck[ib] = ca
                pos[cb] = ia
                pos[ca] = ib
            rot += S_val
            if rot >= 82:
                rot -= 82
    bt = 0
    for k in range(len(t_u)):
        if p_out[t_u[k]] != p_out[t_v[k]]:
            bt += 1
    K = 0
    sq = 0
    for p in range(82):
        v = cnt[p]
        if v > 0:
            K += 1
            sq += v * v
    return 5.0 * bt + 1.5 * K - 0.022 * sq, bt, K, sq


@njit(parallel=True)
def sa_sym_neighbor(toks, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed0):
    bEs = np.full(n_restarts, 1e18, dtype=np.float64)
    bBs = np.zeros(n_restarts, dtype=np.int32)
    bKs = np.zeros(n_restarts, dtype=np.int32)
    bSs = np.zeros(n_restarts, dtype=np.int32)
    bDecks = np.empty((n_restarts, 82), dtype=np.int32)
    bTrigs = np.empty((n_restarts, 82), dtype=np.int8)
    D2 = (2 * D_val) % 82
    for r in prange(n_restarts):
        st = np.uint64(seed0 + r * 1000003 + 1234567)
        d1 = np.arange(82, dtype=np.int32)
        for i in range(81, 0, -1):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            j = np.int64(st % np.uint64(i + 1))
            tmp = d1[i]
            d1[i] = d1[j]
            d1[j] = tmp
        trig = np.zeros(82, dtype=np.int8)
        thresh = (r % 6) * 16
        for i in range(82):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            trig[i] = 1 if np.int64(st % np.uint64(100)) < thresh else 0
        cur_E, cur_b, cur_K, cur_s = eval_sym_neighbor(d1, trig, toks, offs, t_u, t_v, D_val, S_val)
        bE, bB, bK, bS = cur_E, cur_b, cur_K, cur_s
        bd = d1.copy()
        bt_arr = trig.copy()
        T0, T1 = 35.0, 0.20
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        d_tmp = np.empty(82, dtype=np.int32)
        t_tmp = np.empty(82, dtype=np.int8)
        for _ in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = np.int64(st % np.uint64(24))
            if mv < 7:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                p = np.int64(st % np.uint64(82))
                trig[p] = 1 - trig[p]
                nE, nb, nK, ns = eval_sym_neighbor(d1, trig, toks, offs, t_u, t_v, D_val, S_val)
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
                        for q in range(82):
                            bd[q] = d1[q]
                            bt_arr[q] = trig[q]
                else:
                    trig[p] = 1 - trig[p]
            elif mv == 23:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                sh = np.int64(1 + st % np.uint64(81))
                for i in range(82):
                    d_tmp[i] = d1[(i + sh) % 82]
                    t_tmp[i] = trig[(i + sh) % 82]
                nE, nb, nK, ns = eval_sym_neighbor(d_tmp, t_tmp, toks, offs, t_u, t_v, D_val, S_val)
                dE = nE - cur_E
                acc = dE <= 0.0
                if not acc:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    acc = (np.float64(st & np.uint64(0xFFFFFFFF)) / 4294967296.0) < np.exp(-dE / temp)
                if acc:
                    for i in range(82):
                        d1[i] = d_tmp[i]
                        trig[i] = t_tmp[i]
                    cur_E, cur_b, cur_K, cur_s = nE, nb, nK, ns
                    if nE < bE:
                        bE, bB, bK, bS = nE, nb, nK, ns
                        for q in range(82):
                            bd[q] = d1[q]
                            bt_arr[q] = trig[q]
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                a = np.int64(st % np.uint64(82))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                if mv < 12:
                    b = (a + D2) % 82
                else:
                    b = np.int64(st % np.uint64(81))
                    if b >= a:
                        b += 1
                tmp = d1[a]
                d1[a] = d1[b]
                d1[b] = tmp
                nE, nb, nK, ns = eval_sym_neighbor(d1, trig, toks, offs, t_u, t_v, D_val, S_val)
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
                        for q in range(82):
                            bd[q] = d1[q]
                            bt_arr[q] = trig[q]
                else:
                    tmp = d1[a]
                    d1[a] = d1[b]
                    d1[b] = tmp
            temp *= ratio
        bEs[r], bBs[r], bKs[r], bSs[r] = bE, bB, bK, bS
        for q in range(82):
            bDecks[r, q] = bd[q]
            bTrigs[r, q] = bt_arr[q]
    return bEs, bBs, bKs, bSs, bDecks, bTrigs


def summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, t_u, t_v, D_val, S_val):
    bi = int(np.argmin(bE))
    vE, vB, vK, vS = eval_sym_neighbor(bDecks[bi], bTrigs[bi], toks, offs, t_u, t_v, D_val, S_val)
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
    print(f"[INIT] Verified 84 canonical orbits cover 100.00% of all 6,560 non-trivial (D, S) pairs.")

    # Exact roundtrip check
    rng0 = random.Random(228200)
    pts0 = make_zipf_pts(41, 228200)
    d0_c = rng0.sample(range(83), 83)
    h_c = rng0.sample(range(82), 41)
    tr_c = [1 if rng0.random() < 0.4 else 0 for _ in range(82)]
    syn_c = enc_sym_neighbor(pts0, d0_c, h_c, tr_c, 5, 1)
    toks_c, offs_c, ta_c, tb_c, tmap_c = pack_tokens(trace(syn_c), ties)
    da1 = list(d0_c)
    p0 = h_c[0]
    da1[p0], da1[82] = da1[82], da1[p0]
    if tr_c[p0]:
        a0, b0 = (p0 - 5) % 82, (p0 + 5) % 82
        da1[a0], da1[b0] = da1[b0], da1[a0]
    da1[:82] = da1[1:82] + da1[:1]
    d1_t = np.array([tmap_c[c] for c in da1[:82]], dtype=np.int32)
    Ec, btc, Kc, sqc = eval_sym_neighbor(d1_t, np.array(tr_c, dtype=np.int8), toks_c, offs_c, ta_c, tb_c, 5, 1)
    print(f"[ROUNDTRIP] True key eval: E={Ec:.2f} bt={btc} K={Kc} sq={sqc}")
    assert btc == 0

    # 1. Calibrated Controls (identical 24 x 1.5M budget)
    ctrl_specs = [
        ("PLANT_K30_D1_S1_25PCT",   30,  1, 1,  1, 1, 0.25),
        ("PLANT_K41_D1_S1_25PCT",   41,  1, 1,  1, 1, 0.25),
        ("PLANT_K41_D5_S1_50PCT",   41,  5, 1,  5, 1, 0.50),
        ("PLANT_K41_D9_S2_25PCT",   41,  9, 2,  9, 2, 0.25),
        ("PLANT_K58_D7_S2_20PCT",   58,  7, 2,  7, 2, 0.20),
        ("PLANT_K60_D11_S1_15PCT",  60, 11, 1, 11, 1, 0.15),
        ("BOUNDARY_K41_D5_S1_100P", 41,  5, 1,  5, 1, 1.00),
        ("NULL_WRONG_D",            41,  5, 1, 19, 1, 0.25),
        ("NULL_WRONG_S",            41,  5, 1,  5, 2, 0.25),
    ]
    controls = []
    for idx, (name, K, Dt, St, De, Se, p_tr) in enumerate(ctrl_specs):
        rng = random.Random(228210 + idx)
        pts = make_zipf_pts(K, 228210 + idx)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(82), K)
        trig = [1 if rng.random() < p_tr else 0 for _ in range(82)]
        syn = enc_sym_neighbor(pts, d0, heads, trig, Dt, St)
        toks, offs, ta, tb, _ = pack_tokens(trace(syn), ties)
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_sym_neighbor(toks, offs, ta, tb, De, Se, 24, 1500000, 1000000 + idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, ta, tb, De, Se)
        res.update({
            "name": name, "K_true": K, "D_true": Dt, "S_true": St, "D_eval": De, "S_eval": Se,
            "p_trig": p_tr, "elapsed_sec": round(time.time() - t0, 2),
        })
        controls.append(res)
        print(f"[CTRL] {name:24s}: E={res['best_E']:8.2f} bt={res['best_bt']:2d} K={res['best_K']:2d} "
              f"sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/24 ({res['elapsed_sec']:.1f}s)")

    # 2. Complete 84-Orbit Target Scan (24 x 1.5M = 36M evals/orbit -> 3.024B scan evals)
    toks, offs, ta, tb, tmap_r = pack_tokens(trace(CORP), ties)
    assert len(tmap_r) == 82
    orbit_results = []
    for o_idx, (D_val, S_val) in enumerate(orbits):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_sym_neighbor(toks, offs, ta, tb, D_val, S_val, 24, 1500000, 2000000 + o_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        orbit_results.append(res)
        if (o_idx + 1) % 12 == 0 or res["best_E"] < -800.0 or res["min_bt"] == 0:
            print(f"[SCAN {o_idx+1:2d}/84] (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} "
                  f"bt={res['best_bt']:2d} min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    # 3. Deep 48 x 3M follow-up on top 3 orbits (+ any anomaly E < -900 or min_bt == 0)
    ranked = sorted(orbit_results, key=lambda x: x["best_E"])
    deep_targets = [(r["D"], r["S"]) for r in ranked[:3]]
    for r in orbit_results:
        if (r["best_E"] < -900.0 or r["min_bt"] == 0) and (r["D"], r["S"]) not in deep_targets:
            deep_targets.append((r["D"], r["S"]))
    deep_results = []
    for d_idx, (D_val, S_val) in enumerate(deep_targets):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_sym_neighbor(toks, offs, ta, tb, D_val, S_val, 48, 3000000, 9000000 + d_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        deep_results.append(res)
        print(f"[DEEP] (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
              f"min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    all_E = [r["best_E"] for r in orbit_results]
    out = {
        "experiment": "N2282_hold2_sym_neighbor_sa_scan",
        "corpus_file": str(CORPUS_FILE),
        "corpus_sha256": sha256_file(CORPUS_FILE),
        "script_file": str(SRC),
        "script_sha256": sha256_file(SRC),
        "n_weak_ties": len(ties),
        "n_canonical_orbits": len(orbits),
        "total_pairs_covered": 6560,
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
    json_path = EXP_DIR / "hold2_sym_neighbor_sa_scan.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
