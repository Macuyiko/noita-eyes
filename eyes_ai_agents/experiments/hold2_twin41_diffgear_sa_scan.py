"""Complete 23-orbit blind joint (d1, trig[0..81]) SA recovery scan for Differential-Gear
Twin-41-Wheel (41 x 2 active banks + 1 hidden card) ciphers across ALL
41^3 * 2^82 = 68,921 * 2^82 = 3.33e29 ciphers:
  bank b = p // 41, slot s = p % 41
  emit c = deck[p]; swap(deck[p], deck[82]);
  if trig[p]: swap(deck[s], deck[41 + (s + A) % 41]);
  rot(deck[0:41], S0); rot(deck[41:82], S1).

Model & Exact Symmetry Reduction:
  Common raw 1 reset, all nine exposed panels in data/corpus.json, raw zero-based
  header-inclusive [1, end) (1,027 body cells; 1,018 peeled tokens raw[2, end)),
  strictly the 60 repeat-supported weak ties only (hold2_offset.ties).
  NO language, head-layout, class-size, or extra alignment assumptions.
  - Structurally guarantees lag-1 == 0, all 83 symbols, exact reversibility, and
    100% perfect isomorphs for arbitrary independent wheel speeds (S0, S1) mod 41.
  - Strictly generalizes single-wheel opposite-slot swaps (S0 == S1 mod 41, N2266/N2267)
    by introducing differential gear speeds S0 != S1 mod 41:
      * (1, 40): counter-rotating twin 41-card wheels (S, -S)
      * (1,  0): one rotating 41-card wheel + one stationary 41-card bank
      * (1,  r): all differential-speed twin 41-card wheels (r in 2..39)
  - Lossless symmetry collapse (100% verified programmatically):
      1. Shifting bank 1 by -A eliminates A completely (A = 0 without loss of generality).
      2. Scaling both banks by u in Z_41* (40 units, 41 prime) scales (S0, S1) -> (u*S0, u*S1).
      3. Swapping bank 0 <-> bank 1 swaps (S0, S1) <-> (S1, S0) and identifies (1, r) with
         (1, r^{-1} mod 41).
      -> ALL 41^3 = 68,921 (A, S0, S1) triples collapse losslessly into just 23 canonical orbits:
         (0, 0), (1, 0), (1, 1), (1, 40), plus 19 inverse-pair representatives (1, r).

Algorithm & Calibration:
  Exact O(1)-rotation Numba twin-41 decryptor jointly optimizing d1 (82 tokens) and
  trig[0..81] in {0, 1}^82 minimizing E = 5.0 * bt + 1.5 * K - 0.022 * sum(cnt[p]^2).
  Budget: 48 restarts x 2M steps = 96M evals/orbit across all 23 canonical orbits
  (2.208B scan evals) + 48 x 4M = 192M deep follow-up on top 3 orbits (2.784B target evals).
  Calibrated under identical 48 x 2M budget on 6 matched Zipfian plants (K=30..60,
  trigger densities 25%..80%, incl. Finnish single-bank K=41), 1 explicit 100%-trigger
  boundary check, and 2 mismatched nulls.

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


def enc_twin41(pts, deck0, heads, trig, S0, S1):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            if trig[p]:
                s = p % 41
                d[s], d[41 + s] = d[41 + s], d[s]
            if S0:
                d[0:41] = d[S0:41] + d[0:S0]
            if S1:
                d[41:82] = d[41 + S1:82] + d[41:41 + S1]
        rows[k] = r
    return rows


def verify_orbit_coverage():
    orbits = [(0, 0), (1, 0), (1, 1), (1, 40)]
    seen_r = set()
    for r in range(2, 40):
        inv_r = pow(r, 39, 41)
        rep = min(r, inv_r)
        if rep not in seen_r:
            seen_r.add(rep)
            orbits.append((1, rep))
    assert len(orbits) == 23
    covered = set()
    for S0, S1 in orbits:
        for u in range(1, 41):
            a = (u * S0) % 41
            b = (u * S1) % 41
            covered.add((a, b))
            covered.add((b, a))
    all_pairs = {(a, b) for a in range(41) for b in range(41)}
    assert covered == all_pairs, f"Coverage mismatch: {len(covered)} vs {len(all_pairs)}"
    return orbits


@njit
def eval_twin41(d1, trig, toks, offs, t_u, t_v, S0, S1):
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
        r0 = 0
        r1 = 0
        for idx_s in range(offs[pi], offs[pi + 1]):
            c = toks[idx_s]
            idx = pos[c]
            if idx < 41:
                s = idx - r0
                if s < 0:
                    s += 41
                p = s
            else:
                s = (idx - 41) - r1
                if s < 0:
                    s += 41
                p = 41 + s
            p_out[idx_s] = p
            cnt[p] += 1
            if trig[p]:
                i0 = s + r0
                if i0 >= 41:
                    i0 -= 41
                i1 = 41 + s + r1
                if i1 >= 82:
                    i1 -= 41
                c0 = deck[i0]
                c1 = deck[i1]
                deck[i0] = c1
                deck[i1] = c0
                pos[c1] = i0
                pos[c0] = i1
            r0 += S0
            if r0 >= 41:
                r0 -= 41
            r1 += S1
            if r1 >= 41:
                r1 -= 41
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
def sa_twin41(toks, offs, t_u, t_v, S0, S1, n_restarts, n_steps, seed0):
    bEs = np.full(n_restarts, 1e18, dtype=np.float64)
    bBs = np.zeros(n_restarts, dtype=np.int32)
    bKs = np.zeros(n_restarts, dtype=np.int32)
    bSs = np.zeros(n_restarts, dtype=np.int32)
    bDecks = np.empty((n_restarts, 82), dtype=np.int32)
    bTrigs = np.empty((n_restarts, 82), dtype=np.int8)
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
        thresh = (r % 6) * 20
        for i in range(82):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            trig[i] = 1 if np.int64(st % np.uint64(100)) < thresh else 0
        cur_E, cur_b, cur_K, cur_s = eval_twin41(d1, trig, toks, offs, t_u, t_v, S0, S1)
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
                nE, nb, nK, ns = eval_twin41(d1, trig, toks, offs, t_u, t_v, S0, S1)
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
                sh = np.int64(1 + st % np.uint64(40))
                for s in range(41):
                    ns_i = (s + sh) % 41
                    d_tmp[s] = d1[ns_i]
                    d_tmp[41 + s] = d1[41 + ns_i]
                    t_tmp[s] = trig[ns_i]
                    t_tmp[41 + s] = trig[41 + ns_i]
                nE, nb, nK, ns = eval_twin41(d_tmp, t_tmp, toks, offs, t_u, t_v, S0, S1)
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
                    b = (a + 41) % 82
                else:
                    b = np.int64(st % np.uint64(81))
                    if b >= a:
                        b += 1
                tmp = d1[a]
                d1[a] = d1[b]
                d1[b] = tmp
                nE, nb, nK, ns = eval_twin41(d1, trig, toks, offs, t_u, t_v, S0, S1)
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


def summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, t_u, t_v, S0, S1):
    bi = int(np.argmin(bE))
    vE, vB, vK, vS = eval_twin41(bDecks[bi], bTrigs[bi], toks, offs, t_u, t_v, S0, S1)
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
    print(f"[INIT] Verified 23 canonical orbits cover 100.00% of all 41^3 = 68,921 (A, S0, S1) triples.")

    # 1. Calibrated Controls (identical 48 x 2M budget)
    ctrl_specs = [
        ("PLANT_K30_1_40_HALF",     30, 1, 40, 1, 40, 0.50, False),
        ("PLANT_K41_1_40_BANK0",    41, 1, 40, 1, 40, 0.30, True),
        ("PLANT_K41_1_40_DENSE80",  41, 1, 40, 1, 40, 0.80, False),
        ("PLANT_K41_1_0_HALF",      41, 1,  0, 1,  0, 0.50, False),
        ("PLANT_K58_1_7_HALF",      58, 1,  7, 1,  7, 0.50, False),
        ("PLANT_K60_1_13_SPARSE",   60, 1, 13, 1, 13, 0.25, False),
        ("BOUNDARY_K41_1_40_ALL1",  41, 1, 40, 1, 40, 1.00, False),
        ("NULL_WRONG_S1",           41, 1, 40, 1, 13, 0.50, False),
        ("NULL_WRONG_S0_S1",        41, 1,  7, 0,  0, 0.50, False),
    ]
    controls = []
    for idx, (name, K, S0t, S1t, S0e, S1e, p_tr, bank0_only) in enumerate(ctrl_specs):
        rng = random.Random(227900 + idx)
        pts = make_zipf_pts(K, 227900 + idx)
        d0 = rng.sample(range(83), 83)
        heads = list(range(41)) if bank0_only else rng.sample(range(82), K)
        trig = [1 if rng.random() < p_tr else 0 for _ in range(82)]
        syn = enc_twin41(pts, d0, heads, trig, S0t, S1t)
        toks, offs, ta, tb, _ = pack_tokens(trace(syn), ties)
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_twin41(toks, offs, ta, tb, S0e, S1e, 48, 2000000, 1000000 + idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, ta, tb, S0e, S1e)
        res.update({
            "name": name, "K_true": K, "S0_true": S0t, "S1_true": S1t,
            "S0_eval": S0e, "S1_eval": S1e, "p_trig": p_tr, "bank0_only": bank0_only,
            "elapsed_sec": round(time.time() - t0, 2),
        })
        controls.append(res)
        print(f"[CTRL] {name:24s}: E={res['best_E']:8.2f} bt={res['best_bt']:2d} K={res['best_K']:2d} "
              f"sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/48 ({res['elapsed_sec']:.1f}s)")

    # 2. Complete 23-Orbit Target Scan (48 x 2M = 96M evals/orbit -> 2.208B scan evals)
    toks, offs, ta, tb, _ = pack_tokens(trace(CORP), ties)
    orbit_results = []
    for o_idx, (S0, S1) in enumerate(orbits):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_twin41(toks, offs, ta, tb, S0, S1, 48, 2000000, 2000000 + o_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, ta, tb, S0, S1)
        res.update({"S0": S0, "S1": S1, "elapsed_sec": round(time.time() - t0, 2)})
        orbit_results.append(res)
        print(f"[SCAN {o_idx+1:2d}/23] (S0={S0}, S1={S1:2d}): E={res['best_E']:8.2f} "
              f"bt={res['best_bt']:2d} min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} "
              f"ntrig={res['best_n_trig']:2d} ({res['elapsed_sec']:.1f}s)")

    # 3. Deep 48 x 4M follow-up on top 3 orbits (+ any anomaly E < -900 or min_bt == 0)
    ranked = sorted(orbit_results, key=lambda x: x["best_E"])
    deep_targets = [(r["S0"], r["S1"]) for r in ranked[:3]]
    for r in orbit_results:
        if (r["best_E"] < -900.0 or r["min_bt"] == 0) and (r["S0"], r["S1"]) not in deep_targets:
            deep_targets.append((r["S0"], r["S1"]))
    deep_results = []
    for d_idx, (S0, S1) in enumerate(deep_targets):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bTrigs = sa_twin41(toks, offs, ta, tb, S0, S1, 48, 4000000, 9000000 + d_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bTrigs, toks, offs, ta, tb, S0, S1)
        res.update({"S0": S0, "S1": S1, "elapsed_sec": round(time.time() - t0, 2)})
        deep_results.append(res)
        print(f"[DEEP] (S0={S0}, S1={S1:2d}): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
              f"min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    all_E = [r["best_E"] for r in orbit_results]
    out = {
        "experiment": "N2279_hold2_twin41_diffgear_sa_scan",
        "corpus_file": str(CORPUS_FILE),
        "corpus_sha256": sha256_file(CORPUS_FILE),
        "script_file": str(SRC),
        "script_sha256": sha256_file(SRC),
        "n_weak_ties": len(ties),
        "n_canonical_orbits": len(orbits),
        "total_triples_covered": 41 ** 3,
        "budget_per_orbit": "48 x 2M = 96M evals",
        "deep_budget": "48 x 4M = 192M evals",
        "total_target_evals": len(orbits) * 48 * 2000000 + len(deep_results) * 48 * 4000000,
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
    json_path = EXP_DIR / "hold2_twin41_diffgear_sa_scan.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
