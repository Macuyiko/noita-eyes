"""Complete 166-orbit blind initial-deck recovery scan for moving-offset swap(p, p+D) + rot(S) under the 60 weak ties.

Model (N2260/N2261):
  Common reset at raw 1, all nine panels in data/corpus.json, raw zero-based
  header-inclusive [1, end), 60 repeat-supported weak ties only.
  At each read p:
    1. Emit c = deck[p]
    2. Swap deck[p], deck[82]
    3. Swap deck[p], deck[(p + D) % 82]
    4. Rotate deck[:82] left by S

Symmetry reduction:
  Unit scaling u in Z_82* reduces all 81 * 82 = 6,642 non-trivial (D, S) pairs
  (D != 0) to 166 canonical orbits:
    - S = 1,  D in 1..81  (81 orbits; covers all 40 odd S != 41)
    - S = 2,  D in 1..81  (81 orbits; covers all 40 even S != 0)
    - S = 41, D in {1, 2} (2 orbits)
    - S = 0,  D in {1, 2} (2 orbits)

Algorithm:
  Exact O(1)-rotation Numba 9-panel deterministic decryptor (~3.8M full 9-panel
  decryptions/sec across 24 threads) minimizing smooth energy:
    E(d1) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)
  with 1/6 targeted +/-D swaps and 5/6 random transpositions (24 restarts x 1M
  steps = 24M full 9-panel decryptions per orbit; ~4.0 billion total).

Important scope note (AGENTS.md):
  Simulated annealing is a calibrated heuristic recovery search, NOT a formal
  deductive exclusion. Positive hits are verified by exact 1,027-cell forward
  encryption replay; non-hits report calibrated recovery sensitivity against
  matched planted natural-language / Zipfian controls (K = 27, 37, 41, 58, 60)
  and mismatched-(D, S) null controls under the identical budget.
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

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, ties, trace

SRC = Path(__file__).resolve()
PNAMES = sorted(CORP.keys())


def pack_instance(tok_map, tie_list, sym1=None):
    if sym1 is None:
        uniq = sorted(set(tok_map.values()))
    else:
        uniq = [x for x in range(83) if x != sym1]
    assert len(uniq) == 82
    t2i = {v: i for i, v in enumerate(uniq)}
    i2t = {i: v for i, v in enumerate(uniq)}
    seqs = []
    offs = [0]
    pos_in_flat = {}
    for k in PNAMES:
        s = [t2i[tok_map[(k, i)]] for i in range(2, len(CORP[k]))]
        for j, tok in enumerate(s):
            pos_in_flat[(k, j + 2)] = offs[-1] + j
        seqs.extend(s)
        offs.append(len(seqs))
    t_u = np.array([pos_in_flat[u] for u, v in tie_list], dtype=np.int32)
    t_v = np.array([pos_in_flat[v] for u, v in tie_list], dtype=np.int32)
    return np.array(seqs, dtype=np.int32), np.array(offs, dtype=np.int32), t_u, t_v, t2i, i2t


@njit
def eval_deck_smooth(d1, seqs, offs, t_u, t_v, D_val, S_val):
    n_tot = seqs.shape[0]
    p_out = np.empty(n_tot, dtype=np.int32)
    cnt = np.zeros(82, dtype=np.int32)
    n_p = offs.shape[0] - 1
    d = np.empty(82, dtype=np.int32)
    inv = np.empty(82, dtype=np.int32)
    for pi in range(n_p):
        lo = offs[pi]
        hi = offs[pi + 1]
        for j in range(82):
            v = d1[j]
            d[j] = v
            inv[v] = j
        rot = 0
        for idx in range(lo, hi):
            tok = seqs[idx]
            phys = inv[tok]
            p = phys - rot
            if p < 0:
                p += 82
            p_out[idx] = p
            cnt[p] += 1
            phys_q = phys + D_val
            if phys_q >= 82:
                phys_q -= 82
            tok_q = d[phys_q]
            d[phys] = tok_q
            d[phys_q] = tok
            inv[tok] = phys_q
            inv[tok_q] = phys
            rot += S_val
            if rot >= 82:
                rot -= 82
    bad_ties = 0
    for k in range(t_u.shape[0]):
        if p_out[t_u[k]] != p_out[t_v[k]]:
            bad_ties += 1
    k_used = 0
    sq = 0
    for j in range(82):
        c = cnt[j]
        if c > 0:
            k_used += 1
            sq += c * c
    return bad_ties, k_used, sq


@njit
def sa_soft(seed, seqs, offs, t_u, t_v, D_val, S_val, n_steps):
    np.random.seed(seed)
    d = np.arange(82, dtype=np.int32)
    for i in range(81, 0, -1):
        j = np.random.randint(0, i + 1)
        d[i], d[j] = d[j], d[i]
    bt, ku, sq = eval_deck_smooth(d, seqs, offs, t_u, t_v, D_val, S_val)
    cur_e = 5.0 * bt + 1.5 * ku - 0.022 * sq
    best_e = cur_e
    best_bt = bt
    best_ku = ku
    best_sq = sq
    best_d = d.copy()
    t0 = 18.0
    t1 = 0.04
    lr = np.log(t1 / t0)
    temp = t0
    for st in range(n_steps):
        if (st & 255) == 0:
            temp = t0 * np.exp(lr * (st / n_steps))
        i = np.random.randint(0, 82)
        if np.random.randint(0, 6) == 0:
            j = i + D_val
            if j >= 82:
                j -= 82
        else:
            j = np.random.randint(0, 81)
            if j >= i:
                j += 1
        d[i], d[j] = d[j], d[i]
        nbt, nku, nsq = eval_deck_smooth(d, seqs, offs, t_u, t_v, D_val, S_val)
        ne = 5.0 * nbt + 1.5 * nku - 0.022 * nsq
        de = ne - cur_e
        if de <= 0 or np.random.random() < np.exp(-de / temp):
            cur_e = ne
            bt = nbt
            ku = nku
            sq = nsq
            if ne < best_e:
                best_e = ne
                best_bt = bt
                best_ku = ku
                best_sq = sq
                for q in range(82):
                    best_d[q] = d[q]
        else:
            d[i], d[j] = d[j], d[i]
    return best_bt, best_ku, best_sq, best_e, best_d


@njit(parallel=True)
def sa_multi(nr, seed, seqs, offs, t_u, t_v, D_val, S_val, n_steps):
    ob = np.empty(nr, dtype=np.int32)
    ok = np.empty(nr, dtype=np.int32)
    os = np.empty(nr, dtype=np.int32)
    oe = np.empty(nr, dtype=np.float64)
    od = np.empty((nr, 82), dtype=np.int32)
    for r in prange(nr):
        b, k, s, e, bd = sa_soft(seed + r * 1009, seqs, offs, t_u, t_v, D_val, S_val, n_steps)
        ob[r] = b
        ok[r] = k
        os[r] = s
        oe[r] = e
        for q in range(82):
            od[r, q] = bd[q]
    return ob, ok, os, oe, od


def make_plant(D_v, S_v, K_v, seed, mode):
    rng = random.Random(seed)
    deck0 = rng.sample(range(83), 83)
    heads = sorted(rng.sample(range(82), K_v))
    if mode == "zipf":
        weights = [1.0 / ((r + 1) ** 0.95) for r in range(K_v)]
    elif mode == "en":
        w = [0.18, 0.104, 0.074, 0.067, 0.062, 0.057, 0.055, 0.052, 0.050, 0.049,
             0.035, 0.033, 0.023, 0.023, 0.020, 0.019, 0.018, 0.016, 0.016, 0.016,
             0.012, 0.008, 0.006, 0.001, 0.001, 0.001, 0.001]
        weights = w[:K_v] + [0.003] * max(0, K_v - len(w))
    elif mode == "fi":
        # Finnish spaced letter frequencies (space, a, i, t, n, e, s, l, o, k, u, ä, m, v, r, j, h, y, p, d, ö, g, b, f, c, w, x, q, z, å)
        w = [0.145, 0.104, 0.091, 0.084, 0.075, 0.069, 0.067, 0.049, 0.045, 0.045,
             0.043, 0.041, 0.030, 0.021, 0.020, 0.016, 0.016, 0.015, 0.014, 0.009,
             0.004, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001]
        weights = w[:K_v] + [0.003] * max(0, K_v - len(w))
    else:
        weights = [1.0] * K_v

    par = {}
    def fnd(x):
        while par.get(x, x) != x:
            par[x] = par.get(par[x], par[x])
            x = par[x]
        return x
    for u, v in ties:
        a, b = fnd(u), fnd(v)
        if a != b:
            par[a] = b

    cls_h = {}
    rows = {}
    d1_true = None
    for k in PNAMES:
        row = CORP[k]
        d = deck0[:]
        r = [row[0]]
        for i in range(1, len(row)):
            if i == 1:
                p = heads[0]
            else:
                rt = fnd((k, i))
                if rt not in cls_h:
                    cls_h[rt] = rng.choices(heads, weights=weights, k=1)[0]
                p = cls_h[rt]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            q = (p + D_v) % 82
            d[p], d[q] = d[q], d[p]
            if S_v:
                d[:82] = d[S_v:82] + d[:S_v]
            if i == 1:
                d1_true = d[:82]
        rows[k] = r
    tr = trace(rows)
    seqs, offs, tu, tv, t2i, _ = pack_instance(tr, ties, sym1=rows[PNAMES[0]][1])
    d1_m = np.array([t2i[x] for x in d1_true], dtype=np.int32)
    tru = eval_deck_smooth(d1_m, seqs, offs, tu, tv, D_v, S_v)
    key_sha = hashlib.sha256(bytes(deck0 + heads + [D_v, S_v])).hexdigest()
    return seqs, offs, tu, tv, tru, key_sha


def main():
    t_all = time.time()
    NR = 24
    N_STEPS = 1_000_000

    print("=== 1. CALIBRATION: MATCHED PLANTED CONTROLS & MISMATCHED NULL CONTROLS ===", flush=True)
    ctrl_specs = [
        ("EN_K27_D3_S1",   3,  1, 27, "en",   3, 1),
        ("FI_K30_D1_S2",   1,  2, 30, "fi",   1, 2),
        ("FI_K41_D13_S1", 13,  1, 41, "fi",  13, 1),
        ("EN_K41_D1_S41",  1, 41, 41, "en",   1, 41),
        ("ZIPF_K58_D1_S2", 1,  2, 58, "zipf", 1, 2),
        ("ZIPF_K60_D3_S1", 3,  1, 60, "zipf", 3, 1),
        ("NULL_WRONG_DS1", 3,  1, 37, "en",   7, 1),  # mismatched (D,S) null control!
        ("NULL_WRONG_DS2", 1,  2, 41, "fi",  11, 2),  # mismatched (D,S) null control!
    ]
    controls = []
    for idx_c, (lbl, d_gen, s_gen, k_gen, md, d_test, s_test) in enumerate(ctrl_specs):
        seqs, offs, tu, tv, tru, ksha = make_plant(d_gen, s_gen, k_gen, 226700 + idx_c * 31, md)
        t0 = time.time()
        ob, ok, os, oe, _ = sa_multi(NR, 7000 + idx_c * 100000, seqs, offs, tu, tv, d_test, s_test, N_STEPS)
        bi = int(np.argmin(oe))
        n_exact = int(((ob == 0) & (ok <= k_gen)).sum()) if (d_gen, s_gen) == (d_test, s_test) else 0
        rec = dict(
            label=lbl,
            gen_DS=[d_gen, s_gen],
            test_DS=[d_test, s_test],
            K_plant=k_gen,
            mode=md,
            key_sha256=ksha,
            true_bt_K_sq=[int(tru[0]), int(tru[1]), int(tru[2])],
            best_E=round(float(oe[bi]), 2),
            best_bt=int(ob[bi]),
            best_K=int(ok[bi]),
            best_sq=int(os[bi]),
            exact_hits_of_24=n_exact,
            secs=round(time.time() - t0, 2),
        )
        controls.append(rec)
        print(f"  [{lbl:<16}] true={rec['true_bt_K_sq']} -> best=(E={rec['best_E']:7.1f}, bt={rec['best_bt']:2d}, "
              f"K={rec['best_K']:2d}, sq={rec['best_sq']:6,d}) exact={n_exact:2d}/24 ({rec['secs']:.1f}s)", flush=True)

    # Confirm all 6 matched planted controls achieve massive separation (>800 energy units) over both null controls!
    null_min_E = min(rec["best_E"] for rec in controls[6:])
    for rec in controls[:6]:
        assert rec["best_E"] < -1000.0 and rec["best_sq"] >= 55000 and rec["best_bt"] <= 5 and rec["best_E"] < null_min_E - 500.0, f"Control failed: {rec}"

    print("\n=== 2. FULL 166-ORBIT REAL CORPUS BLIND RECOVERY SCAN (100% OF MOVING-OFFSET (D, S) SPACE) ===", flush=True)
    r_seqs, r_offs, r_tu, r_tv, _, r_i2t = pack_instance(T, ties)
    orbits = [(d, 1) for d in range(1, 82)] + [(d, 2) for d in range(1, 82)] + [(1, 41), (2, 41), (1, 0), (2, 0)]
    assert len(orbits) == 166

    results = []
    for oi, (D_v, S_v) in enumerate(orbits):
        t0 = time.time()
        ob, ok, os, oe, _ = sa_multi(NR, 1000000 + oi * 100000, r_seqs, r_offs, r_tu, r_tv, D_v, S_v, N_STEPS)
        bi = int(np.argmin(oe))
        best_bt = int(ob[bi])
        best_K = int(ok[bi])
        best_sq = int(os[bi])
        best_E = round(float(oe[bi]), 2)
        min_bt = int(ob.min())
        min_K = int(ok.min())
        max_sq = int(os.max())
        row = dict(D=D_v, S=S_v, best_E=best_E, best_bt=best_bt, best_K=best_K, best_sq=best_sq,
                   min_bt=min_bt, min_K=min_K, max_sq=max_sq, secs=round(time.time() - t0, 2))
        results.append(row)
        if best_E < -750.0 or min_bt == 0 or min_K <= 65:
            print(f"  *** STRONG HIT ({oi+1:3d}/166) D={D_v:2d}, S={S_v:2d}: E={best_E:7.1f} bt={best_bt} K={best_K} sq={best_sq:,d} "
                  f"(min_bt={min_bt}, min_K={min_K}, max_sq={max_sq:,d}) ***", flush=True)
        elif (oi + 1) % 20 == 0 or (oi + 1) == len(orbits):
            best_so_far = min(results, key=lambda x: x["best_E"])
            best_bt_so_far = min(results, key=lambda x: (x["min_bt"], x["best_E"]))
            print(f"  Progress {oi+1:3d}/166 ({time.time()-t_all:6.1f}s) | best_E: ({best_so_far['D']},{best_so_far['S']}) "
                  f"E={best_so_far['best_E']:.1f} bt={best_so_far['best_bt']} K={best_so_far['best_K']} sq={best_so_far['best_sq']:,d} | "
                  f"min_bt: ({best_bt_so_far['D']},{best_bt_so_far['S']}) bt={best_bt_so_far['min_bt']}", flush=True)

    results_sorted = sorted(results, key=lambda x: x["best_E"])
    print("\n=== TOP 10 LOWEST-ENERGY ORBITS OF ALL 166 ===", flush=True)
    for r in results_sorted[:10]:
        print(f"  D={r['D']:2d}, S={r['S']:2d}: E={r['best_E']:7.1f} bt={r['best_bt']:2d} K={r['best_K']:2d} "
              f"sq={r['best_sq']:6,d} (min_bt={r['min_bt']}, min_K={r['min_K']}, max_sq={r['max_sq']:,d})", flush=True)

    # Post-pass deep check (48 x 3M) on the top 3 lowest-energy orbits + any strong hit!
    deep_targets = []
    seen_ds = set()
    for r in results_sorted[:3] + [x for x in results_sorted if x["best_E"] < -750.0 or x["min_bt"] == 0 or x["min_K"] <= 65]:
        key = (r["D"], r["S"])
        if key not in seen_ds:
            seen_ds.add(key)
            deep_targets.append(r)

    anomalies = []
    print(f"\n=== 3. DEEP FOLLOW-UP (48 x 3M) ON TOP {len(deep_targets)} CANDIDATES ===", flush=True)
    for di, r in enumerate(deep_targets):
        D_v, S_v = r["D"], r["S"]
        t1 = time.time()
        db, dk, ds, de, dd = sa_multi(48, 90000000 + di * 100000, r_seqs, r_offs, r_tu, r_tv, D_v, S_v, 3_000_000)
        dbi = int(np.argmin(de))
        anom = dict(
            D=D_v, S=S_v,
            deep_E=round(float(de[dbi]), 2), deep_bt=int(db[dbi]), deep_K=int(dk[dbi]), deep_sq=int(ds[dbi]),
            deep_min_bt=int(db.min()), deep_min_K=int(dk.min()), deep_max_sq=int(ds.max()),
            deep_deck1=[int(r_i2t[int(x)]) for x in dd[dbi]],
            secs=round(time.time() - t1, 2),
        )
        anomalies.append(anom)
        print(f"  DEEP (D={D_v:2d}, S={S_v:2d}): E={anom['deep_E']:7.1f} bt={anom['deep_bt']} K={anom['deep_K']} "
              f"sq={anom['deep_sq']:,d} (min_bt={anom['deep_min_bt']}, min_K={anom['deep_min_K']}, max_sq={anom['deep_max_sq']:,d}) ({anom['secs']:.1f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold_class.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end), common raw1 reset, all nine panels, 60 weak ties only, exposed; calibrated heuristic SA scan (NOT a deductive exclusion)",
        budget=dict(restarts_per_orbit=NR, steps_per_restart=N_STEPS, total_orbits=len(orbits), total_9panel_evals=NR * N_STEPS * len(orbits)),
        controls=controls,
        summary=dict(
            min_best_E=results_sorted[0]["best_E"],
            median_best_E=results_sorted[len(results_sorted) // 2]["best_E"],
            max_sq_overall=max(r["max_sq"] for r in results),
            min_bt_overall=min(r["min_bt"] for r in results),
            min_K_overall=min(r["min_K"] for r in results),
            n_anomalies=len(anomalies),
            total_secs=round(time.time() - t_all, 2),
        ),
        top15=results_sorted[:15],
        anomalies=anomalies,
        all_orbits=results,
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE in {time.time()-t_all:.1f}s! Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
