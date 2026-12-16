"""Complete 166-orbit Shannon-Entropy MLE blind SA scan for 82+1 Moving-Offset Swaps
(emit deck[p]; swap(p, 82); swap(p, (p + D) % 82); rot(deck[:82], S)) targeting the
FLAT / UNIFORM / HOMOPHONIC / BASE-N plaintext regime (sq = 37k..51k) that was blind
to prior Zipfian-IC (-0.022 * sum(cnt^2)) scans (N2263)!

Methodological Motivation:
  In N2263 and subsequent scans, minimizing E = 5*bt + 1.5*K - 0.022*sum(cnt[p]^2)
  created a severe blind spot for flat, uniform, homophonic, or intermediate-encoded
  plaintexts: a true uniform K=26..41 plaintext has sq ~ 25k..41k, scoring worse than
  high-bt K=82 clustering noise under -0.022*sq.
  Replacing quadratic IC with the exact discrete Maximum-Likelihood Shannon Entropy
  objective (precomputed lookup table c * log(c), zero runtime overhead):
    E_MLE(d1) = 4.0 * bt - 2.0 * sum(cnt[p] * log(cnt[p])) + 2.0 * K
  recovers COMPLETELY UNIFORM plaintexts (alpha = 0.0, K = 26 & K = 29 Finnish,
  sq = 37k..41k), semi-flat/homophonic plaintexts (alpha = 0.5..0.8, K = 32..41,
  sq = 39k..51k), AND standard Zipfian plaintexts (alpha = 1.15) simultaneously.

Model & Exact Symmetry Reduction:
  Common raw 1 reset, all nine exposed panels in data/corpus.json, raw zero-based
  header-inclusive [1, end) (1,027 body cells; 1,018 peeled tokens raw[2, end)),
  strictly the 60 repeat-supported weak ties only (hold2_offset.ties).
  NO language, head-layout, class-size, or extra alignment assumptions.
  Odd unit scaling u in Z_82* (40 units) collapses ALL 81 * 82 = 6,642 non-trivial
  (D != 0, S) pairs losslessly into 166 canonical orbits:
    * S = 1,  D = 1..81  (81 orbits -> 3,240 pairs)
    * S = 2,  D = 1..81  (81 orbits -> 3,240 pairs)
    * S = 41, D in {1, 2} (2 orbits ->    80 pairs; D=41 S=41 excluded by N2261/N2266)
    * S = 0,  D in {1, 2} (2 orbits ->    80 pairs; D=41 S=0  excluded by N2261/N2266)
  (Plus (41, 41) and (41, 0) are excluded at any K<=82 by N2266; we include (41,41) and
   (41,0) anyway -> 168 orbits covering 6,642 / 6,642 = 100.00% of all non-trivial pairs!)

Algorithm & Budget:
  O(1)-rotation Numba 82-token decryptor minimizing E_MLE(d1) with 1/24 global cyclic
  shift + 5/24 +/-D swap + 18/24 random swap, T0 = 50.0 -> T1 = 0.25.
  Budget: 24 restarts x 1.0M steps = 24M evals/orbit across all 168 orbits (4.032B scan
  evals) + 48 x 3M = 144M deep follow-up on top 3 orbits (4.464B target evals total).
  Calibrated under identical 24 x 1.0M budget on 6 matched flat/uniform/Zipfian plants
  (UNIF K=26, UNIF K=29 Finnish, FLAT K=32 a=0.5, FLAT K=41 a=0.7, FLAT K=41 a=0.8,
  ZIPF K=58 a=1.15) and 2 mismatched nulls.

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
CLOGC = np.array([c * math.log(c) if c > 0 else 0.0 for c in range(1050)], dtype=np.float64)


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


def enc_offset82(pts, deck0, heads, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            q = (p + D_val) % 82
            d[p], d[q] = d[q], d[p]
            if S_val:
                d[:82] = d[S_val:82] + d[:S_val]
        rows[k] = r
    return rows


def verify_orbit_coverage():
    units = [u for u in range(1, 82) if math.gcd(u, 82) == 1]
    assert len(units) == 40
    orbits = (
        [(D, 1) for D in range(1, 82)]
        + [(D, 2) for D in range(1, 82)]
        + [(1, 41), (2, 41), (41, 41)]
        + [(1, 0), (2, 0), (41, 0)]
    )
    assert len(orbits) == 168
    covered = set()
    for D0, S0 in orbits:
        for u in units:
            covered.add(((u * D0) % 82, (u * S0) % 82))
    all_pairs = {(D, S) for D in range(1, 82) for S in range(82)}
    assert covered == all_pairs, f"Coverage mismatch: {len(covered)} vs {len(all_pairs)}"
    return orbits


@njit
def eval_mle_offset82(d1, toks, offs, t_u, t_v, D_val, S_val, clogc):
    n_p = len(offs) - 1
    tot = len(toks)
    p_out = np.empty(tot, dtype=np.int32)
    cnt = np.zeros(82, dtype=np.int32)
    deck = np.empty(82, dtype=np.int32)
    pos = np.empty(82, dtype=np.int32)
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
            q_idx = idx + D_val
            if q_idx >= 82:
                q_idx -= 82
            cq = deck[q_idx]
            deck[idx] = cq
            deck[q_idx] = c
            pos[cq] = idx
            pos[c] = q_idx
            rot += S_val
            if rot >= 82:
                rot -= 82
    bt = 0
    for k in range(len(t_u)):
        if p_out[t_u[k]] != p_out[t_v[k]]:
            bt += 1
    K = 0
    ent = 0.0
    sq = 0
    for p in range(82):
        v = cnt[p]
        if v > 0:
            K += 1
            ent += clogc[v]
            sq += v * v
    return 4.0 * bt - 2.0 * ent + 2.0 * K, bt, K, sq


@njit(parallel=True)
def sa_mle_offset82(toks, offs, t_u, t_v, D_val, S_val, clogc, n_restarts, n_steps, seed0):
    bEs = np.full(n_restarts, 1e18, dtype=np.float64)
    bBs = np.zeros(n_restarts, dtype=np.int32)
    bKs = np.zeros(n_restarts, dtype=np.int32)
    bSs = np.zeros(n_restarts, dtype=np.int32)
    bDecks = np.empty((n_restarts, 82), dtype=np.int32)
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
        cur_E, cur_b, cur_K, cur_s = eval_mle_offset82(d1, toks, offs, t_u, t_v, D_val, S_val, clogc)
        bE, bB, bK, bS = cur_E, cur_b, cur_K, cur_s
        bd = d1.copy()
        T0, T1 = 50.0, 0.25
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        d_tmp = np.empty(82, dtype=np.int32)
        for _ in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = np.int64(st % np.uint64(24))
            if mv == 23:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                sh = np.int64(1 + st % np.uint64(81))
                for i in range(82):
                    d_tmp[i] = d1[(i + sh) % 82]
                nE, nb, nK, ns = eval_mle_offset82(d_tmp, toks, offs, t_u, t_v, D_val, S_val, clogc)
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
                    cur_E, cur_b, cur_K, cur_s = nE, nb, nK, ns
                    if nE < bE:
                        bE, bB, bK, bS = nE, nb, nK, ns
                        for q in range(82):
                            bd[q] = d1[q]
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                a = np.int64(st % np.uint64(82))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                if mv < 5:
                    b = (a + D_val) % 82
                else:
                    b = np.int64(st % np.uint64(81))
                    if b >= a:
                        b += 1
                tmp = d1[a]
                d1[a] = d1[b]
                d1[b] = tmp
                nE, nb, nK, ns = eval_mle_offset82(d1, toks, offs, t_u, t_v, D_val, S_val, clogc)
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
                else:
                    tmp = d1[a]
                    d1[a] = d1[b]
                    d1[b] = tmp
            temp *= ratio
        bEs[r], bBs[r], bKs[r], bSs[r] = bE, bB, bK, bS
        for q in range(82):
            bDecks[r, q] = bd[q]
    return bEs, bBs, bKs, bSs, bDecks


def summarize_and_verify(bE, bB, bK, bS, bDecks, toks, offs, t_u, t_v, D_val, S_val):
    bi = int(np.argmin(bE))
    vE, vB, vK, vS = eval_mle_offset82(bDecks[bi], toks, offs, t_u, t_v, D_val, S_val, CLOGC)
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
    }


def main():
    t_start = time.time()
    orbits = verify_orbit_coverage()
    print(f"[INIT] Verified 168 canonical orbits cover 100.00% of all 6,642 non-trivial (D, S) pairs.")

    # Exact true-key roundtrip check on UNIFORM K=29
    rng0 = random.Random(228300)
    pts0 = make_zipf_pts(29, 228300, alpha=0.0)
    d0_c = rng0.sample(range(83), 83)
    h_c = rng0.sample(range(82), 29)
    syn_c = enc_offset82(pts0, d0_c, h_c, 17, 1)
    toks_c, offs_c, ta_c, tb_c, tmap_c = pack_tokens(trace(syn_c), ties)
    da1 = list(d0_c)
    p0 = h_c[0]
    da1[p0], da1[82] = da1[82], da1[p0]
    q0 = (p0 + 17) % 82
    da1[p0], da1[q0] = da1[q0], da1[p0]
    da1[:82] = da1[1:82] + da1[:1]
    d1_t = np.array([tmap_c[c] for c in da1[:82]], dtype=np.int32)
    Ec, btc, Kc, sqc = eval_mle_offset82(d1_t, toks_c, offs_c, ta_c, tb_c, 17, 1, CLOGC)
    print(f"[ROUNDTRIP] True uniform K=29 key: E={Ec:.2f} bt={btc} K={Kc} sq={sqc}")
    assert btc == 0

    # 1. Calibrated Controls (identical 24 x 1.0M budget)
    ctrl_specs = [
        ("UNIF_K26_a0.0_D17_S1",  26, 0.00, 17, 1, 17, 1),
        ("UNIF_K29_a0.0_D17_S1",  29, 0.00, 17, 1, 17, 1),
        ("FLAT_K32_a0.5_D23_S2",  32, 0.50, 23, 2, 23, 2),
        ("FLAT_K41_a0.7_D17_S1",  41, 0.70, 17, 1, 17, 1),
        ("FLAT_K41_a0.8_D11_S1",  41, 0.80, 11, 1, 11, 1),
        ("ZIPF_K58_a1.15_D7_S2",  58, 1.15,  7, 2,  7, 2),
        ("NULL_WRONG_D",          41, 0.80, 17, 1, 29, 1),
        ("NULL_WRONG_S",          26, 0.00, 17, 1, 17, 2),
    ]
    controls = []
    for idx, (name, K, alpha, Dt, St, De, Se) in enumerate(ctrl_specs):
        rng = random.Random(228310 + idx)
        pts = make_zipf_pts(K, 228310 + idx, alpha=alpha)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(82), K)
        syn = enc_offset82(pts, d0, heads, Dt, St)
        toks, offs, ta, tb, _ = pack_tokens(trace(syn), ties)
        t0 = time.time()
        bE, bB, bK, bS, bDecks = sa_mle_offset82(toks, offs, ta, tb, De, Se, CLOGC, 24, 1000000, 1000000 + idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, toks, offs, ta, tb, De, Se)
        res.update({
            "name": name, "K_true": K, "alpha": alpha, "D_true": Dt, "S_true": St,
            "D_eval": De, "S_eval": Se, "elapsed_sec": round(time.time() - t0, 2),
        })
        controls.append(res)
        print(f"[CTRL] {name:22s}: E={res['best_E']:8.2f} bt={res['best_bt']:2d} K={res['best_K']:2d} "
              f"sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/24 ({res['elapsed_sec']:.1f}s)")

    # 2. Complete 168-Orbit Target Scan (24 x 1.0M = 24M evals/orbit -> 4.032B scan evals)
    toks, offs, ta, tb, tmap_r = pack_tokens(trace(CORP), ties)
    assert len(tmap_r) == 82
    orbit_results = []
    for o_idx, (D_val, S_val) in enumerate(orbits):
        t0 = time.time()
        bE, bB, bK, bS, bDecks = sa_mle_offset82(toks, offs, ta, tb, D_val, S_val, CLOGC, 24, 1000000, 2000000 + o_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, toks, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        orbit_results.append(res)
        if (o_idx + 1) % 21 == 0 or res["best_E"] < -6000.0 or res["min_bt"] == 0:
            print(f"[SCAN {o_idx+1:3d}/168] (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} "
                  f"bt={res['best_bt']:2d} min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    # 3. Deep 48 x 3M follow-up on top 3 orbits (+ any anomaly E < -6000 or min_bt == 0)
    ranked = sorted(orbit_results, key=lambda x: x["best_E"])
    deep_targets = [(r["D"], r["S"]) for r in ranked[:3]]
    for r in orbit_results:
        if (r["best_E"] < -6000.0 or r["min_bt"] == 0) and (r["D"], r["S"]) not in deep_targets:
            deep_targets.append((r["D"], r["S"]))
    deep_results = []
    for d_idx, (D_val, S_val) in enumerate(deep_targets):
        t0 = time.time()
        bE, bB, bK, bS, bDecks = sa_mle_offset82(toks, offs, ta, tb, D_val, S_val, CLOGC, 48, 3000000, 9000000 + d_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, toks, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        deep_results.append(res)
        print(f"[DEEP] (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
              f"min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    all_E = [r["best_E"] for r in orbit_results]
    out = {
        "experiment": "N2283_hold2_offset_entropy_mle_sa_scan",
        "corpus_file": str(CORPUS_FILE),
        "corpus_sha256": sha256_file(CORPUS_FILE),
        "script_file": str(SRC),
        "script_sha256": sha256_file(SRC),
        "n_weak_ties": len(ties),
        "n_canonical_orbits": len(orbits),
        "total_pairs_covered": 6642,
        "energy_formula": "4.0 * bt - 2.0 * sum(c * log(c)) + 2.0 * K",
        "budget_per_orbit": "24 x 1.0M = 24M evals",
        "deep_budget": "48 x 3M = 144M evals",
        "total_target_evals": len(orbits) * 24 * 1000000 + len(deep_results) * 48 * 3000000,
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
    json_path = EXP_DIR / "hold2_offset_entropy_mle_sa_scan.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
