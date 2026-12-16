"""Complete 166-orbit blind joint (deck, trigger-subset) recovery scan for Arbitrary
Two-Class Moving-Swap ciphers under the 60 repeat-supported weak ties:
  emit c = deck[p]; swap(p, 82); if p in T_sub: swap(p, p + D); rot(S).

Model:
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 weak ties only.
  No language, head-layout, class-size, or extra alignment assumptions.
  An arbitrary unknown subset T_sub subset 0..81 (all 2^82 subsets: empty,
  single-trigger, vowels, consonants, digits, uppercase, Naugam-style 2-class
  splits, or unconditional full set) triggers swap(p, (p + D) % 82) before rot(S).

Exact Symmetry Reduction (all 81 * 82 = 6,642 non-trivial (D, S) pairs x 2^82 triggers):
  Odd unit scaling u in Z_82* maps T_sub -> u * T_sub (still arbitrary subset of 0..81)
  and reduces all 6,642 (D, S) pairs losslessly to 166 canonical orbits:
    - S = 1,  D in 1..81  (81 orbits; all 40 odd S != 41)
    - S = 2,  D in 1..81  (81 orbits; all 40 even S != 0)
    - S = 41, D in {1, 2} (2 orbits; D = 41 already excluded at any K by N2261/N2266)
    - S = 0,  D in {1, 2} (2 orbits)

Algorithm:
  Exact O(1)-rotation Numba 9-panel decryptor jointly optimizing BOTH the 82-card
  initial active deck d1 AND the 82-bit trigger mask trig[0..81] via simulated
  annealing minimizing smooth energy:
    E(d1, trig) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)
  with 30% single-bit trigger flips, 10% targeted +/-D deck swaps, and 60% random
  deck transpositions, initialized across diverse trigger densities (5%..80%).
  Budget: 24 restarts x 1M steps = 24M full 9-panel evals/orbit (3.984B evals
  across 166 orbits), plus 48 x 3M deep follow-up on the top 3 orbits and any
  anomaly (min_bt == 0 or best_E < -1000). Any zero-tie hit undergoes exact
  1,027-cell raw forward encryption replay verification.

Scope note (AGENTS.md):
  Simulated annealing is a calibrated heuristic recovery search, NOT a formal
  deductive exclusion. Sensitivity is calibrated under the identical 24 x 1M
  budget against 6 matched natural-language/Zipfian plants (K = 30..60, 5..25
  unknown triggers, odd & even strides) and 2 mismatched nulls (wrong D; wrong D,S).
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
from hold2_offset_sa_scan import PNAMES, pack_instance
from hold2_single_trig_offset_sa_scan import make_zipf_pts

SRC = Path(__file__).resolve()


def enc_twoclass_trig(pts, deck0, heads, trig_set, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            if p in trig_set:
                q = (p + D_val) % 82
                d[p], d[q] = d[q], d[p]
            d[:82] = d[S_val:82] + d[:S_val]
        rows[k] = r
    return rows


@njit
def eval_twoclass_trig(d1, trig, seqs, offs, t_u, t_v, D_val, S_val):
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
            if trig[p] != 0:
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
def run_sa_twoclass(seqs, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed_base):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_decks = np.empty((n_restarts, 82), dtype=np.int32)
    best_trigs = np.empty((n_restarts, 82), dtype=np.int8)
    for r in prange(n_restarts):
        st = np.uint64(seed_base + r * 1000003 + 1234567)
        d1 = np.arange(82, dtype=np.int32)
        b_d1 = np.empty(82, dtype=np.int32)
        for i in range(81, 0, -1):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            j = np.int64(st % np.uint64(i + 1))
            tmp = d1[i]
            d1[i] = d1[j]
            d1[j] = tmp
        trig = np.zeros(82, dtype=np.int8)
        b_tr = np.zeros(82, dtype=np.int8)
        thresh = (r % 6) * 15 + 5
        for i in range(82):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            if int(st % np.uint64(100)) < thresh:
                trig[i] = 1
        cur_E, cur_bt, cur_K, cur_sq = eval_twoclass_trig(d1, trig, seqs, offs, t_u, t_v, D_val, S_val)
        b_E, b_bt, b_K, b_sq = cur_E, cur_bt, cur_K, cur_sq
        for q in range(82):
            b_d1[q] = d1[q]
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
                p_bit = np.int64(st % np.uint64(82))
                trig[p_bit] = 1 - trig[p_bit]
                nE, nbt, nK, nsq = eval_twoclass_trig(d1, trig, seqs, offs, t_u, t_v, D_val, S_val)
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
                            b_tr[q] = trig[q]
                else:
                    trig[p_bit] = 1 - trig[p_bit]
            else:
                st ^= st << np.uint64(13)
                st ^= st >> np.uint64(7)
                st ^= st << np.uint64(17)
                i = np.int64(st % np.uint64(82))
                if mv == 3:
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
                nE, nbt, nK, nsq = eval_twoclass_trig(d1, trig, seqs, offs, t_u, t_v, D_val, S_val)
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
                            b_tr[q] = trig[q]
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
            best_trigs[r, q] = b_tr[q]
    return best_Es, best_bts, best_Ks, best_sqs, best_decks, best_trigs


def verify_zero_tie_candidate(d1_syms, trig_bits, D_v, S_v, sym1=66):
    """Independent 1,027-cell raw forward encryption replay check for any bt==0 candidate."""
    trig_set = {p for p, b in enumerate(trig_bits) if b}
    p_by_panel = {}
    used_heads = set()
    for k in PNAMES:
        d = list(d1_syms) + [sym1]
        ps = []
        for i in range(2, len(CORP[k])):
            c = CORP[k][i]
            p = d.index(c)
            assert p < 82
            ps.append(p)
            used_heads.add(p)
            d[p], d[82] = d[82], d[p]
            if p in trig_set:
                q = (p + D_v) % 82
                d[p], d[q] = d[q], d[p]
            d[:82] = d[S_v:82] + d[:S_v]
        p_by_panel[k] = ps
    for (k1, i1), (k2, i2) in ties:
        assert p_by_panel[k1][i1 - 2] == p_by_panel[k2][i2 - 2]
    p1 = min(used_heads)
    d_inv = list(d1_syms)
    if S_v:
        d_inv = d_inv[-S_v:] + d_inv[:-S_v]
    d_inv.append(sym1)
    if p1 in trig_set:
        q1 = (p1 + D_v) % 82
        d_inv[p1], d_inv[q1] = d_inv[q1], d_inv[p1]
    d_inv[p1], d_inv[82] = d_inv[82], d_inv[p1]
    deck0 = d_inv
    total_cells = 0
    for k in PNAMES:
        d = list(deck0)
        ct = []
        for p in [p1] + p_by_panel[k]:
            ct.append(d[p])
            d[p], d[82] = d[82], d[p]
            if p in trig_set:
                q = (p + D_v) % 82
                d[p], d[q] = d[q], d[p]
            d[:82] = d[S_v:82] + d[:S_v]
        assert ct == CORP[k][1:]
        total_cells += len(ct)
    assert total_cells == 1027
    return dict(
        K_verified=len(used_heads),
        n_trig_active=len(trig_set & used_heads),
        total_cells=total_cells,
        deck0_sha256=hashlib.sha256(bytes(deck0)).hexdigest(),
    )


def main():
    t_all = time.time()
    print("=== 1. Calibrated Joint (d1, trig[0..81]) SA Controls (6 Matched Plants + 2 Nulls, 24x1M) ===", flush=True)
    ctrl_specs = [
        ("K30_5TRIG_D3_S1",   30,  5,  3, 1,  3, 1),
        ("K41_8TRIG_D3_S1",   41,  8,  3, 1,  3, 1),
        ("K41_15TRIG_D13_S1", 41, 15, 13, 1, 13, 1),
        ("K41_20TRIG_D17_S2", 41, 20, 17, 2, 17, 2),
        ("K58_15TRIG_D5_S1",  58, 15,  5, 1,  5, 1),
        ("K60_25TRIG_D23_S2", 60, 25, 23, 2, 23, 2),
        ("NULL_WRONG_D",      41, 15, 13, 1, 29, 1),
        ("NULL_WRONG_DS",     41, 15, 13, 1, 29, 2),
    ]
    controls = []
    for label, K, n_tr, D_v, S_v, eD, eS in ctrl_specs:
        seed = 226990 + K * 10 + n_tr + D_v
        pts = make_zipf_pts(K, seed)
        rng = random.Random(seed)
        deck0 = rng.sample(range(83), 83)
        heads = rng.sample(range(82), K)
        trig_set = set(rng.sample(heads, n_tr))
        rows = enc_twoclass_trig(pts, deck0, heads, trig_set, D_v, S_v)
        sym1 = rows[PNAMES[0]][1]
        tr = trace(rows)
        seqs, offs, t_u, t_v, _, _ = pack_instance(tr, ties, sym1=sym1)
        t0 = time.time()
        Es, bts, Ks, sqs, _, trigs = run_sa_twoclass(seqs, offs, t_u, t_v, eD, eS, 24, 1000000, 710000 + seed)
        bi = int(np.argmin(Es))
        rec = dict(
            label=label, K_plant=K, n_trig_plant=n_tr, D_plant=D_v, S_plant=S_v,
            D_eval=eD, S_eval=eS,
            best_E=round(float(Es[bi]), 2), bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)),
            n_trig_mask_best=int(np.sum(trigs[bi])),
            key_sha256=hashlib.sha256(bytes(deck0 + heads + sorted(trig_set) + [D_v, S_v])).hexdigest(),
            secs=round(time.time() - t0, 2),
        )
        controls.append(rec)
        print(f"  {label:18s}: best_E={rec['best_E']:8.2f}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d}, sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    print("\n=== 2. Complete 166-Orbit Blind Joint (d1, trig[0..81]) SA Scan on Real Corpus (24 x 1M = 3.984B evals) ===", flush=True)
    seqs, offs, t_u, t_v, t2i, i2t = pack_instance(T, ties)
    orbits = (
        [(D_v, 1) for D_v in range(1, 82)]
        + [(D_v, 2) for D_v in range(1, 82)]
        + [(1, 41), (2, 41), (1, 0), (2, 0)]
    )
    assert len(orbits) == 166
    orbit_results = []
    for idx, (D_v, S_v) in enumerate(orbits):
        t0 = time.time()
        Es, bts, Ks, sqs, _, _ = run_sa_twoclass(seqs, offs, t_u, t_v, D_v, S_v, 24, 1000000, 500000 + idx * 100)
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
            print(f"  [{idx+1:3d}/166] (D={D_v:2d}, S={S_v:2d}): best_E={rec['best_E']:8.2f}, "
                  f"bt={rec['bt']:2d} (min {rec['min_bt']:2d}), K={rec['K']:2d} (min {rec['min_K']:2d}), "
                  f"sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    ranked = sorted(orbit_results, key=lambda r: r["best_E"])
    top_targets = []
    seen_ds = set()
    for r in ranked[:3]:
        seen_ds.add((r["D"], r["S"]))
        top_targets.append((r["D"], r["S"]))
    for r in orbit_results:
        if (r["min_bt"] == 0 or r["best_E"] < -1000.0) and (r["D"], r["S"]) not in seen_ds:
            seen_ds.add((r["D"], r["S"]))
            top_targets.append((r["D"], r["S"]))

    print(f"\n=== 3. Deep Follow-Up (48 x 3M steps) on Top {len(top_targets)} Orbits: {top_targets} ===", flush=True)
    deep_results = []
    for D_v, S_v in top_targets:
        t0 = time.time()
        Es, bts, Ks, sqs, decks, trigs = run_sa_twoclass(seqs, offs, t_u, t_v, D_v, S_v, 48, 3000000, 920000 + D_v * 10 + S_v)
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
            d1_syms = [int(i2t[int(x)]) for x in decks[bi0]]
            tb = [int(x) for x in trigs[bi0]]
            rec["zero_tie_E"] = round(float(Es[bi0]), 2)
            rec["zero_tie_K"] = int(Ks[bi0])
            rec["zero_tie_sq"] = int(sqs[bi0])
            rec["verified_1027"] = verify_zero_tie_candidate(d1_syms, tb, D_v, S_v)
        deep_results.append(rec)
        print(f"  DEEP (D={D_v:2d}, S={S_v:2d}): best_E={rec['best_E']:8.2f}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d} (min {rec['min_K']:2d}), sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    all_E = [r["best_E"] for r in orbit_results]
    summary = dict(
        orbits_scanned=len(orbit_results),
        total_ciphers_represented="6,642 * 2^82 = 3.21e28",
        total_evals_billions=round((len(orbit_results) * 24 * 1000000 + len(deep_results) * 48 * 3000000) / 1e9, 3),
        min_best_E=min(all_E),
        median_best_E=round(float(np.median(all_E)), 2),
        min_bt_across_166=min(r["min_bt"] for r in orbit_results),
        min_K_across_166=min(r["min_K"] for r in orbit_results),
        max_sq_across_166=max(r["max_sq"] for r in orbit_results),
        top5_orbits=ranked[:5],
        deep_results=deep_results,
        total_secs=round(time.time() - t_all, 2),
    )
    print(f"\nSUMMARY: min_best_E={summary['min_best_E']}, median={summary['median_best_E']}, "
          f"min_bt={summary['min_bt_across_166']}, min_K={summary['min_K_across_166']}, "
          f"max_sq={summary['max_sq_across_166']} ({summary['total_secs']:.1f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_offset_sa_scan.py", EXP_DIR / "hold2_single_trig_offset_sa_scan.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end), common raw1 reset, all nine exposed panels, 60 weak ties only; arbitrary two-class moving swap (if p in T_sub: swap(p,p+D); rot(S)) across all 166 canonical (D,S) orbits x all 2^82 trigger subsets (calibrated joint SA scan)",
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
