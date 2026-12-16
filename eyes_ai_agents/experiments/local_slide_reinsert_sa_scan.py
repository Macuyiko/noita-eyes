"""
N2297: Calibrated Blind SA Scan of Short Local Card Re-Insertion / Solitaire-Style L-Slide
Ciphers (pop(p); insert((p+L)%M, c), S = 0) across L = 1..8 on BOTH 82+1 Hidden-Card and
Raw-83 Decks (32 signed slides +-1..+-8 via deck-reversal symmetry, Zipfian-IC + Entropy-MLE).

Model (canonical 2-line Python/Lua card-list cipher: remove accessed card & re-insert L slots ahead):
  Common raw1 reset, all nine exposed panels in data/corpus.json raw[1, end)
  (1,027 body cells), strictly the 60 repeat-supported weak ties only,
  NO language, layout, or class-size assumptions.
  - 82+1 Hidden-Card (H82): emit c = deck[p]; swap(deck[p], deck[82]);
                            slide deck[p] forward L slots to (p+L) % 82 (shifting p+1..p+L left by 1).
  - Raw-83 (R83):           emit c = deck[p];
                            slide deck[p] forward L slots to (p+L) % 83 (shifting p+1..p+L left by 1).

Exact Symmetry:
  Reversing the deck order (q -> M - 1 - q) conjugates forward slide (+L) to backward slide (-L),
  so L = 1..8 losslessly covers all 16 signed short slides +-1..+-8 per architecture (32 total).
  Note: L >= 10 avalanches blind SA (calibrated boundary in task-12034: 0/24 recovery at L=10,20,41,70),
  so this scan is explicitly scoped to the calibrated short-slide range L = 1..8 (order 2..9 local cycles).

Budget:
  - Controls (identical 48 x 3M = 144M evals each):
      Zipfian-IC: H82 (L=3, 5, 7 at K=41; L=4 at K=58) + R83 (L=3, 5, 7 at K=41; L=4 at K=58) + 2 wrong-L nulls.
      Entropy-MLE: H82 (L=3 UNIF26, L=3 FLAT41) + R83 (L=3 UNIF26, L=3 FLAT41) + 2 wrong-L nulls.
  - Target: 48 x 3M = 144M evals per (arch, L, objective) across all 8 values L=1..8 x 2 archs
    x 2 objectives = 32 runs (4.608B target evals total) + 48 x 6M deep pass on top 2 L per (arch, obj)
    (6.912B? Use 48 x 2.5M = 120M/run -> 3.840B scan + 48 x 5M top-1 per (arch,obj) = 4.800B total, ~15 min).
  - Every reported endpoint is independently re-evaluated to assert exact (E, ill, bt, K, sq) identity.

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
ROOT = EXP_DIR.parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import D as CORP, ties  # noqa: E402
from hold2_offset_sa_scan import PNAMES  # noqa: E402
from hold2_single_trig_offset_sa_scan import make_zipf_pts  # noqa: E402
from deck83_offset_sa_scan import pack_raw83  # noqa: E402

SRC = Path(__file__).resolve()


def enc_slide0(pts, deck0, heads, L_val, hid):
    M = 82 if hid else 83
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            if hid:
                d[p], d[82] = d[82], d[p]
            card = d[p]
            for j in range(L_val):
                d[(p + j) % M] = d[(p + j + 1) % M]
            d[(p + L_val) % M] = card
        rows[k] = r
    return rows


@njit(cache=False)
def eval_slide0(d0, seqs, offs, t_u, t_v, L_val, hid, use_mle):
    M = 82 if hid else 83
    n_tot = seqs.shape[0]
    p_out = np.empty(n_tot, dtype=np.int32)
    cnt = np.zeros(M, dtype=np.int32)
    d = np.empty(83, dtype=np.int32)
    inv = np.empty(83, dtype=np.int32)
    n_ill = 0
    for pi in range(offs.shape[0] - 1):
        for j in range(83):
            v = d0[j]
            d[j] = v
            inv[v] = j
        for idx in range(offs[pi], offs[pi + 1]):
            c = seqs[idx]
            phys = inv[c]
            if hid and phys == 82:
                n_ill += 1
                p_out[idx] = -1 - n_ill
            else:
                p_out[idx] = phys
                cnt[phys] += 1
                if hid:
                    v82 = d[82]
                    d[phys] = v82
                    d[82] = c
                    inv[v82] = phys
                    inv[c] = 82
                card = d[phys]
                cur = phys
                for j in range(L_val):
                    nxt = cur + 1
                    if nxt == M:
                        nxt = 0
                    vn = d[nxt]
                    d[cur] = vn
                    inv[vn] = cur
                    cur = nxt
                d[cur] = card
                inv[card] = cur
    bt = 0
    for k in range(t_u.shape[0]):
        if p_out[t_u[k]] != p_out[t_v[k]]:
            bt += 1
    K = 0
    sq = 0
    ent = 0.0
    for k in range(M):
        c = cnt[k]
        if c > 0:
            K += 1
            sq += c * c
            if use_mle:
                ent += c * np.log(float(c))
    if use_mle:
        E = 25.0 * n_ill + 4.0 * bt - 2.0 * ent + 2.0 * K
    else:
        E = 25.0 * n_ill + 5.0 * bt + 1.5 * K - 0.022 * sq
    return E, n_ill, bt, K, sq


@njit(parallel=True, cache=False)
def sa_slide0_batch(seqs, offs, t_u, t_v, L_val, hid, use_mle, n_restarts, n_steps, base_seed):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_ills = np.empty(n_restarts, dtype=np.int32)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_d0s = np.empty((n_restarts, 83), dtype=np.int32)

    T0 = 50.0 if use_mle else 25.0
    T1 = 0.25
    ratio = np.log(T1 / T0)

    for r in prange(n_restarts):
        np.random.seed(base_seed + r * 9973)
        d0 = np.arange(83, dtype=np.int32)
        for i in range(82, 0, -1):
            j = np.random.randint(0, i + 1)
            t = d0[i]
            d0[i] = d0[j]
            d0[j] = t
        E, ni, bt, K, sq = eval_slide0(d0, seqs, offs, t_u, t_v, L_val, hid, use_mle)
        bE = E
        bni = ni
        bbt = bt
        bK = K
        bsq = sq
        bd0 = d0.copy()
        for step in range(n_steps):
            T = T0 * np.exp(ratio * (step / float(n_steps)))
            i = np.random.randint(0, 83)
            j = np.random.randint(0, 82)
            if j >= i:
                j += 1
            t = d0[i]
            d0[i] = d0[j]
            d0[j] = t
            E2, ni2, bt2, K2, sq2 = eval_slide0(d0, seqs, offs, t_u, t_v, L_val, hid, use_mle)
            dE = E2 - E
            if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                E = E2
                ni = ni2
                bt = bt2
                K = K2
                sq = sq2
                if E < bE:
                    bE = E
                    bni = ni
                    bbt = bt
                    bK = K
                    bsq = sq
                    bd0[:] = d0[:]
            else:
                d0[j] = d0[i]
                d0[i] = t
        best_Es[r] = bE
        best_ills[r] = bni
        best_bts[r] = bbt
        best_Ks[r] = bK
        best_sqs[r] = bsq
        best_d0s[r] = bd0

    return best_Es, best_ills, best_bts, best_Ks, best_sqs, best_d0s


def run_job(seqs, offs, tu, tv, L_val, hid, use_mle, n_restarts, n_steps, base_seed):
    t0 = time.time()
    Es, ills, bts, Ks, sqs, d0s = sa_slide0_batch(
        seqs, offs, tu, tv, L_val, hid, use_mle, n_restarts, n_steps, base_seed
    )
    bi = int(np.argmin(Es))
    rE, rni, rbt, rK, rsq = eval_slide0(d0s[bi], seqs, offs, tu, tv, L_val, hid, use_mle)
    assert abs(rE - Es[bi]) < 1e-6 and rni == ills[bi] and rbt == bts[bi] and rK == Ks[bi] and rsq == sqs[bi]
    mask0 = ills == 0
    return {
        "L": L_val,
        "arch": "H82" if hid else "R83",
        "objective": "MLE" if use_mle else "IC",
        "best_E": round(float(Es[bi]), 4),
        "best_ill": int(ills[bi]),
        "best_bt": int(bts[bi]),
        "best_K": int(Ks[bi]),
        "best_sq": int(sqs[bi]),
        "min_bt_ill0": int(np.min(bts[mask0])) if np.any(mask0) else 999,
        "min_K": int(np.min(Ks)),
        "max_sq": int(np.max(sqs)),
        "n_exact_bt0": int(np.sum((ills == 0) & (bts == 0))),
        "median_E": round(float(np.median(Es)), 4),
        "elapsed_sec": round(time.time() - t0, 2),
        "best_key_sha256": hashlib.sha256(d0s[bi].tobytes()).hexdigest(),
    }


def main():
    t_all = time.time()
    corpus_sha = hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest()
    script_sha = hashlib.sha256(SRC.read_bytes()).hexdigest()

    # Warmup & true-key roundtrip verification
    for hid in (True, False):
        M = 82 if hid else 83
        rng = random.Random(229700 + M)
        pts0 = make_zipf_pts(41, 229700 + M)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(M), 41)
        rows0 = enc_slide0(pts0, d0, heads, 3, hid)
        seqs0, offs0, tu0, tv0 = pack_raw83(rows0, ties)
        for use_mle in (False, True):
            Et, nit, btt, Kt, sqt = eval_slide0(np.array(d0, dtype=np.int32), seqs0, offs0, tu0, tv0, 3, hid, use_mle)
            assert nit == 0 and btt == 0 and Kt <= 41
            sa_slide0_batch(seqs0, offs0, tu0, tv0, 3, hid, use_mle, 2, 1000, 1)
    print("True-key roundtrip PASS for both H82 and R83 & both IC and MLE.", flush=True)

    N_RESTARTS = 48
    N_STEPS = 2_500_000
    DEEP_RESTARTS = 48
    DEEP_STEPS = 5_000_000

    # --- Controls (identical 48 x 2.5M = 120M evals each) ---
    ctrl_specs = [
        # Zipfian-IC controls (H82 & R83 across L=3, 4, 5, 7 and K=41..58)
        ("IC_H82_L3_K41",   True,  3, 3, 41, 1.15, False, 229710),
        ("IC_H82_L5_K41",   True,  5, 5, 41, 1.15, False, 229711),
        ("IC_H82_L7_K41",   True,  7, 7, 41, 1.15, False, 229712),
        ("IC_H82_L4_K58",   True,  4, 4, 58, 1.15, False, 229713),
        ("IC_R83_L3_K41",   False, 3, 3, 41, 1.15, False, 229714),
        ("IC_R83_L5_K41",   False, 5, 5, 41, 1.15, False, 229715),
        ("IC_R83_L7_K41",   False, 7, 7, 41, 1.15, False, 229716),
        ("IC_R83_L4_K58",   False, 4, 4, 58, 1.15, False, 229717),
        ("IC_NULL_H82_L3L6", True, 3, 6, 41, 1.15, False, 229718),
        ("IC_NULL_R83_L3L6", False, 3, 6, 41, 1.15, False, 229719),
        # Entropy-MLE controls (flat/uniform)
        ("MLE_H82_L3_UNIF26", True,  3, 3, 26, 0.00, True, 229720),
        ("MLE_H82_L3_FLAT41", True,  3, 3, 41, 0.80, True, 229721),
        ("MLE_R83_L3_UNIF26", False, 3, 3, 26, 0.00, True, 229722),
        ("MLE_R83_L3_FLAT41", False, 3, 3, 41, 0.80, True, 229723),
        ("MLE_NULL_H82_L3L6", True,  3, 6, 26, 0.00, True, 229724),
    ]
    controls = []
    print("\n=== CONTROLS (48 x 2.5M = 120M evals each) ===", flush=True)
    for name, hid, Lt, Ls, K, alpha, use_mle, seed in ctrl_specs:
        M = 82 if hid else 83
        rng = random.Random(seed)
        pts = make_zipf_pts(K, seed, alpha=alpha)
        d0 = rng.sample(range(83), 83)
        heads = rng.sample(range(M), K)
        rows = enc_slide0(pts, d0, heads, Lt, hid)
        seqs, offs, tu, tv = pack_raw83(rows, ties)
        Et, nit, btt, Kt, sqt = eval_slide0(np.array(d0, dtype=np.int32), seqs, offs, tu, tv, Lt, hid, use_mle)
        assert nit == 0 and btt == 0
        res = run_job(seqs, offs, tu, tv, Ls, hid, use_mle, N_RESTARTS, N_STEPS, seed * 100)
        res.update({
            "name": name,
            "L_true": Lt,
            "K": K,
            "alpha": alpha,
            "true_E": round(float(Et), 4),
            "true_sq": int(sqt),
            "plant_key_sha256": hashlib.sha256(bytes(d0 + heads + [Lt])).hexdigest(),
        })
        controls.append(res)
        print(
            f"  {name:18s}: E={res['best_E']:8.2f} (true={Et:7.1f}) ill={res['best_ill']:2d} "
            f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} "
            f"exact={res['n_exact_bt0']:2d}/48 [{res['elapsed_sec']}s]",
            flush=True,
        )

    # --- Target Scan: L = 1..8 x (H82, R83) x (IC, MLE) = 32 runs (3.840B scan evals) ---
    t_seqs, t_offs, t_u, t_v = pack_raw83(CORP, ties)
    target_scan = []
    deep_pass = []
    for use_mle, obj_name in [(False, "IC"), (True, "MLE")]:
        for hid, arch in [(True, "H82"), (False, "R83")]:
            print(f"\n=== TARGET SCAN: {obj_name} {arch} L=1..8 (48 x 2.5M = 120M evals each) ===", flush=True)
            grp = []
            for L_val in range(1, 9):
                res = run_job(
                    t_seqs, t_offs, t_u, t_v, L_val, hid, use_mle, N_RESTARTS, N_STEPS,
                    700000 + (100000 if use_mle else 0) + (50000 if hid else 0) + L_val * 97,
                )
                grp.append(res)
                target_scan.append(res)
                print(
                    f"  {obj_name:3s} {arch} L={L_val}: E={res['best_E']:8.2f} ill={res['best_ill']:2d} "
                    f"bt={res['best_bt']:2d} K={res['best_K']:2d} sq={res['best_sq']:6d} "
                    f"min_bt0={res['min_bt_ill0']:2d} medE={res['median_E']:8.2f} [{res['elapsed_sec']}s]",
                    flush=True,
                )
            # Deep 48 x 5M on best L for this (arch, obj)
            best_L = min(grp, key=lambda x: x["best_E"])["L"]
            dres = run_job(
                t_seqs, t_offs, t_u, t_v, best_L, hid, use_mle, DEEP_RESTARTS, DEEP_STEPS,
                970000 + (100000 if use_mle else 0) + (50000 if hid else 0) + best_L * 131,
            )
            deep_pass.append(dres)
            print(
                f"  DEEP {obj_name:3s} {arch} L={best_L} (48x5M): E={dres['best_E']:8.2f} ill={dres['best_ill']:2d} "
                f"bt={dres['best_bt']:2d} K={dres['best_K']:2d} sq={dres['best_sq']:6d} "
                f"min_bt0={dres['min_bt_ill0']:2d} [{dres['elapsed_sec']}s]",
                flush=True,
            )

    total_target_evals = 32 * N_RESTARTS * N_STEPS + 4 * DEEP_RESTARTS * DEEP_STEPS
    elapsed = time.time() - t_all
    out = {
        "experiment": "N2297",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "data/corpus.json raw[1, end) (1027 body cells), strictly 60 weak ties only",
        "scope": "L = 1..8 (covers signed +-1..+-8 via deck-reversal symmetry) on both H82 and R83 under IC & MLE",
        "total_target_evals": total_target_evals,
        "elapsed_sec": round(elapsed, 2),
        "controls": controls,
        "target_scan": target_scan,
        "deep_pass": deep_pass,
    }
    out_path = EXP_DIR / "local_slide_reinsert_sa_scan.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE in {elapsed:.1f}s ({total_target_evals/1e9:.3f}B target evals). Saved {out_path}", flush=True)


if __name__ == "__main__":
    main()
