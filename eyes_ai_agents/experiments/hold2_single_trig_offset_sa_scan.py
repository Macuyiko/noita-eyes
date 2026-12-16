"""Complete 166-orbit blind recovery scan & S=0 exact exclusion for Single-Trigger
Moving-Swap ciphers under the 60 repeat-supported weak ties:
  emit c = deck[p]; swap(p, 82); if p == p_star: swap(p_star, p_star + D); rot(S).

Model:
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 weak ties only.
  No language, head-layout, or extra alignment assumptions.
  Only ONE active input head p_star (e.g. space or any single exceptional head)
  triggers swap(p_star, (p_star + D) % 82) before rot(S); all other K - 1 heads
  perform pure spare-exchange + rot(S).

Exact Symmetry Reduction (all 81 * 82 = 6,642 non-trivial (D, S) pairs):
  - Shifting all slots by -p_star normalizes p_star = 0 losslessly.
  - S = 0 (81 pairs, D in 1..81): ONLY slots {0, D} ever move; enumerating all
    82 * 81 = 6,642 ordered pairs of initial occupants of (0, D) tests all D
    and all K <= 82 EXACTLY (0/6,642 survive on target -> exact exclusion!).
  - S != 0 (6,561 pairs): odd unit scaling u in Z_82* (which fixes 0!) reduces
    all 6,561 pairs losslessly to 164 canonical orbits:
      - S = 1,  D in 1..81 (81 orbits; all 40 odd S != 41)
      - S = 2,  D in 1..81 (81 orbits; all 40 even S != 0)
      - S = 41, D in {1, 2} (2 orbits; D = 41 already excluded by N2261/N2266)

Algorithm (164 nonzero-stride orbits):
  Exact O(1)-rotation Numba 9-panel decryptor minimizing smooth energy:
    E(d1) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)
  with 1/24 global cyclic-shift proposals (aligning p_star -> 0 across parity
  cosets), 1/6 targeted +/-D swaps, and random transpositions (24 restarts x
  500k steps = 12M full 9-panel evals/orbit; 1.97B total), followed by a 48 x 2M
  deep pass on the top 3 orbits and any anomaly (min_bt == 0 or best_E < -1100).

Scope note (AGENTS.md):
  - S = 0 (all 81 D, all K <= 82) is a FORMAL DEDUCTIVE EXCLUSION.
  - The 164-orbit SA scan is a CALIBRATED HEURISTIC RECOVERY SEARCH, NOT a
    formal deductive exclusion; sensitivity is calibrated against 6 matched
    natural-language/Zipfian plants (K = 30..60, frequent/moderate/rare triggers)
    and 2 mismatched nulls under the identical budget.
"""
import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
from numba import njit, prange

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, ties, trace
from hold2_offset_sa_scan import PNAMES, pack_instance

SRC = Path(__file__).resolve()


def make_zipf_pts(K, seed, alpha=1.15):
    rng = random.Random(seed)
    w = [1.0 / ((r + 1.5) ** alpha) for r in range(K)]
    tot = sum(w)
    cdf = []
    acc = 0.0
    for x in w:
        acc += x / tot
        cdf.append(acc)

    def pick():
        u = rng.random()
        for i, c in enumerate(cdf):
            if u <= c:
                return i
        return K - 1

    pts = {k: [pick() for _ in range(len(CORP[k]) - 1)] for k in PNAMES}
    for k in PNAMES:
        pts[k][0] = 0
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    for (k1, i1), (k2, i2) in ties:
        a, b = find((k1, i1)), find((k2, i2))
        if a != b:
            parent[a] = b
    rep_val = {}
    for k in PNAMES:
        for i in range(2, len(CORP[k])):
            r = find((k, i))
            if r not in rep_val:
                rep_val[r] = pts[k][i - 1]
            pts[k][i - 1] = rep_val[r]
    return pts


def enc_single_trig(pts, deck0, heads, trig_head, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            if p == trig_head:
                q = (p + D_val) % 82
                d[p], d[q] = d[q], d[p]
            d[:82] = d[S_val:82] + d[:S_val]
        rows[k] = r
    return rows


def check_s0_exact(tok_map, tie_list):
    """Exact check of S = 0 single-trigger swap (all D != 0, all K <= 82) over all 82*81 pairs."""
    all_toks = sorted(set(tok_map.values()))
    by_panel = defaultdict(list)
    for (k, i), tok in sorted(tok_map.items()):
        by_panel[k].append((i, tok))
    tie_panels = sorted({k for u, v in tie_list for k in (u[0], v[0])})
    survivors = []
    for a in all_toks:
        for b in all_toks:
            if a == b:
                continue
            pos_map = {}
            for k in tie_panels:
                c0, cD = a, b
                for i, tok in by_panel[k]:
                    if tok == c0:
                        pos_map[(k, i)] = -1
                        c0, cD = cD, c0
                    elif tok == cD:
                        pos_map[(k, i)] = -2
                    else:
                        pos_map[(k, i)] = tok
            ok = True
            for u, v in tie_list:
                if pos_map[u] != pos_map[v]:
                    ok = False
                    break
            if ok:
                survivors.append((a, b))
    return len(all_toks) * (len(all_toks) - 1), survivors


@njit
def eval_single_trig(d1, seqs, offs, t_u, t_v, D_val, S_val):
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
            if p == 0:
                phys_q = phys + D_val
                if phys_q >= 82:
                    phys_q -= 82
                other = d[phys_q]
                d[phys] = other
                d[phys_q] = tok
                inv[other] = phys
                inv[tok] = phys_q
            rot += S_val
            if rot >= 82:
                rot -= 82
    bt = 0
    for j in range(t_u.shape[0]):
        if p_out[t_u[j]] != p_out[t_v[j]]:
            bt += 1
    K = 0
    sq = 0
    for j in range(82):
        c = cnt[j]
        if c > 0:
            K += 1
            sq += c * c
    return 5.0 * bt + 1.5 * K - 0.022 * sq, bt, K, sq


@njit(parallel=True)
def run_sa_single_trig(seqs, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed_base):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_decks = np.empty((n_restarts, 82), dtype=np.int32)
    for r in prange(n_restarts):
        st = np.uint64(seed_base + r * 1000003 + 1234567)
        d1 = np.arange(82, dtype=np.int32)
        d_bak = np.empty(82, dtype=np.int32)
        b_d1 = np.empty(82, dtype=np.int32)
        for i in range(81, 0, -1):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            j = np.int64(st % np.uint64(i + 1))
            tmp = d1[i]
            d1[i] = d1[j]
            d1[j] = tmp
        cur_E, cur_bt, cur_K, cur_sq = eval_single_trig(d1, seqs, offs, t_u, t_v, D_val, S_val)
        b_E, b_bt, b_K, b_sq = cur_E, cur_bt, cur_K, cur_sq
        for q in range(82):
            b_d1[q] = d1[q]
        T0 = 40.0
        T1 = 0.25
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        for step in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = int(st % np.uint64(24))
            if mv == 0:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                sh = np.int64(1 + (st % np.uint64(81)))
                for q in range(82):
                    d_bak[q] = d1[q]
                for q in range(82):
                    src_q = q + sh
                    if src_q >= 82:
                        src_q -= 82
                    d1[q] = d_bak[src_q]
                nE, nbt, nK, nsq = eval_single_trig(d1, seqs, offs, t_u, t_v, D_val, S_val)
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
                        for q in range(82):
                            b_d1[q] = d1[q]
                else:
                    for q in range(82):
                        d1[q] = d_bak[q]
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                i = np.int64(st % np.uint64(82))
                if mv <= 4:
                    j = (i + D_val) % 82
                else:
                    st ^= st << np.uint64(13)
                    st ^= st >> np.uint64(7)
                    st ^= st << np.uint64(17)
                    j = np.int64(st % np.uint64(81))
                    if j >= i:
                        j += 1
                tmp = d1[i]
                d1[i] = d1[j]
                d1[j] = tmp
                nE, nbt, nK, nsq = eval_single_trig(d1, seqs, offs, t_u, t_v, D_val, S_val)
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
                        for q in range(82):
                            b_d1[q] = d1[q]
                else:
                    tmp = d1[i]
                    d1[i] = d1[j]
                    d1[j] = tmp
            temp *= ratio
        best_Es[r] = b_E
        best_bts[r] = b_bt
        best_Ks[r] = b_K
        best_sqs[r] = b_sq
        for q in range(82):
            best_decks[r, q] = b_d1[q]
    return best_Es, best_bts, best_Ks, best_sqs, best_decks


def main():
    t_all = time.time()
    print("=== 0. Exact Algebraic Check of S=0 Single-Trigger Swap (All D!=0, All K<=82) ===", flush=True)
    # Planted S=0 control first!
    pts_s0 = make_zipf_pts(41, 226800)
    rng_s0 = random.Random(226800)
    deck0_s0 = rng_s0.sample(range(83), 83)
    heads_s0 = [0] + rng_s0.sample(range(1, 82), 40)
    rows_s0 = enc_single_trig(pts_s0, deck0_s0, heads_s0, 0, 13, 0)
    n_checked_ctrl, surv_ctrl = check_s0_exact(trace(rows_s0), ties)
    assert len(surv_ctrl) >= 1, "Planted S=0 control failed to survive!"
    n_checked_real, surv_real = check_s0_exact(T, ties)
    assert len(surv_real) == 0, f"Unexpected S=0 survivor on real corpus: {surv_real}"
    print(f"  S=0 Planted control: {len(surv_ctrl)}/{n_checked_ctrl} survivors (PASS)", flush=True)
    print(f"  S=0 Real corpus:     {len(surv_real)}/{n_checked_real} survivors -> EXACT EXCLUSION for all D!=0, all K<=82!", flush=True)

    print("\n=== 1. Calibrated SA Controls (6 Matched Plants K=30..60 + 2 Mismatched Nulls, 24x500k) ===", flush=True)
    ctrl_specs = [
        ("K30_SPACE_D3_S1",   30,  0,  3, 1,  3, 1),
        ("K41_SPACE_D13_S1",  41,  0, 13, 1, 13, 1),
        ("K41_RANK5_D17_S2",  41,  5, 17, 2, 17, 2),
        ("K41_RARE15_D7_S1",  41, 15,  7, 1,  7, 1),
        ("K58_SPACE_D5_S1",   58,  0,  5, 1,  5, 1),
        ("K60_SPACE_D23_S2",  60,  0, 23, 2, 23, 2),
        ("NULL_WRONG_D",      41,  0, 13, 1, 29, 1),
        ("NULL_WRONG_DS",     41,  0, 13, 1, 29, 2),
    ]
    controls = []
    for label, K, trig_rank, D_val, S_val, eval_D, eval_S in ctrl_specs:
        seed = 226850 + K * 10 + D_val
        pts = make_zipf_pts(K, seed)
        rng = random.Random(seed)
        deck0 = rng.sample(range(83), 83)
        other_heads = rng.sample(range(1, 82), K - 1)
        heads = other_heads[:trig_rank] + [0] + other_heads[trig_rank:]
        rows = enc_single_trig(pts, deck0, heads, 0, D_val, S_val)
        sym1 = rows[PNAMES[0]][1]
        tr = trace(rows)
        seqs, offs, t_u, t_v, _, _ = pack_instance(tr, ties, sym1=sym1)
        t0 = time.time()
        Es, bts, Ks, sqs, _ = run_sa_single_trig(seqs, offs, t_u, t_v, eval_D, eval_S, 24, 500000, 880000 + D_val)
        bi = int(np.argmin(Es))
        rec = dict(
            label=label, K_plant=K, trig_rank=trig_rank, D_plant=D_val, S_plant=S_val,
            D_eval=eval_D, S_eval=eval_S,
            best_E=round(float(Es[bi]), 2), bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)),
            key_sha256=hashlib.sha256(bytes(deck0 + heads + [D_val, S_val])).hexdigest(),
            secs=round(time.time() - t0, 2),
        )
        controls.append(rec)
        print(f"  {label:18s}: best_E={rec['best_E']:8.2f}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d}, sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    print("\n=== 2. Complete 164-Orbit Nonzero-Stride Blind SA Scan on Real Corpus (24 x 500k = 1.97B evals) ===", flush=True)
    seqs, offs, t_u, t_v, t2i, i2t = pack_instance(T, ties)
    orbits = [(D_v, 1) for D_v in range(1, 82)] + [(D_v, 2) for D_v in range(1, 82)] + [(1, 41), (2, 41)]
    assert len(orbits) == 164
    orbit_results = []
    for idx, (D_v, S_v) in enumerate(orbits):
        t0 = time.time()
        Es, bts, Ks, sqs, _ = run_sa_single_trig(seqs, offs, t_u, t_v, D_v, S_v, 24, 500000, 600000 + idx * 100)
        bi = int(np.argmin(Es))
        rec = dict(
            D=D_v, S=S_v,
            best_E=round(float(Es[bi]), 2),
            bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)), max_sq=int(np.max(sqs)),
            secs=round(time.time() - t0, 2),
        )
        orbit_results.append(rec)
        if rec["min_bt"] <= 5 or rec["best_E"] < -900.0 or (idx + 1) % 20 == 0 or (idx + 1) == len(orbits):
            print(f"  [{idx+1:3d}/164] (D={D_v:2d}, S={S_v:2d}): best_E={rec['best_E']:8.2f}, "
                  f"bt={rec['bt']:2d} (min {rec['min_bt']:2d}), K={rec['K']:2d} (min {rec['min_K']:2d}), "
                  f"sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    ranked = sorted(orbit_results, key=lambda r: r["best_E"])
    top_targets = []
    seen_ds = set()
    for r in ranked[:3]:
        seen_ds.add((r["D"], r["S"]))
        top_targets.append((r["D"], r["S"]))
    for r in orbit_results:
        if (r["min_bt"] == 0 or r["best_E"] < -1100.0) and (r["D"], r["S"]) not in seen_ds:
            seen_ds.add((r["D"], r["S"]))
            top_targets.append((r["D"], r["S"]))

    print(f"\n=== 3. Deep Follow-Up (48 x 2M steps) on Top {len(top_targets)} Orbits: {top_targets} ===", flush=True)
    deep_results = []
    for D_v, S_v in top_targets:
        t0 = time.time()
        Es, bts, Ks, sqs, decks = run_sa_single_trig(seqs, offs, t_u, t_v, D_v, S_v, 48, 2000000, 950000 + D_v * 10 + S_v)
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
            rec["zero_tie_E"] = round(float(Es[bi0]), 2)
            rec["zero_tie_K"] = int(Ks[bi0])
            rec["zero_tie_sq"] = int(sqs[bi0])
            rec["zero_tie_d1"] = [int(i2t[int(x)]) for x in decks[bi0]]
        deep_results.append(rec)
        print(f"  DEEP (D={D_v:2d}, S={S_v:2d}): best_E={rec['best_E']:8.2f}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d} (min {rec['min_K']:2d}), sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    all_E = [r["best_E"] for r in orbit_results]
    summary = dict(
        s0_exact_pairs_checked=n_checked_real,
        s0_exact_survivors=len(surv_real),
        orbits_scanned=len(orbit_results),
        total_evals_billions=round((len(orbit_results) * 24 * 500000 + len(deep_results) * 48 * 2000000) / 1e9, 3),
        min_best_E=min(all_E),
        median_best_E=round(float(np.median(all_E)), 2),
        min_bt_across_164=min(r["min_bt"] for r in orbit_results),
        min_K_across_164=min(r["min_K"] for r in orbit_results),
        max_sq_across_164=max(r["max_sq"] for r in orbit_results),
        top5_orbits=ranked[:5],
        deep_results=deep_results,
        total_secs=round(time.time() - t_all, 2),
    )
    print(f"\nSUMMARY: min_best_E={summary['min_best_E']}, median={summary['median_best_E']}, "
          f"min_bt={summary['min_bt_across_164']}, min_K={summary['min_K_across_164']}, "
          f"max_sq={summary['max_sq_across_164']} ({summary['total_secs']:.1f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_offset_sa_scan.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end), common raw1 reset, all nine exposed panels, 60 weak ties only; single-trigger moving swap (if p==p_star: swap(p_star,p_star+D); rot(S)) across all 6,642 (D,S) pairs (exact S=0 exclusion + 164-orbit calibrated SA scan)",
        s0_exact=dict(control_survivors=len(surv_ctrl), real_pairs_checked=n_checked_real, real_survivors=len(surv_real)),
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
