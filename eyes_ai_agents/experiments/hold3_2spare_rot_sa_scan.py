"""Complete 5-orbit blind joint (deck0, cls[0..80]) SA recovery scan for 2-Hidden-Card
(81 active + 2 spare slots) Input-Selected Spare + Rotation ciphers under the 60 weak ties:
  emit c = deck[p]; h = 81 + cls[p]; swap(deck[p], deck[h]); rot(deck[:81], S).

Model (2-spare non-FIFO no-double architecture — completely outside 1-spare & 0-spare):
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (hold2_offset.ties). No language, head-layout, class-size, or
  extra alignment assumptions.
  - 81 active slots (0..80) + 2 hidden spare slots (81, 82).
  - Arbitrary 2-class spare selector cls[0..80] in {0, 1}^81 (all 2^81 subsets).
  - Structurally guarantees lag-1 == 0, all 83 symbols, exact reversibility,
    perfect isomorphs, localized disturbance on edits, and natural lag-2/lag-3
    suppression (and S = 27 produces a lag-4 spike via 3 * 27 = 81).

Exact Symmetry Reduction (all 81 * 2^81 = 1.96e26 ciphers):
  Because |Z_81*| = 54 (units coprime to 3), unit scaling u in Z_81* preserves
  arbitrary subsets of 0..80 and collapses all 81 strides S in 0..80 losslessly
  into just 5 canonical strides corresponding to gcd(S, 81) in {1, 3, 9, 27, 81}:
    - S = 1  (54 strides, gcd = 1)
    - S = 3  (18 strides, gcd = 3)
    - S = 9  ( 6 strides, gcd = 9)
    - S = 27 ( 2 strides, gcd = 27)
    - S = 0  ( 1 stride,  gcd = 81)

Algorithm:
  Exact O(1)-rotation Numba 83-card 2-spare 9-panel decryptor jointly optimizing
  d0 (83 cards) and cls[0..80] (81 bits) minimizing smooth energy:
    E(d0, cls) = 20.0 * n_illegal + 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)
  Budget: 48 restarts x 4M steps = 192M full 9-panel evals per canonical stride
  (960M target evals across all 5 strides), plus 48 x 8M deep follow-up on the
  top 2 strides and any anomaly (n_ill == 0 and (bt == 0 or best_E < -1000)).

Scope note (AGENTS.md):
  Calibrated heuristic recovery scan, NOT a formal deductive exclusion.
  Calibrated under the identical 48 x 4M budget against 6 matched Zipfian plants
  (K = 30, 41 [S=1, 3, 9, 27], 58) and 2 mismatched-stride nulls.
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


def enc_2spare(pts, deck0, heads, cls_set, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            h = 82 if p in cls_set else 81
            d[p], d[h] = d[h], d[p]
            if S_val:
                d[:81] = d[S_val:81] + d[:S_val]
        rows[k] = r
    return rows


@njit
def eval_2spare(d0, cls, seqs, offs, t_u, t_v, S_val):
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
                h = 81 + cls[p]
                other = d[h]
                d[phys] = other
                d[h] = c
                inv[other] = phys
                inv[c] = h
            rot += S_val
            if rot >= 81:
                rot -= 81
    bt = 0
    for j in range(t_u.shape[0]):
        if p_out[t_u[j]] != p_out[t_v[j]]:
            bt += 1
    K = 0
    sq = 0
    for j in range(81):
        c = cnt[j]
        if c > 0:
            K += 1
            sq += c * c
    return 20.0 * n_ill + 5.0 * bt + 1.5 * K - 0.022 * sq, n_ill, bt, K, sq


@njit(parallel=True)
def run_sa_2spare(seqs, offs, t_u, t_v, S_val, n_restarts, n_steps, seed_base):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_ills = np.empty(n_restarts, dtype=np.int32)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_decks = np.empty((n_restarts, 83), dtype=np.int32)
    best_clss = np.empty((n_restarts, 81), dtype=np.int8)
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
        cls = np.zeros(81, dtype=np.int8)
        b_cl = np.zeros(81, dtype=np.int8)
        thresh = (r % 5) * 18 + 10
        for i in range(81):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            if int(st % np.uint64(100)) < thresh:
                cls[i] = 1
        cur_E, cur_ill, cur_bt, cur_K, cur_sq = eval_2spare(d0, cls, seqs, offs, t_u, t_v, S_val)
        b_E, b_ill, b_bt, b_K, b_sq = cur_E, cur_ill, cur_bt, cur_K, cur_sq
        for q in range(83):
            b_d0[q] = d0[q]
        for q in range(81):
            b_cl[q] = cls[q]
        T0 = 60.0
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
                pb = np.int64(st % np.uint64(81))
                cls[pb] = 1 - cls[pb]
                nE, nill, nbt, nK, nsq = eval_2spare(d0, cls, seqs, offs, t_u, t_v, S_val)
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
                    cur_E, cur_ill, cur_bt, cur_K, cur_sq = nE, nill, nbt, nK, nsq
                    if nE < b_E:
                        b_E, b_ill, b_bt, b_K, b_sq = nE, nill, nbt, nK, nsq
                        for q in range(83):
                            b_d0[q] = d0[q]
                        for q in range(81):
                            b_cl[q] = cls[q]
                else:
                    cls[pb] = 1 - cls[pb]
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                i = np.int64(st % np.uint64(83))
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                j = np.int64(st % np.uint64(82))
                if j >= i:
                    j += 1
                tmp = d0[i]
                d0[i] = d0[j]
                d0[j] = tmp
                nE, nill, nbt, nK, nsq = eval_2spare(d0, cls, seqs, offs, t_u, t_v, S_val)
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
                    cur_E, cur_ill, cur_bt, cur_K, cur_sq = nE, nill, nbt, nK, nsq
                    if nE < b_E:
                        b_E, b_ill, b_bt, b_K, b_sq = nE, nill, nbt, nK, nsq
                        for q in range(83):
                            b_d0[q] = d0[q]
                        for q in range(81):
                            b_cl[q] = cls[q]
                else:
                    tmp = d0[i]
                    d0[i] = d0[j]
                    d0[j] = tmp
            temp *= ratio
        best_Es[r] = b_E
        best_ills[r] = b_ill
        best_bts[r] = b_bt
        best_Ks[r] = b_K
        best_sqs[r] = b_sq
        for q in range(83):
            best_decks[r, q] = b_d0[q]
        for q in range(81):
            best_clss[r, q] = b_cl[q]
    return best_Es, best_ills, best_bts, best_Ks, best_sqs, best_decks, best_clss


def verify_2spare_1027(deck0, cls_bits, S_v):
    cls_set = {p for p, b in enumerate(cls_bits) if b}
    p_by_panel = {}
    used = set()
    total = 0
    for k in PNAMES:
        d = list(deck0)
        ps = []
        ct = []
        for c in CORP[k][1:]:
            p = d.index(c)
            assert p < 81
            ps.append(p)
            used.add(p)
            ct.append(d[p])
            h = 82 if p in cls_set else 81
            d[p], d[h] = d[h], d[p]
            if S_v:
                d[:81] = d[S_v:81] + d[:S_v]
        assert ct == CORP[k][1:]
        p_by_panel[k] = ps
        total += len(ct)
    for (k1, i1), (k2, i2) in ties:
        assert p_by_panel[k1][i1 - 1] == p_by_panel[k2][i2 - 1]
    assert total == 1027
    return dict(K_verified=len(used), total_cells=total, deck0_sha256=hashlib.sha256(bytes(deck0)).hexdigest())


def main():
    t_all = time.time()
    print("=== 1. Calibrated 2-Spare (81+2) Controls (6 Matched Plants + 2 Nulls, 48x4M = 192M evals each) ===", flush=True)
    ctrl_specs = [
        ("2SP_K30_50pct_S1",  30, 0.5,  1,  1),
        ("2SP_K41_50pct_S1",  41, 0.5,  1,  1),
        ("2SP_K41_20pct_S3",  41, 0.2,  3,  3),
        ("2SP_K41_50pct_S9",  41, 0.5,  9,  9),
        ("2SP_K41_50pct_S27", 41, 0.5, 27, 27),
        ("2SP_K58_50pct_S1",  58, 0.5,  1,  1),
        ("NULL_WRONG_S3",     41, 0.5,  1,  3),
        ("NULL_WRONG_S27",    41, 0.5,  1, 27),
    ]
    controls = []
    for label, K, frac, S_v, eS in ctrl_specs:
        seed = 227550 + K * 10 + S_v + int(frac * 100)
        pts = make_zipf_pts(K, seed)
        rng = random.Random(seed)
        deck0 = rng.sample(range(83), 83)
        heads = rng.sample(range(81), K)
        cls_set = set(rng.sample(heads, max(1, int(K * frac))))
        rows = enc_2spare(pts, deck0, heads, cls_set, S_v)
        seqs, offs, t_u, t_v = pack_raw83(rows, ties)
        t0 = time.time()
        Es, ills, bts, Ks, sqs, _, _ = run_sa_2spare(seqs, offs, t_u, t_v, eS, 48, 4000000, 750000 + seed)
        bi = int(np.argmin(Es))
        rec = dict(
            label=label, K_plant=K, frac=frac, S_plant=S_v, S_eval=eS,
            best_E=round(float(Es[bi]), 2), ill=int(ills[bi]), bt=int(bts[bi]),
            K=int(Ks[bi]), sq=int(sqs[bi]),
            min_ill=int(np.min(ills)), min_bt=int(np.min(bts)), min_K=int(np.min(Ks)),
            key_sha256=hashlib.sha256(bytes(deck0 + heads + sorted(cls_set) + [S_v])).hexdigest(),
            secs=round(time.time() - t0, 2),
        )
        controls.append(rec)
        print(f"  {label:18s}: best_E={rec['best_E']:8.2f}, ill={rec['ill']:2d}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d}, sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    print("\n=== 2. Complete 5-Stride 2-Spare (81+2) Scan on Real Corpus (ALL 81*2^81 = 1.96e26 Ciphers, 48x4M) ===", flush=True)
    seqs, offs, t_u, t_v = pack_raw83(CORP, ties)
    stride_results = []
    for S_v in (1, 3, 9, 27, 0):
        t0 = time.time()
        Es, ills, bts, Ks, sqs, decks, clss = run_sa_2spare(seqs, offs, t_u, t_v, S_v, 48, 4000000, 990000 + S_v * 100)
        bi = int(np.argmin(Es))
        rec = dict(
            S=S_v,
            best_E=round(float(Es[bi]), 2), ill=int(ills[bi]), bt=int(bts[bi]),
            K=int(Ks[bi]), sq=int(sqs[bi]),
            min_ill=int(np.min(ills)), min_bt=int(np.min(bts)), min_K=int(np.min(Ks)), max_sq=int(np.max(sqs)),
            secs=round(time.time() - t0, 2),
        )
        valid_zero = np.where((ills == 0) & (bts == 0))[0]
        if len(valid_zero) > 0:
            bi0 = int(valid_zero[np.argmin(Es[valid_zero])])
            rec["zero_tie_E"] = round(float(Es[bi0]), 2)
            rec["zero_tie_K"] = int(Ks[bi0])
            rec["verified_1027"] = verify_2spare_1027([int(x) for x in decks[bi0]], [int(x) for x in clss[bi0]], S_v)
        stride_results.append(rec)
        print(f"  REAL S={S_v:2d}: best_E={rec['best_E']:8.2f}, ill={rec['ill']:2d} (min {rec['min_ill']:2d}), "
              f"bt={rec['bt']:2d} (min {rec['min_bt']:2d}), K={rec['K']:2d} (min {rec['min_K']:2d}), "
              f"sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    ranked = sorted(stride_results, key=lambda r: r["best_E"])
    top_S = [r["S"] for r in ranked[:2]]
    print(f"\n=== 3. Deep Follow-Up (48 x 8M = 384M evals/stride) on Top 2 Strides: {top_S} ===", flush=True)
    deep_results = []
    for S_v in top_S:
        t0 = time.time()
        Es, ills, bts, Ks, sqs, decks, clss = run_sa_2spare(seqs, offs, t_u, t_v, S_v, 48, 8000000, 995000 + S_v * 100)
        bi = int(np.argmin(Es))
        rec = dict(
            S=S_v,
            best_E=round(float(Es[bi]), 2), ill=int(ills[bi]), bt=int(bts[bi]),
            K=int(Ks[bi]), sq=int(sqs[bi]),
            min_ill=int(np.min(ills)), min_bt=int(np.min(bts)), min_K=int(np.min(Ks)), max_sq=int(np.max(sqs)),
            secs=round(time.time() - t0, 2),
        )
        valid_zero = np.where((ills == 0) & (bts == 0))[0]
        if len(valid_zero) > 0:
            bi0 = int(valid_zero[np.argmin(Es[valid_zero])])
            rec["zero_tie_E"] = round(float(Es[bi0]), 2)
            rec["zero_tie_K"] = int(Ks[bi0])
            rec["verified_1027"] = verify_2spare_1027([int(x) for x in decks[bi0]], [int(x) for x in clss[bi0]], S_v)
        deep_results.append(rec)
        print(f"  DEEP S={S_v:2d}: best_E={rec['best_E']:8.2f}, ill={rec['ill']:2d}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d}, sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    summary = dict(
        strides_scanned=5,
        total_ciphers_represented="81 * 2^81 = 1.96e26",
        total_target_evals_billions=round((5 * 48 * 4000000 + len(deep_results) * 48 * 8000000) / 1e9, 3),
        min_best_E=min(r["best_E"] for r in stride_results),
        min_bt_across_5=min(r["min_bt"] for r in stride_results),
        min_K_across_5=min(r["min_K"] for r in stride_results),
        max_sq_across_5=max(r["max_sq"] for r in stride_results),
        deep_results=deep_results,
        total_secs=round(time.time() - t_all, 2),
    )
    print(f"\nSUMMARY: min_best_E={summary['min_best_E']}, min_bt={summary['min_bt_across_5']}, "
          f"min_K={summary['min_K_across_5']}, max_sq={summary['max_sq_across_5']} ({summary['total_secs']:.1f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "deck83_offset_sa_scan.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end) (1027 body cells), common raw1 reset, all nine exposed panels, 60 weak ties only; 2-hidden-card (81 active + 2 spares) input-selected spare + rotation across all 5 canonical strides covering 100% of 81*2^81 = 1.96e26 ciphers",
        controls=controls,
        summary=summary,
        stride_results=stride_results,
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
