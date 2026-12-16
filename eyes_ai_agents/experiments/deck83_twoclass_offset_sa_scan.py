"""Complete 83-orbit blind joint (deck0, trig[0..82]) SA recovery scan for Arbitrary
Two-Class 83-Card Moving-Swap + Rotation ciphers (NO hidden card!) under the 60 weak ties:
  emit c = deck[p]; if p in T_sub: swap(deck[p], deck[(p + D) % 83]); rot(deck, S).

Model (NO hidden card, prime-83 active deck):
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (hold2_offset.ties). No language, head-layout, class-size, or
  extra alignment assumptions.
  An arbitrary unknown subset T_sub subset 0..82 (all 2^83 subsets: single-trigger,
  vowels, consonants, digits, guarded S=41/42 + sparse swaps, Naugam-style 2-class,
  or full unconditional swap) triggers swap(p, (p + D) % 83) before rot(deck, S).

Exact Prime-83 Symmetry Reduction (all 6,806 * 2^83 = 6.58e28 ciphers):
  Because 83 is prime, unit scaling u in Z_83* maps T_sub -> u * T_sub (still an
  arbitrary subset of 0..82) and collapses all 6,806 non-trivial (D, S) pairs
  losslessly to 83 canonical orbits:
    - S != 0, D != 0 (6,724 pairs): 82 canonical orbits (D in 1..82, S = 1)
    - S == 0, D != 0 (82 pairs):     1 canonical orbit  (D = 1, S = 0)

Algorithm:
  Exact O(1)-rotation Numba raw-83 9-panel decryptor jointly optimizing both the
  83-card initial deck d0 and the 83-bit trigger vector trig[0..82] minimizing:
    E(d0, trig) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)
  Budget: 24 restarts x 1M steps = 24M evals/orbit (1.992B across 83 orbits),
  plus 48 x 3M deep follow-up on top 3 orbits and any anomaly (best_E < -1050 or
  (min_bt == 0 and min_K <= 70)). Any strong zero-tie hit is independently verified
  by 1,027-cell raw forward encryption replay.

Scope note (AGENTS.md):
  Calibrated heuristic recovery scan, NOT a formal deductive exclusion.
  Calibrated under the identical 24 x 1M budget against 6 matched Zipfian plants
  (K = 26..60, 1..25 unknown triggers, guarded & arbitrary layouts) and 2 nulls.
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

from hold2_offset import C, D as CORP, file as RELATIONS_FILE, ties
from hold2_offset_sa_scan import PNAMES
from hold2_single_trig_offset_sa_scan import make_zipf_pts
from deck83_offset_sa_scan import pack_raw83

SRC = Path(__file__).resolve()


def enc_d83_twoclass(pts, deck0, heads, trig_set, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            if p in trig_set:
                q = (p + D_val) % 83
                d[p], d[q] = d[q], d[p]
            d[:] = d[S_val:83] + d[:S_val]
        rows[k] = r
    return rows


@njit
def eval_d83_twoclass(d0, trig, seqs, offs, t_u, t_v, D_val, S_val):
    n_tot = seqs.shape[0]
    p_out = np.empty(n_tot, dtype=np.int32)
    cnt = np.zeros(83, dtype=np.int32)
    n_p = offs.shape[0] - 1
    d = np.empty(83, dtype=np.int32)
    inv = np.empty(83, dtype=np.int32)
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
            p = phys - rot
            if p < 0:
                p += 83
            p_out[idx] = p
            cnt[p] += 1
            if trig[p] != 0:
                phys_q = phys + D_val
                if phys_q >= 83:
                    phys_q -= 83
                other = d[phys_q]
                d[phys] = other
                d[phys_q] = c
                inv[other] = phys
                inv[c] = phys_q
            rot += S_val
            if rot >= 83:
                rot -= 83
    bt = 0
    for j in range(t_u.shape[0]):
        if p_out[t_u[j]] != p_out[t_v[j]]:
            bt += 1
    K = 0
    sq = 0
    for j in range(83):
        c = cnt[j]
        if c > 0:
            K += 1
            sq += c * c
    return 5.0 * bt + 1.5 * K - 0.022 * sq, bt, K, sq


@njit(parallel=True)
def run_sa_d83_twoclass(seqs, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed_base):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_decks = np.empty((n_restarts, 83), dtype=np.int32)
    best_trigs = np.empty((n_restarts, 83), dtype=np.int8)
    for r in prange(n_restarts):
        st = np.uint64(seed_base + r * 1000003 + 1234567)
        d0 = np.arange(83, dtype=np.int32)
        b_d0 = np.empty(83, dtype=np.int32)
        for i in range(82, 0, -1):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            j = np.int64(st % np.uint64(i + 1))
            tmp = d0[i]
            d0[i] = d0[j]
            d0[j] = tmp
        trig = np.zeros(83, dtype=np.int8)
        b_tr = np.zeros(83, dtype=np.int8)
        thresh = (r % 6) * 15 + 5
        for i in range(83):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            if int(st % np.uint64(100)) < thresh:
                trig[i] = 1
        cur_E, cur_bt, cur_K, cur_sq = eval_d83_twoclass(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
        b_E, b_bt, b_K, b_sq = cur_E, cur_bt, cur_K, cur_sq
        for q in range(83):
            b_d0[q] = d0[q]
            b_tr[q] = trig[q]
        T0 = 40.0
        T1 = 0.25
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        for step in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = int(st % np.uint64(10))
            if mv < 3:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                pb = np.int64(st % np.uint64(83))
                trig[pb] = 1 - trig[pb]
                nE, nbt, nK, nsq = eval_d83_twoclass(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
                dE = nE - cur_E
                accept = dE <= 0.0
                if not accept:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    u = np.float64(st & np.uint64(0xFFFFFFFF)) / 4294967296.0
                    if u < np.exp(-dE / temp):
                        accept = True
                if accept:
                    cur_E, cur_bt, cur_K, cur_sq = nE, nbt, nK, nsq
                    if nE < b_E:
                        b_E, b_bt, b_K, b_sq = nE, nbt, nK, nsq
                        for q in range(83):
                            b_d0[q] = d0[q]
                            b_tr[q] = trig[q]
                else:
                    trig[pb] = 1 - trig[pb]
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                i = np.int64(st % np.uint64(83))
                if mv == 3:
                    j = (i + D_val) % 83
                else:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    j = np.int64(st % np.uint64(82))
                    if j >= i:
                        j += 1
                tmp = d0[i]
                d0[i] = d0[j]
                d0[j] = tmp
                nE, nbt, nK, nsq = eval_d83_twoclass(d0, trig, seqs, offs, t_u, t_v, D_val, S_val)
                dE = nE - cur_E
                accept = dE <= 0.0
                if not accept:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    u = np.float64(st & np.uint64(0xFFFFFFFF)) / 4294967296.0
                    if u < np.exp(-dE / temp):
                        accept = True
                if accept:
                    cur_E, cur_bt, cur_K, cur_sq = nE, nbt, nK, nsq
                    if nE < b_E:
                        b_E, b_bt, b_K, b_sq = nE, nbt, nK, nsq
                        for q in range(83):
                            b_d0[q] = d0[q]
                            b_tr[q] = trig[q]
                else:
                    tmp = d0[i]
                    d0[i] = d0[j]
                    d0[j] = tmp
            temp *= ratio
        best_Es[r] = b_E
        best_bts[r] = b_bt
        best_Ks[r] = b_K
        best_sqs[r] = b_sq
        for q in range(83):
            best_decks[r, q] = b_d0[q]
            best_trigs[r, q] = b_tr[q]
    return best_Es, best_bts, best_Ks, best_sqs, best_decks, best_trigs


def verify_d83_2c_1027(deck0, trig_bits, D_v, S_v):
    trig_set = {p for p, b in enumerate(trig_bits) if b}
    p_by_panel = {}
    used = set()
    total = 0
    for k in PNAMES:
        d = list(deck0)
        ps = []
        ct = []
        for c in CORP[k][1:]:
            p = d.index(c)
            ps.append(p)
            used.add(p)
            ct.append(d[p])
            if p in trig_set:
                q = (p + D_v) % 83
                d[p], d[q] = d[q], d[p]
            d[:] = d[S_v:83] + d[:S_v]
        assert ct == CORP[k][1:]
        p_by_panel[k] = ps
        total += len(ct)
    for (k1, i1), (k2, i2) in ties:
        assert p_by_panel[k1][i1 - 1] == p_by_panel[k2][i2 - 1]
    assert total == 1027
    return dict(
        K_verified=len(used), n_trig_active=len(trig_set & used),
        total_cells=total, deck0_sha256=hashlib.sha256(bytes(deck0)).hexdigest(),
    )


def main():
    t_all = time.time()
    print("=== 1. Calibrated Joint (d0, trig[0..82]) SA Controls (6 Matched Plants + 2 Nulls, 24x1M) ===", flush=True)
    ctrl_specs = [
        ("D83_2C_K26_5TR",  26,  5,  1, 41, True,  None),
        ("D83_2C_K30_1TR",  30,  1,  1, 41, True,  None),
        ("D83_2C_K41_8TR",  41,  8,  1, 41, True,  None),
        ("D83_2C_K41_20TR", 41, 20, 55, 14, True,  None),
        ("D83_2C_K58_15TR", 58, 15, 33,  8, False, None),
        ("D83_2C_K60_25TR", 60, 25, 17,  1, False, None),
        ("NULL_WRONG_D29",  41, 20, 55, 14, True,  29),
        ("NULL_WRONG_S0",   41, 20, 55, 14, True,  -1),
    ]
    controls = []
    for label, K, n_tr, D_v, S_v, contig, ov_D in ctrl_specs:
        seed = 227400 + K * 10 + n_tr + D_v
        pts = make_zipf_pts(K, seed)
        rng = random.Random(seed)
        deck0 = rng.sample(range(83), 83)
        heads = list(range(K)) if contig else rng.sample(range(83), K)
        trig_set = set(rng.sample(heads, n_tr))
        rows = enc_d83_twoclass(pts, deck0, heads, trig_set, D_v, S_v)
        seqs, offs, t_u, t_v = pack_raw83(rows, ties)
        if ov_D == -1:
            D_can, S_can = 1, 0
        else:
            u = pow(S_v, -1, 83)
            D_can = (u * D_v) % 83 if ov_D is None else ov_D
            S_can = 1
        t0 = time.time()
        Es, bts, Ks, sqs, _, _ = run_sa_d83_twoclass(seqs, offs, t_u, t_v, D_can, S_can, 24, 1000000, 810000 + seed)
        bi = int(np.argmin(Es))
        rec = dict(
            label=label, K_plant=K, n_trig_plant=n_tr, D_plant=D_v, S_plant=S_v,
            D_eval=D_can, S_eval=S_can,
            best_E=round(float(Es[bi]), 2), bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)),
            key_sha256=hashlib.sha256(bytes(deck0 + heads + sorted(trig_set) + [D_v, S_v])).hexdigest(),
            secs=round(time.time() - t0, 2),
        )
        controls.append(rec)
        print(f"  {label:18s} (D_ev={D_can:2d},S={S_can}): best_E={rec['best_E']:8.2f}, "
              f"bt={rec['bt']:2d} (min {rec['min_bt']:2d}), K={rec['K']:2d}, sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    print("\n=== 2. Complete 83-Orbit Blind Joint (d0, trig[0..82]) SA Scan on Real Corpus (24x1M = 1.992B evals) ===", flush=True)
    seqs, offs, t_u, t_v = pack_raw83(CORP, ties)
    orbits = [(D_v, 1) for D_v in range(1, 83)] + [(1, 0)]
    assert len(orbits) == 83
    orbit_results = []
    for idx, (D_v, S_v) in enumerate(orbits):
        t0 = time.time()
        Es, bts, Ks, sqs, _, _ = run_sa_d83_twoclass(seqs, offs, t_u, t_v, D_v, S_v, 24, 1000000, 300000 + idx * 100)
        bi = int(np.argmin(Es))
        rec = dict(
            D=D_v, S=S_v,
            best_E=round(float(Es[bi]), 2),
            bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)), max_sq=int(np.max(sqs)),
            secs=round(time.time() - t0, 2),
        )
        orbit_results.append(rec)
        if rec["best_E"] < -950.0 or (rec["min_bt"] == 0 and rec["min_K"] <= 75) or (idx + 1) % 10 == 0 or (idx + 1) == len(orbits):
            print(f"  [{idx+1:2d}/83] (D={D_v:2d}, S={S_v}): best_E={rec['best_E']:8.2f}, "
                  f"bt={rec['bt']:2d} (min {rec['min_bt']:2d}), K={rec['K']:2d} (min {rec['min_K']:2d}), "
                  f"sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    ranked = sorted(orbit_results, key=lambda r: r["best_E"])
    top_targets = []
    seen_ds = set()
    for r in ranked[:3]:
        seen_ds.add((r["D"], r["S"]))
        top_targets.append((r["D"], r["S"]))
    for r in orbit_results:
        if (r["best_E"] < -1050.0 or (r["min_bt"] == 0 and r["min_K"] <= 70)) and (r["D"], r["S"]) not in seen_ds:
            seen_ds.add((r["D"], r["S"]))
            top_targets.append((r["D"], r["S"]))

    print(f"\n=== 3. Deep Follow-Up (48 x 3M steps) on Top {len(top_targets)} Orbits: {top_targets} ===", flush=True)
    deep_results = []
    for D_v, S_v in top_targets:
        t0 = time.time()
        Es, bts, Ks, sqs, decks, trigs = run_sa_d83_twoclass(seqs, offs, t_u, t_v, D_v, S_v, 48, 3000000, 930000 + D_v * 10 + S_v)
        bi = int(np.argmin(Es))
        rec = dict(
            D=D_v, S=S_v,
            best_E=round(float(Es[bi]), 2),
            bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)), max_sq=int(np.max(sqs)),
            secs=round(time.time() - t0, 2),
        )
        if rec["min_bt"] == 0:
            bi0 = int(np.argmin(np.where(bts == 0, Es, 1e9)))
            d0_l = [int(x) for x in decks[bi0]]
            tr_l = [int(x) for x in trigs[bi0]]
            rec["zero_tie_E"] = round(float(Es[bi0]), 2)
            rec["zero_tie_K"] = int(Ks[bi0])
            rec["zero_tie_sq"] = int(sqs[bi0])
            rec["verified_1027"] = verify_d83_2c_1027(d0_l, tr_l, D_v, S_v)
        deep_results.append(rec)
        print(f"  DEEP (D={D_v:2d}, S={S_v}): best_E={rec['best_E']:8.2f}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d} (min {rec['min_K']:2d}), sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    all_E = [r["best_E"] for r in orbit_results]
    summary = dict(
        orbits_scanned=len(orbit_results),
        total_ciphers_represented="6,806 * 2^83 = 6.58e28",
        total_evals_billions=round((len(orbit_results) * 24 * 1000000 + len(deep_results) * 48 * 3000000) / 1e9, 3),
        min_best_E=min(all_E),
        median_best_E=round(float(np.median(all_E)), 2),
        min_bt_across_83=min(r["min_bt"] for r in orbit_results),
        min_K_across_83=min(r["min_K"] for r in orbit_results),
        max_sq_across_83=max(r["max_sq"] for r in orbit_results),
        top5_orbits=ranked[:5],
        deep_results=deep_results,
        total_secs=round(time.time() - t_all, 2),
    )
    print(f"\nSUMMARY: min_best_E={summary['min_best_E']}, median={summary['median_best_E']}, "
          f"min_bt={summary['min_bt_across_83']}, min_K={summary['min_K_across_83']}, "
          f"max_sq={summary['max_sq_across_83']} ({summary['total_secs']:.1f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "deck83_offset_sa_scan.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end) (1027 body cells), common raw1 reset, all nine exposed panels, 60 weak ties only, NO hidden card; arbitrary two-class 83-card moving swaps (if p in T_sub: swap(p,(p+D)%83); rot(S)) across all 83 canonical orbits x 2^83 trigger subsets",
        controls=controls,
        summary=summary,
        orbit_results=orbit_results,
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
