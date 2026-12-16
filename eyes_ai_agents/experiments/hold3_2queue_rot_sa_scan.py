"""Complete 5-stride blind joint (deck0, trig[0..80]) SA recovery scan for 2-Hidden-Card
(81 active + 2 spares) Toggle-Queue / Push-Down Stack + Rotation ciphers under the 60 weak ties:
  emit c = deck[p]; swap(deck[p], deck[81]); if p in T_sub: swap(deck[81], deck[82]); rot(deck[:81], S).

Model (2-spare toggle-queue architecture — distinct from N2275's independent spare selector):
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (hold2_offset.ties). No language, head-layout, class-size, or
  extra alignment assumptions.
  - 81 active slots (0..80) + 2 hidden spare slots (81 = shallow spare, 82 = deep spare).
  - Every step swaps deck[p] with shallow spare deck[81]; if p belongs to an
    arbitrary unknown subset T_sub subset 0..80 (all 2^81 subsets), the two spares
    exchange (pushing c into deep spare 82 and popping 82 to 81); then deck[:81]
    rotates left by S.
  - Structurally guarantees lag-1 == 0, all 83 symbols, exact reversibility,
    perfect isomorphs, localized disturbance, and natural lag-2/3 suppression
    (with S = 27 producing lag-1..6 [0, 5, 7, 45, 32, 28]).
  - Note: T_sub = ALL is a pure 2-card FIFO queue (forces lag-2 == 0, impossible
    given the 5 observed raw lag-2 repeats); T_sub = EMPTY reduces to 1-spare pure
    rotation on 81 active cards (excluded by fixed-shuffle arguments).

Exact Symmetry Reduction (all 81 * 2^81 = 1.96e26 ciphers):
  Unit scaling u in Z_81* (54 units coprime to 3) collapses all 81 strides S in
  0..80 losslessly into 5 canonical strides S in {1, 3, 9, 27, 0}.

Algorithm:
  Exact O(1)-rotation Numba 83-card 2-spare toggle-queue 9-panel decryptor
  jointly optimizing d0 (83 cards) and trig[0..80] (81 bits) minimizing:
    E(d0, trig) = 20.0 * n_illegal + 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)
  Budget: 48 restarts x 4M steps = 192M evals/stride (960M across 5 strides) +
  48 x 8M deep follow-up on top 2 strides (1.728B target evals total). Every
  reported endpoint is independently re-evaluated to assert exact energy identity.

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

from hold2_offset import C, D as CORP, file as RELATIONS_FILE, ties
from hold2_offset_sa_scan import PNAMES
from hold2_single_trig_offset_sa_scan import make_zipf_pts
from deck83_offset_sa_scan import pack_raw83

SRC = Path(__file__).resolve()


def enc_2queue(pts, deck0, heads, trig_set, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[81] = d[81], d[p]
            if p in trig_set:
                d[81], d[82] = d[82], d[81]
            if S_val:
                d[:81] = d[S_val:81] + d[:S_val]
        rows[k] = r
    return rows


@njit
def eval_2queue(d0, trig, seqs, offs, t_u, t_v, S_val):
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
                s1 = d[81]
                d[phys] = s1
                d[81] = c
                inv[s1] = phys
                inv[c] = 81
                if trig[p] != 0:
                    s2 = d[82]
                    d[81] = s2
                    d[82] = c
                    inv[s2] = 81
                    inv[c] = 82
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
def run_sa_2queue(seqs, offs, t_u, t_v, S_val, n_restarts, n_steps, seed_base):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_ills = np.empty(n_restarts, dtype=np.int32)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_decks = np.empty((n_restarts, 83), dtype=np.int32)
    best_trigs = np.empty((n_restarts, 81), dtype=np.int8)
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
        trig = np.zeros(81, dtype=np.int8)
        b_tr = np.zeros(81, dtype=np.int8)
        thresh = (r % 5) * 18 + 10
        for i in range(81):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            if int(st % np.uint64(100)) < thresh:
                trig[i] = 1
        cur_E, cur_ill, cur_bt, cur_K, cur_sq = eval_2queue(d0, trig, seqs, offs, t_u, t_v, S_val)
        b_E = cur_E
        b_ill = cur_ill
        b_bt = cur_bt
        b_K = cur_K
        b_sq = cur_sq
        for q in range(83):
            b_d0[q] = d0[q]
        for q in range(81):
            b_tr[q] = trig[q]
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
                trig[pb] = 1 - trig[pb]
                nE, nill, nbt, nK, nsq = eval_2queue(d0, trig, seqs, offs, t_u, t_v, S_val)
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
                    cur_E = nE
                    cur_ill = nill
                    cur_bt = nbt
                    cur_K = nK
                    cur_sq = nsq
                    if nE < b_E:
                        b_E = nE
                        b_ill = nill
                        b_bt = nbt
                        b_K = nK
                        b_sq = nsq
                        for q in range(83):
                            b_d0[q] = d0[q]
                        for q in range(81):
                            b_tr[q] = trig[q]
                else:
                    trig[pb] = 1 - trig[pb]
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
                nE, nill, nbt, nK, nsq = eval_2queue(d0, trig, seqs, offs, t_u, t_v, S_val)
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
                    cur_E = nE
                    cur_ill = nill
                    cur_bt = nbt
                    cur_K = nK
                    cur_sq = nsq
                    if nE < b_E:
                        b_E = nE
                        b_ill = nill
                        b_bt = nbt
                        b_K = nK
                        b_sq = nsq
                        for q in range(83):
                            b_d0[q] = d0[q]
                        for q in range(81):
                            b_tr[q] = trig[q]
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
            best_trigs[r, q] = b_tr[q]
    return best_Es, best_ills, best_bts, best_Ks, best_sqs, best_decks, best_trigs


def verify_2queue_1027(deck0, trig_bits, S_v):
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
            assert p < 81
            ps.append(p)
            used.add(p)
            ct.append(d[p])
            d[p], d[81] = d[81], d[p]
            if p in trig_set:
                d[81], d[82] = d[82], d[81]
            if S_v:
                d[:81] = d[S_v:81] + d[:S_v]
        assert ct == CORP[k][1:]
        p_by_panel[k] = ps
        total += len(ct)
    for (k1, i1), (k2, i2) in ties:
        assert p_by_panel[k1][i1 - 1] == p_by_panel[k2][i2 - 1]
    assert total == 1027
    return dict(K_verified=len(used), total_cells=total, deck0_sha256=hashlib.sha256(bytes(deck0)).hexdigest())


def check_endpoint(seqs, offs, t_u, t_v, S_v, deck_arr, trig_arr, E_rep, ill_rep, bt_rep, K_rep, sq_rep):
    cE, cill, cbt, cK, csq = eval_2queue(deck_arr, trig_arr, seqs, offs, t_u, t_v, S_v)
    assert abs(cE - E_rep) < 1e-6 and cill == ill_rep and cbt == bt_rep and cK == K_rep and csq == sq_rep
    assert abs(cE - (20.0 * cill + 5.0 * cbt + 1.5 * cK - 0.022 * csq)) < 1e-6


def main():
    t_all = time.time()
    print("=== 1. Calibrated 2-Spare Toggle-Queue Controls (6 Matched Plants + 2 Nulls, 48x4M) ===", flush=True)
    ctrl_specs = [
        ("2Q_K30_50pct_S1",  30, 0.5,  1,  1),
        ("2Q_K41_50pct_S1",  41, 0.5,  1,  1),
        ("2Q_K41_20pct_S3",  41, 0.2,  3,  3),
        ("2Q_K41_50pct_S9",  41, 0.5,  9,  9),
        ("2Q_K41_50pct_S27", 41, 0.5, 27, 27),
        ("2Q_K58_50pct_S1",  58, 0.5,  1,  1),
        ("NULL_WRONG_S3",    41, 0.5,  1,  3),
        ("NULL_WRONG_S27",   41, 0.5,  1, 27),
    ]
    controls = []
    for label, K, frac, S_v, eS in ctrl_specs:
        seed = 227650 + K * 10 + S_v + int(frac * 100)
        pts = make_zipf_pts(K, seed)
        rng = random.Random(seed)
        deck0 = rng.sample(range(83), 83)
        heads = rng.sample(range(81), K)
        tset = set(rng.sample(heads, max(1, int(K * frac))))
        rows = enc_2queue(pts, deck0, heads, tset, S_v)
        seqs, offs, t_u, t_v = pack_raw83(rows, ties)
        t0 = time.time()
        Es, ills, bts, Ks, sqs, decks, trigs = run_sa_2queue(seqs, offs, t_u, t_v, eS, 48, 4000000, 850000 + seed)
        bi = int(np.argmin(Es))
        check_endpoint(seqs, offs, t_u, t_v, eS, decks[bi], trigs[bi], Es[bi], ills[bi], bts[bi], Ks[bi], sqs[bi])
        rec = dict(
            label=label, K_plant=K, frac=frac, S_plant=S_v, S_eval=eS,
            best_E=round(float(Es[bi]), 2), ill=int(ills[bi]), bt=int(bts[bi]),
            K=int(Ks[bi]), sq=int(sqs[bi]),
            min_ill=int(np.min(ills)), min_bt=int(np.min(bts)), min_K=int(np.min(Ks)),
            key_sha256=hashlib.sha256(bytes(deck0 + heads + sorted(tset) + [S_v])).hexdigest(),
            secs=round(time.time() - t0, 2),
        )
        controls.append(rec)
        print(f"  {label:18s}: best_E={rec['best_E']:8.2f}, ill={rec['ill']:2d}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d}, sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    print("\n=== 2. Complete 5-Stride 2-Spare Toggle-Queue Scan on Real Corpus (ALL 81*2^81 = 1.96e26 Ciphers, 48x4M) ===", flush=True)
    seqs, offs, t_u, t_v = pack_raw83(CORP, ties)
    stride_results = []
    for S_v in (1, 3, 9, 27, 0):
        t0 = time.time()
        Es, ills, bts, Ks, sqs, decks, trigs = run_sa_2queue(seqs, offs, t_u, t_v, S_v, 48, 4000000, 995000 + S_v * 100)
        bi = int(np.argmin(Es))
        check_endpoint(seqs, offs, t_u, t_v, S_v, decks[bi], trigs[bi], Es[bi], ills[bi], bts[bi], Ks[bi], sqs[bi])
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
            rec["verified_1027"] = verify_2queue_1027([int(x) for x in decks[bi0]], [int(x) for x in trigs[bi0]], S_v)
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
        Es, ills, bts, Ks, sqs, decks, trigs = run_sa_2queue(seqs, offs, t_u, t_v, S_v, 48, 8000000, 998000 + S_v * 100)
        bi = int(np.argmin(Es))
        check_endpoint(seqs, offs, t_u, t_v, S_v, decks[bi], trigs[bi], Es[bi], ills[bi], bts[bi], Ks[bi], sqs[bi])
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
            rec["verified_1027"] = verify_2queue_1027([int(x) for x in decks[bi0]], [int(x) for x in trigs[bi0]], S_v)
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
        scope="raw zero-based header-inclusive [1,end) (1027 body cells), common raw1 reset, all nine exposed panels, 60 weak ties only; 2-hidden-card (81 active + 2 spares) toggle-queue/push-down stack + rotation across all 5 canonical strides covering 100% of 81*2^81 = 1.96e26 ciphers",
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
