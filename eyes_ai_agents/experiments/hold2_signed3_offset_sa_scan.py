"""Complete 88-orbit blind joint (d1, cls3[0..81]) SA recovery scan for Signed 3-Class
Moving-Offset Swaps on 82+1 hidden-card decks across ALL 6,642 * 3^82 = 7.72e42 ciphers:
  emit c = deck[p]; swap(p, 82);
  if cls3[p] == 1: swap(p, (p + D) % 82)
  elif cls3[p] == 2: swap(p, (p - D) % 82)
  rot(deck[:82], S).

Model & Exact Symmetry Collapse:
  Common raw 1 reset, all nine exposed panels in data/corpus.json, raw zero-based
  header-inclusive [1, end) (1,027 body cells; 1,018 peeled tokens raw[2, end)),
  strictly the 60 repeat-supported weak ties only (hold2_offset.ties).
  NO language, head-layout, class-size, or extra alignment assumptions.
  - Generalizes N2263 (constant +D), N2268 (single trigger), N2269 (two-class {0, +D}),
    and adds bidirectional / signed swaps {-D, 0, +D} (including pure +/-D two-direction
    swaps where every active letter swaps either left or right).
  - Exact symmetry: swapping class 1 <-> class 2 identifies D with (82 - D) % 82, and
    unit scaling u in Z_82* (|Z_82*| = 40) collapses ALL 81 * 82 = 6,642 non-trivial
    (D != 0, S) pairs x 3^82 class masks losslessly into exactly 88 canonical orbits:
      * S = 1,  D = 1..41  (41 orbits -> 3,240 pairs)
      * S = 2,  D = 1..41  (41 orbits -> 3,240 pairs)
      * S = 41, D in {1, 2, 41} (3 orbits -> 81 pairs)
      * S = 0,  D in {1, 2, 41} (3 orbits -> 81 pairs)
      Total = 88 canonical orbits covering 6,642 / 6,642 (100.00%) pairs.

Algorithm & Calibration:
  Exact O(1)-rotation Numba 82-token 9-panel decryptor jointly optimizing d1 (82 tokens)
  and cls3[0..81] in {0, 1, 2}^82 minimizing smooth energy:
    E(d1, cls3) = 5.0 * bt + 1.5 * K - 0.022 * sum(cnt[p]^2)
  with 1/24 global cyclic shift + 4/24 +/-D swap + 10/24 random swap + 9/24 cls3 flip.
  Budget: 24 restarts x 1.5M steps = 36M evals/orbit (3.168B target evals across all 88
  orbits), plus 48 x 3M = 144M deep follow-up on top 3 orbits (432M deep evals -> 3.600B
  target evals total), and independent re-evaluation assertion on every endpoint.
  Calibrated under identical 24 x 1.5M budget on 6 matched Zipfian plants (K = 30, 41
  [balanced S=1, pm_only S=2, sparse S=1], 58, 60) and 2 mismatched nulls.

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
    assert len(used) == 82, f"Expected 82 tokens, got {len(used)}"
    tmap = {c: i for i, c in enumerate(used)}
    seqs = []
    offs = [0]
    pos_map = {}
    for k in PNAMES:
        L = len(CORP[k])
        for i in range(2, L):
            pos_map[(k, i)] = len(seqs)
            seqs.append(tmap[T[(k, i)]])
        offs.append(len(seqs))
    t_u = [pos_map[a] for a, b in tie_list]
    t_v = [pos_map[b] for a, b in tie_list]
    return (
        np.array(seqs, dtype=np.int32),
        np.array(offs, dtype=np.int32),
        np.array(t_u, dtype=np.int32),
        np.array(t_v, dtype=np.int32),
        tmap,
    )


def enc_signed3(pts, deck0, heads, cls3, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            cl = cls3[p]
            if cl == 1:
                q = (p + D_val) % 82
                d[p], d[q] = d[q], d[p]
            elif cl == 2:
                q = (p - D_val) % 82
                d[p], d[q] = d[q], d[p]
            if S_val:
                d[:82] = d[S_val:82] + d[:S_val]
        rows[k] = r
    return rows


def verify_orbit_coverage():
    units = [u for u in range(1, 82) if math.gcd(u, 82) == 1]
    assert len(units) == 40
    orbits = (
        [(D, 1) for D in range(1, 42)]
        + [(D, 2) for D in range(1, 42)]
        + [(1, 41), (2, 41), (41, 41)]
        + [(1, 0), (2, 0), (41, 0)]
    )
    assert len(orbits) == 88
    covered = set()
    for D0, S0 in orbits:
        for u in units:
            Ds = (u * D0) % 82
            Ss = (u * S0) % 82
            covered.add((Ds, Ss))
            covered.add(((82 - Ds) % 82, Ss))
    all_pairs = {(D, S) for D in range(1, 82) for S in range(82)}
    assert covered == all_pairs, f"Coverage mismatch: {len(covered)} vs {len(all_pairs)}"
    return orbits


@njit
def eval_signed3_82(d1, cls3, toks, offs, t_u, t_v, D_val, S_val):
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
            cl = cls3[p]
            if cl != 0:
                q_idx = idx + (D_val if cl == 1 else Dm)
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
    sq = 0
    for p in range(82):
        v = cnt[p]
        if v > 0:
            K += 1
            sq += v * v
    return 5.0 * bt + 1.5 * K - 0.022 * sq, bt, K, sq


@njit(parallel=True)
def sa_signed3_82(toks, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed0):
    bEs = np.full(n_restarts, 1e18, dtype=np.float64)
    bBs = np.zeros(n_restarts, dtype=np.int32)
    bKs = np.zeros(n_restarts, dtype=np.int32)
    bSs = np.zeros(n_restarts, dtype=np.int32)
    bDecks = np.empty((n_restarts, 82), dtype=np.int32)
    bClss = np.empty((n_restarts, 82), dtype=np.int8)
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
        cls3 = np.zeros(82, dtype=np.int8)
        mode = r % 4
        for i in range(82):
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
        cur_E, cur_b, cur_K, cur_s = eval_signed3_82(d1, cls3, toks, offs, t_u, t_v, D_val, S_val)
        bE, bB, bK, bS = cur_E, cur_b, cur_K, cur_s
        bd = d1.copy()
        bc = cls3.copy()
        T0, T1 = 35.0, 0.20
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        d_tmp = np.empty(82, dtype=np.int32)
        c_tmp = np.empty(82, dtype=np.int8)
        for _ in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = np.int64(st % np.uint64(24))
            if mv < 14:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                a = np.int64(st % np.uint64(82))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                if mv < 4:
                    b = (a + D_val) % 82
                else:
                    b = np.int64(st % np.uint64(81))
                    if b >= a:
                        b += 1
                tmp = d1[a]
                d1[a] = d1[b]
                d1[b] = tmp
                nE, nb, nK, ns = eval_signed3_82(d1, cls3, toks, offs, t_u, t_v, D_val, S_val)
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
                            bc[q] = cls3[q]
                else:
                    tmp = d1[a]
                    d1[a] = d1[b]
                    d1[b] = tmp
            elif mv < 23:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                p = np.int64(st % np.uint64(82))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                old_c = cls3[p]
                cls3[p] = np.int8((old_c + 1 + np.int64(st % np.uint64(2))) % 3)
                nE, nb, nK, ns = eval_signed3_82(d1, cls3, toks, offs, t_u, t_v, D_val, S_val)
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
                            bc[q] = cls3[q]
                else:
                    cls3[p] = old_c
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                sh = np.int64(1 + st % np.uint64(81))
                for i in range(82):
                    d_tmp[i] = d1[(i + sh) % 82]
                    c_tmp[i] = cls3[(i + sh) % 82]
                nE, nb, nK, ns = eval_signed3_82(d_tmp, c_tmp, toks, offs, t_u, t_v, D_val, S_val)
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
                        cls3[i] = c_tmp[i]
                    cur_E, cur_b, cur_K, cur_s = nE, nb, nK, ns
                    if nE < bE:
                        bE, bB, bK, bS = nE, nb, nK, ns
                        for q in range(82):
                            bd[q] = d1[q]
                            bc[q] = cls3[q]
            temp *= ratio
        bEs[r], bBs[r], bKs[r], bSs[r] = bE, bB, bK, bS
        for q in range(82):
            bDecks[r, q] = bd[q]
            bClss[r, q] = bc[q]
    return bEs, bBs, bKs, bSs, bDecks, bClss


def summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, toks, offs, t_u, t_v, D_val, S_val):
    bi = int(np.argmin(bE))
    # Independent re-evaluation assertion on best endpoint
    vE, vB, vK, vS = eval_signed3_82(bDecks[bi], bClss[bi], toks, offs, t_u, t_v, D_val, S_val)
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
    print(f"[INIT] Verified 88 canonical orbits cover 100.00% of all 6,642 non-trivial (D, S) pairs.")

    # 1. Calibrated Controls (6 matched Zipfian plants + 2 mismatched nulls, identical 24x1.5M budget)
    ctrl_specs = [
        ("PLANT_K30_D17_S1_BAL",    30, 17, 1, 17, 1, "balanced"),
        ("PLANT_K41_D17_S1_BAL",    41, 17, 1, 17, 1, "balanced"),
        ("PLANT_K41_D23_S2_PM",     41, 23, 2, 23, 2, "pm_only"),
        ("PLANT_K41_D9_S1_SPARSE",  41,  9, 1,  9, 1, "sparse"),
        ("PLANT_K58_D11_S1_BAL",    58, 11, 1, 11, 1, "balanced"),
        ("PLANT_K60_D31_S2_BAL",    60, 31, 2, 31, 2, "balanced"),
        ("NULL_WRONG_D",            41, 17, 1, 29, 1, "balanced"),
        ("NULL_WRONG_S",            41, 17, 1, 17, 2, "balanced"),
    ]
    controls = []
    for idx, (name, K, Dt, St, De, Se, ctype) in enumerate(ctrl_specs):
        rng = random.Random(227800 + idx)
        pts = make_zipf_pts(K, 227800 + idx)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(82), K)
        if ctype == "pm_only":
            cls3 = [1 if rng.random() < 0.5 else 2 for _ in range(82)]
        elif ctype == "sparse":
            cls3 = [0 if rng.random() < 0.7 else (1 if rng.random() < 0.5 else 2) for _ in range(82)]
        else:
            cls3 = [rng.randrange(3) for _ in range(82)]
        syn = enc_signed3(pts, d0, heads, cls3, Dt, St)
        toks, offs, ta, tb, _ = pack_tokens(trace(syn), ties)
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bClss = sa_signed3_82(toks, offs, ta, tb, De, Se, 24, 1500000, 1000000 + idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, toks, offs, ta, tb, De, Se)
        res.update({
            "name": name, "K_true": K, "D_true": Dt, "S_true": St, "D_eval": De, "S_eval": Se,
            "class_profile": ctype, "elapsed_sec": round(time.time() - t0, 2),
        })
        controls.append(res)
        print(f"[CTRL] {name:24s}: E={res['best_E']:8.2f} bt={res['best_bt']:2d} K={res['best_K']:2d} "
              f"sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/24 ({res['elapsed_sec']:.1f}s)")

    # 2. Complete 88-Orbit Target Scan (24 x 1.5M = 36M evals/orbit -> 3.168B target evals)
    toks, offs, ta, tb, _ = pack_tokens(trace(CORP), ties)
    orbit_results = []
    for o_idx, (D_val, S_val) in enumerate(orbits):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bClss = sa_signed3_82(toks, offs, ta, tb, D_val, S_val, 24, 1500000, 2000000 + o_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, toks, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        orbit_results.append(res)
        if (o_idx + 1) % 11 == 0 or res["best_E"] < -900.0 or res["min_bt"] == 0:
            print(f"[SCAN {o_idx+1:2d}/88] (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} "
                  f"bt={res['best_bt']:2d} min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    # 3. Deep 48 x 3M follow-up on top 3 orbits (plus any anomaly with E < -1000 or min_bt == 0)
    ranked = sorted(orbit_results, key=lambda x: x["best_E"])
    deep_targets = [(r["D"], r["S"]) for r in ranked[:3]]
    for r in orbit_results:
        if (r["best_E"] < -1000.0 or r["min_bt"] == 0) and (r["D"], r["S"]) not in deep_targets:
            deep_targets.append((r["D"], r["S"]))
    deep_results = []
    for d_idx, (D_val, S_val) in enumerate(deep_targets):
        t0 = time.time()
        bE, bB, bK, bS, bDecks, bClss = sa_signed3_82(toks, offs, ta, tb, D_val, S_val, 48, 3000000, 9000000 + d_idx * 10000)
        res = summarize_and_verify(bE, bB, bK, bS, bDecks, bClss, toks, offs, ta, tb, D_val, S_val)
        res.update({"D": D_val, "S": S_val, "elapsed_sec": round(time.time() - t0, 2)})
        deep_results.append(res)
        print(f"[DEEP] (D={D_val:2d}, S={S_val:2d}): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
              f"min_bt={res['min_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} ({res['elapsed_sec']:.1f}s)")

    all_E = [r["best_E"] for r in orbit_results]
    out = {
        "experiment": "N2278_hold2_signed3_offset_sa_scan",
        "corpus_file": str(CORPUS_FILE),
        "corpus_sha256": sha256_file(CORPUS_FILE),
        "script_file": str(SRC),
        "script_sha256": sha256_file(SRC),
        "n_weak_ties": len(ties),
        "n_canonical_orbits": len(orbits),
        "total_pairs_covered": 6642,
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
    json_path = EXP_DIR / "hold2_signed3_offset_sa_scan.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
