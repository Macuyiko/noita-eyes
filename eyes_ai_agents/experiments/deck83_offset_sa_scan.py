"""Complete 83-orbit blind initial-deck recovery scan for 83-card Moving-Swap + Rotation
ciphers (NO hidden card!) under the 60 repeat-supported weak ties:
  emit c = deck[p]; swap(deck[p], deck[(p + D) % 83]); rot(deck, S).

Model (Naugam-83 / Guarded-83 general family, NO hidden card):
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (hold2_offset.ties). No language, alphabet-layout, or extra
  alignment assumptions.
  - Arbitrary active head subset H subset 0..82 of any size K <= 83.
  - Includes ALL guarded bank configurations (e.g. H = 0..K-1 with K <= 41 and
    (D - S) % 83 in [K, 83 - K], which structurally guarantee lag-1 == 0 without
    any hidden card, as well as classic Naugam83 (D=33, S=8) and arbitrary layouts).

Exact Symmetry Reduction (all 82 * 83 = 6,806 non-trivial (D, S) pairs):
  Because 83 is prime, every nonzero stride S in 1..82 has a multiplicative
  inverse u = S^{-1} mod 83 in Z_83*, mapping (D, S) -> ((u*D) % 83, 1) losslessly!
  - S != 0, D != 0 (6,724 pairs): 82 canonical orbits (D in 1..82, S = 1).
  - S == 0, D != 0 (82 pairs):     1 canonical orbit  (D = 1, S = 0) via u = D^{-1}.
  - D == 0 (pure fixed shuffle pi in S_83, all 83! = 3.95e124 permutations):
    checked directly on raw 60 weak ties (any repeated raw symbol at equal dt
    with distinct tied partners excludes all 83! fixed shuffles at any K <= 83).

Algorithm:
  Exact O(1)-rotation Numba 9-panel raw-83 decryptor (directly on all 1,027
  body cells raw[1, end), no peeling) minimizing smooth energy:
    E(d0) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)
  with 1/6 targeted +/-D swaps and 5/6 random transpositions (24 restarts x 1M
  steps = 24M full 9-panel evals/orbit; 1.992B evals across 83 orbits), plus
  48 x 3M deep follow-up on the top 3 orbits and any anomaly (min_bt == 0 or
  best_E < -900). Any zero-tie hit undergoes exact 1,027-cell raw forward replay.

Scope note (AGENTS.md):
  - Fixed S_83 check is an exact deductive check (at any K <= 83).
  - The 83-orbit SA scan is a calibrated heuristic recovery search, NOT a formal
    deductive exclusion; sensitivity is calibrated against 6 matched Zipfian
    plants (K = 26, 37, 41 [D=55/S=14, D=42/S=1, D=33/S=8], 60) and 2 mismatched
    nulls under the identical 24 x 1M budget.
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

SRC = Path(__file__).resolve()


def enc_deck83(pts, deck0, heads, D_val, S_val):
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            q = (p + D_val) % 83
            d[p], d[q] = d[q], d[p]
            d[:] = d[S_val:83] + d[:S_val]
        rows[k] = r
    return rows


def pack_raw83(corp_dict, tie_list):
    seqs = []
    offs = [0]
    pos_in_flat = {}
    for k in PNAMES:
        s = corp_dict[k][1:]
        for j, c in enumerate(s):
            pos_in_flat[(k, j + 1)] = offs[-1] + j
        seqs.extend(s)
        offs.append(len(seqs))
    t_u = np.array([pos_in_flat[u] for u, v in tie_list], dtype=np.int32)
    t_v = np.array([pos_in_flat[v] for u, v in tie_list], dtype=np.int32)
    return np.array(seqs, dtype=np.int32), np.array(offs, dtype=np.int32), t_u, t_v


def check_fixed_s83_exact(corp_dict, tie_list):
    """Check if two raw weak ties share equal dt and equal first-side raw symbol with distinct second-side symbols."""
    seen = {}
    conflicts = []
    for u, v in tie_list:
        for a, b in [(u, v), (v, u)]:
            dt = b[1] - a[1]
            ca = corp_dict[a[0]][a[1]]
            cb = corp_dict[b[0]][b[1]]
            key = (dt, ca)
            if key in seen and seen[key][1] != cb:
                conflicts.append(dict(dt=dt, raw_a=ca, tie1=seen[key][0], raw_b1=seen[key][1], tie2=[list(a), list(b)], raw_b2=cb))
            else:
                seen[key] = ([list(a), list(b)], cb)
    return conflicts


@njit
def eval_deck83(d0, seqs, offs, t_u, t_v, D_val, S_val):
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
def run_sa_deck83(seqs, offs, t_u, t_v, D_val, S_val, n_restarts, n_steps, seed_base):
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_decks = np.empty((n_restarts, 83), dtype=np.int32)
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
        cur_E, cur_bt, cur_K, cur_sq = eval_deck83(d0, seqs, offs, t_u, t_v, D_val, S_val)
        b_E, b_bt, b_K, b_sq = cur_E, cur_bt, cur_K, cur_sq
        for q in range(83):
            b_d0[q] = d0[q]
        T0 = 40.0
        T1 = 0.25
        ratio = (T1 / T0) ** (1.0 / n_steps)
        temp = T0
        for step in range(n_steps):
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            mv = int(st % np.uint64(6))
            st ^= st << np.uint64(13)
            st ^= st >> np.uint64(7)
            st ^= st << np.uint64(17)
            i = np.int64(st % np.uint64(83))
            if mv == 0:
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
            nE, nbt, nK, nsq = eval_deck83(d0, seqs, offs, t_u, t_v, D_val, S_val)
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
    return best_Es, best_bts, best_Ks, best_sqs, best_decks


def verify_deck83_1027(deck0, D_v, S_v):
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
            q = (p + D_v) % 83
            d[p], d[q] = d[q], d[p]
            d[:] = d[S_v:83] + d[:S_v]
        assert ct == CORP[k][1:]
        p_by_panel[k] = ps
        total += len(ct)
    for (k1, i1), (k2, i2) in ties:
        assert p_by_panel[k1][i1 - 1] == p_by_panel[k2][i2 - 1]
    assert total == 1027
    return dict(K_verified=len(used), total_cells=total, deck0_sha256=hashlib.sha256(bytes(deck0)).hexdigest())


def main():
    t_all = time.time()
    print("=== 0. Exact Fixed-Shuffle S_83 Check (All 83! = 3.95e124 Input-Independent Permutations) ===", flush=True)
    s83_conflicts = check_fixed_s83_exact(CORP, ties)
    print(f"  Raw-83 fixed-shuffle conflicts on 60 weak ties: {len(s83_conflicts)} (sample: {s83_conflicts[:2]})", flush=True)

    print("\n=== 1. Calibrated SA Controls (6 Matched Plants K=26..60 + 2 Nulls, 24x1M) ===", flush=True)
    ctrl_specs = [
        ("D83_K26_D55_S14",  26, 55, 14, True,  None),
        ("D83_K37_D55_S14",  37, 55, 14, True,  None),
        ("D83_K41_D55_S14",  41, 55, 14, True,  None),
        ("D83_K41_D42_S1",   41, 42,  1, True,  None),
        ("D83_K41_D33_S8",   41, 33,  8, False, None),
        ("D83_K60_D17_S1",   60, 17,  1, False, None),
        ("NULL_WRONG_D15",   41, 55, 14, True,  15),
        ("NULL_WRONG_S0",    41, 55, 14, True,  -1),
    ]
    controls = []
    for label, K, D_v, S_v, contig, override_D in ctrl_specs:
        seed = 227250 + K * 10 + D_v
        pts = make_zipf_pts(K, seed)
        rng = random.Random(seed)
        deck0 = rng.sample(range(83), 83)
        heads = list(range(K)) if contig else rng.sample(range(83), K)
        rows = enc_deck83(pts, deck0, heads, D_v, S_v)
        seqs, offs, t_u, t_v = pack_raw83(rows, ties)
        if override_D == -1:
            D_can, S_can = 1, 0
        else:
            u = pow(S_v, -1, 83)
            D_can = (u * D_v) % 83 if override_D is None else override_D
            S_can = 1
        t0 = time.time()
        Es, bts, Ks, sqs, _ = run_sa_deck83(seqs, offs, t_u, t_v, D_can, S_can, 24, 1000000, 610000 + seed)
        bi = int(np.argmin(Es))
        rec = dict(
            label=label, K_plant=K, D_plant=D_v, S_plant=S_v, contiguous_bank=contig,
            D_eval=D_can, S_eval=S_can,
            best_E=round(float(Es[bi]), 2), bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)),
            key_sha256=hashlib.sha256(bytes(deck0 + heads + [D_v, S_v])).hexdigest(),
            secs=round(time.time() - t0, 2),
        )
        controls.append(rec)
        print(f"  {label:18s} (D_ev={D_can:2d},S={S_can}): best_E={rec['best_E']:8.2f}, "
              f"bt={rec['bt']:2d} (min {rec['min_bt']:2d}), K={rec['K']:2d}, sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    print("\n=== 2. Complete 83-Orbit Blind SA Scan on Real Corpus (100% of 6,806 (D,S) Pairs, 24x1M = 1.992B evals) ===", flush=True)
    seqs, offs, t_u, t_v = pack_raw83(CORP, ties)
    orbits = [(D_v, 1) for D_v in range(1, 83)] + [(1, 0)]
    assert len(orbits) == 83
    orbit_results = []
    for idx, (D_v, S_v) in enumerate(orbits):
        t0 = time.time()
        Es, bts, Ks, sqs, _ = run_sa_deck83(seqs, offs, t_u, t_v, D_v, S_v, 24, 1000000, 400000 + idx * 100)
        bi = int(np.argmin(Es))
        rec = dict(
            D=D_v, S=S_v,
            best_E=round(float(Es[bi]), 2),
            bt=int(bts[bi]), K=int(Ks[bi]), sq=int(sqs[bi]),
            min_bt=int(np.min(bts)), min_K=int(np.min(Ks)), max_sq=int(np.max(sqs)),
            secs=round(time.time() - t0, 2),
        )
        orbit_results.append(rec)
        if rec["min_bt"] <= 5 or rec["best_E"] < -750.0 or (idx + 1) % 10 == 0 or (idx + 1) == len(orbits):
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
        if (r["min_bt"] == 0 or r["best_E"] < -900.0) and (r["D"], r["S"]) not in seen_ds:
            seen_ds.add((r["D"], r["S"]))
            top_targets.append((r["D"], r["S"]))

    print(f"\n=== 3. Deep Follow-Up (48 x 3M steps) on Top {len(top_targets)} Orbits: {top_targets} ===", flush=True)
    deep_results = []
    for D_v, S_v in top_targets:
        t0 = time.time()
        Es, bts, Ks, sqs, decks = run_sa_deck83(seqs, offs, t_u, t_v, D_v, S_v, 48, 3000000, 910000 + D_v * 10 + S_v)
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
            d0_list = [int(x) for x in decks[bi0]]
            rec["zero_tie_E"] = round(float(Es[bi0]), 2)
            rec["zero_tie_K"] = int(Ks[bi0])
            rec["zero_tie_sq"] = int(sqs[bi0])
            rec["verified_1027"] = verify_deck83_1027(d0_list, D_v, S_v)
        deep_results.append(rec)
        print(f"  DEEP (D={D_v:2d}, S={S_v}): best_E={rec['best_E']:8.2f}, bt={rec['bt']:2d} (min {rec['min_bt']:2d}), "
              f"K={rec['K']:2d} (min {rec['min_K']:2d}), sq={rec['sq']:6d} ({rec['secs']:.2f}s)", flush=True)

    all_E = [r["best_E"] for r in orbit_results]
    summary = dict(
        fixed_s83_conflicts=len(s83_conflicts),
        orbits_scanned=len(orbit_results),
        total_pairs_covered=6806,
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

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_single_trig_offset_sa_scan.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end) (1027 body cells), common raw1 reset, all nine exposed panels, 60 weak ties only; 83-card moving-swap + rotation (NO hidden card) across ALL 83 canonical orbits covering 100% of 6,806 (D,S) pairs + fixed S_83 check",
        fixed_s83_conflicts=s83_conflicts,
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
