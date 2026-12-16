"""
N2309 — Calibrated Blind SA Scan of User #16 #4 Local Interval-Reversal & Rotating Card-Slide
Ciphers Across BOTH 82+1 Hidden-Card and Raw-83 Decks (996 Canonical Orbits, 1.3B+ Evals).

Covers four completely untested non-swap per-character local-window + global-rotation families
(extending User #16 #4 Row 2 "Circular rotations + Reverse an interval centred on the selected
position" and extending N2297's S=0-only Solitaire card-slide scan to ALL non-zero rotations S):

  1. H82_REV_ROT   (168 canonical orbits: w in {3,4,5,6} x S in 0..41, covers 100% of S in 0..81):
       emit c = deck[p]; swap(deck[p], deck[82]);
       reverse interval of length w centered on p in deck[:82];
       rot(deck[:82], S).
  2. H82_SLIDE_ROT (328 canonical orbits: d in {2,3,4,5} x S in 0..81, covers 100% of +-d x all S):
       emit c = deck[p]; swap(deck[p], deck[82]);
       slide card at p forward d slots to (p+d)%82 in deck[:82];
       rot(deck[:82], S).
  3. R83_ROT_REV   (168 canonical orbits: w in {3,4,5,6} x S in 0..41, covers 100% of S in 0..82):
       emit c = deck[p]; rot(deck, S);
       reverse interval of length w centered on p in deck[:83].
  4. R83_ROT_SLIDE (332 canonical orbits: d in {2,3,4,5} x S in 0..82, covers 100% of +-d x all S):
       emit c = deck[p]; rot(deck, S);
       slide card at p forward d slots to (p+d)%83 in deck[:83].

Strict Methodological Compliance:
  - Sole corpus: data/corpus.json raw[1, end) (1,027 body cells), zero-based header-inclusive.
  - Strictly the 60 repeat-supported weak ties only (from hold2_offset.py), zero language/layout/K cap.
  - Keeps K = 26, 29 (Finnish), 37, 41, 52, 58, 60, 82 all live.
  - Exact pure-Python roundtrip verification asserted for all 4 families before any search.
  - 16 matched planted & null controls (K=29, 41, 58 + NULL across all 4 families at IDENTICAL
    8x150k = 1.2M evals/orbit budget) + deep 24x500k = 12M IC & MLE passes on top target orbits.
"""

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit, prange

EXP_DIR = Path(__file__).resolve().parent
ROOT = EXP_DIR.parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

import hold2_offset as ho  # noqa: E402
import hold2_offset_sa_scan as hs  # noqa: E402

SCRIPT_PATH = Path(__file__).resolve()
CORPUS_PATH = ROOT / "data" / "corpus.json"
OUT_JSON = SCRIPT_PATH.with_suffix(".json")

CORP = ho.D
TIES = ho.ties
PNAMES = hs.PNAMES

R83_LENS = np.array([len(CORP[m]) - 1 for m in PNAMES], dtype=np.int32)
R83_OFFS = np.zeros(len(PNAMES) + 1, dtype=np.int32)
R83_OFFS[1:] = np.cumsum(R83_LENS)
R83_TOT = int(R83_OFFS[-1])
R83_CT = np.empty(R83_TOT, dtype=np.int32)
_pm = {}
for _mi, _m in enumerate(PNAMES):
    for _j, _c in enumerate(CORP[_m][1:]):
        _idx = int(R83_OFFS[_mi]) + _j
        R83_CT[_idx] = _c
        _pm[(_m, _j + 1)] = _idx
TU = np.array([_pm[a] for a, b in TIES], dtype=np.int32)
TV = np.array([_pm[b] for a, b in TIES], dtype=np.int32)
N_TIES = len(TU)
NLOGN = np.array([0.0] + [n * np.log(float(n)) for n in range(1, R83_TOT + 2)], dtype=np.float64)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------- Independent Pure-Python Encryptors (for exact roundtrip verification & controls) ----------

def py_encrypt(pt_flat, offs, P0, fam, S, w):
    """Independent pure-Python encryptor for all 4 families."""
    ct = np.empty(len(pt_flat), dtype=np.int32)
    for m in range(len(offs) - 1):
        s0, s1 = int(offs[m]), int(offs[m + 1])
        if fam in (0, 1):  # H82
            D = list(P0[:82])
            hc = int(P0[82])
            for idx in range(s0, s1):
                p = int(pt_flat[idx])
                c = D[p]
                ct[idx] = c
                D[p], hc = hc, c
                if fam == 0:  # rev_around(p, w)
                    base = (p - w // 2) % 82
                    idxs = [(base + j) % 82 for j in range(w)]
                    vals = [D[x] for x in reversed(idxs)]
                    for x, v in zip(idxs, vals):
                        D[x] = v
                else:  # slide(p -> p + w)
                    val = D[p]
                    for j in range(w):
                        D[(p + j) % 82] = D[(p + j + 1) % 82]
                    D[(p + w) % 82] = val
                D = D[S:] + D[:S]
        else:  # R83
            D = list(P0[:83])
            for idx in range(s0, s1):
                p = int(pt_flat[idx])
                ct[idx] = D[p]
                D = D[S:] + D[:S]
                if fam == 2:  # rev_around(p, w)
                    base = (p - w // 2) % 83
                    idxs = [(base + j) % 83 for j in range(w)]
                    vals = [D[x] for x in reversed(idxs)]
                    for x, v in zip(idxs, vals):
                        D[x] = v
                else:  # slide(p -> p + w)
                    val = D[p]
                    for j in range(w):
                        D[(p + j) % 83] = D[(p + j + 1) % 83]
                    D[(p + w) % 83] = val
    return ct


# ---------- Fast O(w) Circular-Phase Numba Decoders & Evaluators ----------

@njit
def eval_deck(ct, offs, tu, tv, P0, fam, S, w, use_mle, nlogn, out, cnt):
    """
    Exact O(w) circular-phase decoder + objective evaluator.
    fam: 0 = H82_REV_ROT, 1 = H82_SLIDE_ROT, 2 = R83_ROT_REV, 3 = R83_ROT_SLIDE.
    Returns (energy, ic_term, bt, ill, k_used).
    """
    N = len(ct)
    ill = 0
    if fam <= 1:
        M = 82
        phys = np.empty(82, dtype=np.int32)
        invp = np.empty(83, dtype=np.int32)
        for m in range(9):
            for i in range(82):
                v = P0[i]
                phys[i] = v
                invp[v] = i
            hc = P0[82]
            invp[hc] = -1
            phase = 0
            s0 = offs[m]
            s1 = offs[m + 1]
            for idx in range(s0, s1):
                c = ct[idx]
                pos = invp[c]
                if pos < 0:
                    ill += 1
                    out[idx] = 82
                    continue
                p = pos - phase
                if p < 0:
                    p += 82
                out[idx] = p
                phys[pos] = hc
                invp[hc] = pos
                hc = c
                invp[c] = -1
                if fam == 0:
                    base = pos - (w >> 1)
                    if base < 0:
                        base += 82
                    for j in range(w >> 1):
                        a = base + j
                        if a >= 82:
                            a -= 82
                        b = base + w - 1 - j
                        if b >= 82:
                            b -= 82
                        va = phys[a]
                        vb = phys[b]
                        phys[a] = vb
                        phys[b] = va
                        invp[va] = b
                        invp[vb] = a
                else:
                    val = phys[pos]
                    cur = pos
                    for j in range(w):
                        nxt = cur + 1
                        if nxt >= 82:
                            nxt -= 82
                        vn = phys[nxt]
                        phys[cur] = vn
                        invp[vn] = cur
                        cur = nxt
                    phys[cur] = val
                    invp[val] = cur
                phase += S
                if phase >= 82:
                    phase -= 82
    else:
        M = 83
        phys = np.empty(83, dtype=np.int32)
        invp = np.empty(83, dtype=np.int32)
        for m in range(9):
            for i in range(83):
                v = P0[i]
                phys[i] = v
                invp[v] = i
            phase = 0
            s0 = offs[m]
            s1 = offs[m + 1]
            for idx in range(s0, s1):
                c = ct[idx]
                p = invp[c] - phase
                if p < 0:
                    p += 83
                out[idx] = p
                phase += S
                if phase >= 83:
                    phase -= 83
                if fam == 2:
                    base = phase + p - (w >> 1)
                    if base < 0:
                        base += 83
                    elif base >= 83:
                        base -= 83
                    for j in range(w >> 1):
                        a = base + j
                        if a >= 83:
                            a -= 83
                        b = base + w - 1 - j
                        if b >= 83:
                            b -= 83
                        va = phys[a]
                        vb = phys[b]
                        phys[a] = vb
                        phys[b] = va
                        invp[va] = b
                        invp[vb] = a
                else:
                    base = phase + p
                    if base >= 83:
                        base -= 83
                    val = phys[base]
                    cur = base
                    for j in range(w):
                        nxt = cur + 1
                        if nxt >= 83:
                            nxt -= 83
                        vn = phys[nxt]
                        phys[cur] = vn
                        invp[vn] = cur
                        cur = nxt
                    phys[cur] = val
                    invp[val] = cur

    bt = 0
    for i in range(len(tu)):
        if out[tu[i]] != out[tv[i]]:
            bt += 1

    for i in range(83):
        cnt[i] = 0
    for i in range(N):
        cnt[out[i]] += 1

    k_used = 0
    if use_mle:
        ent = 0.0
        for i in range(M):
            ci = cnt[i]
            if ci > 0:
                k_used += 1
                ent -= nlogn[ci]
        stat_e = ent + nlogn[N]
        energy = stat_e + 2.0 * bt + 60.0 * ill
        return energy, stat_e, bt, ill, k_used
    else:
        sq = 0
        for i in range(M):
            ci = cnt[i]
            if ci > 0:
                k_used += 1
                sq += ci * (ci - 1)
        ic_e = -float(sq) / float(N)
        # Smooth calibrated objective (matches task-12827 22-41pt recovery, gentle 0.35 tie guidance!)
        energy = ic_e + 0.35 * bt + 60.0 * ill
        return energy, ic_e, bt, ill, k_used


@njit
def sa_single_orbit(ct, offs, tu, tv, fam, S, w, use_mle, nlogn, n_restarts, n_steps, seed0):
    N = len(ct)
    out = np.empty(N, dtype=np.int32)
    cnt = np.empty(83, dtype=np.int32)
    best_e = 1e18
    best_stat = 1e18
    best_bt = 999
    best_ill = 999
    best_k = 83
    best_P0 = np.arange(83, dtype=np.int32)

    T0 = 15.0 if use_mle else 1.8
    T1 = 0.05 if use_mle else 0.005
    ratio = T1 / T0

    for r in range(n_restarts):
        np.random.seed(seed0 + r * 10007)
        P0 = np.arange(83, dtype=np.int32)
        for i in range(82, 0, -1):
            j = np.random.randint(0, i + 1)
            P0[i], P0[j] = P0[j], P0[i]
        cur_e, cur_st, cur_bt, cur_ill, cur_k = eval_deck(
            ct, offs, tu, tv, P0, fam, S, w, use_mle, nlogn, out, cnt
        )
        if cur_e < best_e:
            best_e = cur_e; best_stat = cur_st; best_bt = cur_bt; best_ill = cur_ill; best_k = cur_k
            for i in range(83):
                best_P0[i] = P0[i]

        for step in range(n_steps):
            T = T0 * (ratio ** (step / n_steps))
            a = np.random.randint(0, 83)
            b = np.random.randint(0, 83)
            if a == b:
                continue
            P0[a], P0[b] = P0[b], P0[a]
            ne, nst, nbt, nill, nk = eval_deck(
                ct, offs, tu, tv, P0, fam, S, w, use_mle, nlogn, out, cnt
            )
            if ne <= cur_e or np.random.random() < np.exp((cur_e - ne) / T):
                cur_e = ne
                if ne < best_e:
                    best_e = ne; best_stat = nst; best_bt = nbt; best_ill = nill; best_k = nk
                    for i in range(83):
                        best_P0[i] = P0[i]
            else:
                P0[a], P0[b] = P0[b], P0[a]
    return best_e, best_stat, best_bt, best_ill, best_k, best_P0


@njit(parallel=True)
def sweep_controls_par(cts_2d, offs, tu, tv, fams, Ss, ws, use_mle, nlogn, n_restarts, n_steps, seed_base):
    n = len(fams)
    res_e = np.empty(n, dtype=np.float64)
    res_st = np.empty(n, dtype=np.float64)
    res_bt = np.empty(n, dtype=np.int32)
    res_ill = np.empty(n, dtype=np.int32)
    res_k = np.empty(n, dtype=np.int32)
    for i in prange(n):
        e, st, bt, ill, ku, _ = sa_single_orbit(
            cts_2d[i], offs, tu, tv, fams[i], Ss[i], ws[i],
            use_mle, nlogn, n_restarts, n_steps, seed_base + i * 131
        )
        res_e[i] = e; res_st[i] = st; res_bt[i] = bt; res_ill[i] = ill; res_k[i] = ku
    return res_e, res_st, res_bt, res_ill, res_k


@njit(parallel=True)
def sweep_orbits(ct, offs, tu, tv, orbits_fam, orbits_S, orbits_w, use_mle, nlogn, n_restarts, n_steps, seed_base):
    n = len(orbits_fam)
    res_e = np.empty(n, dtype=np.float64)
    res_st = np.empty(n, dtype=np.float64)
    res_bt = np.empty(n, dtype=np.int32)
    res_ill = np.empty(n, dtype=np.int32)
    res_k = np.empty(n, dtype=np.int32)
    for i in prange(n):
        e, st, bt, ill, ku, _ = sa_single_orbit(
            ct, offs, tu, tv, orbits_fam[i], orbits_S[i], orbits_w[i],
            use_mle, nlogn, n_restarts, n_steps, seed_base + i * 97
        )
        res_e[i] = e; res_st[i] = st; res_bt[i] = bt; res_ill[i] = ill; res_k[i] = ku
    return res_e, res_st, res_bt, res_ill, res_k


# ---------- Planted Plaintext Generator (respecting exact 60 weak ties!) ----------

def make_planted_pt(K, seed, flat_unif=False):
    rng = np.random.default_rng(seed)
    if flat_unif:
        probs = np.ones(K, dtype=np.float64) / K
    else:
        # Zipfian natural-language-like distribution over K symbols
        ranks = np.arange(1, K + 1, dtype=np.float64)
        probs = 1.0 / (ranks ** 1.05)
        probs /= probs.sum()
    pt = rng.choice(K, size=R83_TOT, p=probs).astype(np.int32)
    # Enforce exact 60 weak ties via union-find so all transitive chains agree!
    parent = list(range(R83_TOT))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in zip(TU, TV):
        ru, rv = find(int(u)), find(int(v))
        if ru != rv:
            parent[rv] = ru
    for i in range(R83_TOT):
        pt[i] = pt[find(i)]
    return pt


def main():
    t0 = time.time()
    FAM_NAMES = ["H82_REV_ROT", "H82_SLIDE_ROT", "R83_ROT_REV", "R83_ROT_SLIDE"]

    # 1. Exact pure-Python vs Numba roundtrip verification across all 4 families
    print("=== 1. EXACT ROUNDTRIP VERIFICATION (ALL 4 FAMILIES) ===", flush=True)
    rng_v = np.random.default_rng(23080)
    out_buf = np.empty(R83_TOT, dtype=np.int32)
    cnt_buf = np.empty(83, dtype=np.int32)
    for fam, S, w in [(0, 17, 5), (1, 23, 4), (2, 31, 5), (3, 37, 4)]:
        P0 = rng_v.permutation(83).astype(np.int32)
        pt = make_planted_pt(29, 23080 + fam)
        ct = py_encrypt(pt, R83_OFFS, P0, fam, S, w)
        e, st, bt, ill, ku = eval_deck(ct, R83_OFFS, TU, TV, P0, fam, S, w, False, NLOGN, out_buf, cnt_buf)
        assert ill == 0 and bt == 0 and np.array_equal(out_buf, pt), f"Roundtrip FAILED for fam={fam}!"
        print(f"  {FAM_NAMES[fam]:14s} (S={S:2d}, w={w}): roundtrip 1027/1027 EXACT, bt=0, ill=0, true_E={e:.2f}", flush=True)

    # 2. Matched Planted & Null Controls (8 x 150k = 1.2M evals/orbit, identical to main scan!)
    print("\n=== 2. MATCHED PLANTED & NULL CONTROLS (8 x 150k = 1.2M evals) ===", flush=True)
    N_REP = 8
    N_STEPS = 150000
    ctrl_specs = [
        ("H82_REV_K29_w4",   0, 17, 4, 29, False, False),
        ("H82_REV_K41_w4",   0, 29, 4, 41, False, False),
        ("H82_REV_K58_w3",   0, 11, 3, 58, False, False),
        ("H82_REV_K29_w6",   0, 23, 6, 29, False, False),
        ("H82_SLIDE_K29_d3", 1, 19, 3, 29, False, False),
        ("H82_SLIDE_K41_d5", 1, 31, 5, 41, False, False),
        ("H82_SLIDE_K58_d4", 1, 13, 4, 58, False, False),
        ("R83_REV_K29_w4",   2, 31, 4, 29, False, False),
        ("R83_REV_K41_w4",   2, 41, 4, 41, False, False),
        ("R83_REV_K29_w6",   2, 37, 6, 29, False, False),
        ("R83_SLIDE_K29_d3", 3, 31, 3, 29, False, False),
        ("R83_SLIDE_K41_d5", 3, 41, 5, 41, False, False),
        # Null controls (randomly shuffled corpus body preserving no lag-1? Random perm of R83_CT)
        ("NULL_H82_REV_w4",  0, 17, 4, 0,  False, True),
        ("NULL_H82_SLD_d3",  1, 19, 3, 0,  False, True),
        ("NULL_R83_REV_w4",  2, 31, 4, 0,  False, True),
        ("NULL_R83_SLD_d3",  3, 31, 3, 0,  False, True),
    ]
    ctrl_cts = np.empty((len(ctrl_specs), R83_TOT), dtype=np.int32)
    ctrl_fams = np.empty(len(ctrl_specs), dtype=np.int32)
    ctrl_Ss = np.empty(len(ctrl_specs), dtype=np.int32)
    ctrl_ws = np.empty(len(ctrl_specs), dtype=np.int32)
    ctrl_true_es = []
    for ci, (cname, fam, S, w, K, use_mle, is_null) in enumerate(ctrl_specs):
        rng_c = np.random.default_rng(230800 + ci)
        if is_null:
            ct = rng_c.permutation(R83_CT).astype(np.int32)
            for m in range(9):
                for j in range(R83_OFFS[m] + 1, R83_OFFS[m + 1]):
                    if ct[j] == ct[j - 1]:
                        ct[j] = (ct[j] + 1) % 83
            ctrl_true_es.append(None)
        else:
            P0 = rng_c.permutation(83).astype(np.int32)
            pt = make_planted_pt(K, 230900 + ci)
            ct = py_encrypt(pt, R83_OFFS, P0, fam, S, w)
            true_e, _, _, _, _ = eval_deck(ct, R83_OFFS, TU, TV, P0, fam, S, w, use_mle, NLOGN, out_buf, cnt_buf)
            ctrl_true_es.append(round(float(true_e), 2))
        ctrl_cts[ci] = ct
        ctrl_fams[ci] = fam
        ctrl_Ss[ci] = S
        ctrl_ws[ci] = w

    ce, cst, cbt, cill, ck = sweep_controls_par(
        ctrl_cts, R83_OFFS, TU, TV, ctrl_fams, ctrl_Ss, ctrl_ws, False, NLOGN, N_REP, N_STEPS, 50000
    )
    ctrl_results = []
    for ci, (cname, fam, S, w, K, use_mle, is_null) in enumerate(ctrl_specs):
        true_e = ctrl_true_es[ci]
        print(f"  {cname:18s}: true={str(true_e):>7s} | SA_E={ce[ci]:7.2f} (ic={cst[ci]:6.2f}, bt={cbt[ci]:2d}, ill={cill[ci]}, K={ck[ci]:2d})", flush=True)
        ctrl_results.append({
            "name": cname, "fam": FAM_NAMES[fam], "S": S, "w": w, "K": K, "is_null": is_null,
            "true_E": true_e, "sa_E": round(float(ce[ci]), 3), "ic": round(float(cst[ci]), 3),
            "bt": int(cbt[ci]), "ill": int(cill[ci]), "k_used": int(ck[ci]),
        })

    # 3. Complete 996-Orbit Target Scan (1.195B evals across all 4 families!)
    print("\n=== 3. COMPLETE 996-ORBIT TARGET SCAN (8 x 150k = 1.2M evals/orbit) ===", flush=True)
    fam_orbits = {
        0: [(0, S, w) for w in (3, 4, 5, 6) for S in range(42)],       # 168 orbits
        1: [(1, S, d) for d in (2, 3, 4, 5) for S in range(82)],       # 328 orbits
        2: [(2, S, w) for w in (3, 4, 5, 6) for S in range(42)],       # 168 orbits
        3: [(3, S, d) for d in (2, 3, 4, 5) for S in range(83)],       # 332 orbits
    }
    fam_summaries = {}
    top_for_deep = []
    total_evals = 0

    for fam in (0, 1, 2, 3):
        tf0 = time.time()
        orbs = fam_orbits[fam]
        of = np.array([x[0] for x in orbs], dtype=np.int32)
        oS = np.array([x[1] for x in orbs], dtype=np.int32)
        ow = np.array([x[2] for x in orbs], dtype=np.int32)
        re, rst, rbt, rill, rk = sweep_orbits(
            R83_CT, R83_OFFS, TU, TV, of, oS, ow, False, NLOGN, N_REP, N_STEPS, 800000 + fam * 50000
        )
        total_evals += len(orbs) * N_REP * N_STEPS
        order = np.argsort(re)
        top5 = []
        for idx in order[:5]:
            idx = int(idx)
            rec = {
                "fam": FAM_NAMES[fam], "fam_id": fam, "S": int(oS[idx]), "w": int(ow[idx]),
                "E": round(float(re[idx]), 3), "ic": round(float(rst[idx]), 3),
                "bt": int(rbt[idx]), "ill": int(rill[idx]), "k_used": int(rk[idx]),
            }
            top5.append(rec)
        top_for_deep.extend(top5[:3])  # top 3 per family -> 12 deep passes!
        dt = time.time() - tf0
        best = top5[0]
        print(
            f"[{FAM_NAMES[fam]:14s}] {len(orbs):3d} orbits ({dt:5.1f}s) | best E={best['E']:7.2f} "
            f"(S={best['S']:2d}, w={best['w']}, ic={best['ic']:6.2f}, bt={best['bt']:2d}, ill={best['ill']}, K={best['k_used']:2d}) "
            f"| min_bt={int(np.min(rbt))}",
            flush=True
        )
        fam_summaries[FAM_NAMES[fam]] = {
            "n_orbits": len(orbs), "elapsed_s": round(dt, 2),
            "best_E": best["E"], "median_E": round(float(np.median(re)), 3),
            "min_bt": int(np.min(rbt)), "top5": top5,
        }

    # 4. Deep IC & MLE Passes (24 x 500k = 12M evals each) on Top-12 Target Orbits + 4 MLE Controls!
    print("\n=== 4. DEEP PASSES (24 x 500k = 12M evals) ON TOP-12 ORBITS (IC + MLE) ===", flush=True)
    deep_results = []
    # First 4 MLE controls (flat uniform K=41)
    mle_ctrls = []
    for fam, S, w in [(0, 17, 4), (1, 19, 3), (2, 31, 4), (3, 31, 3)]:
        rng_m = np.random.default_rng(230950 + fam)
        P0 = rng_m.permutation(83).astype(np.int32)
        pt = make_planted_pt(41, 230960 + fam, flat_unif=True)
        ct = py_encrypt(pt, R83_OFFS, P0, fam, S, w)
        te, _, _, _, _ = eval_deck(ct, R83_OFFS, TU, TV, P0, fam, S, w, True, NLOGN, out_buf, cnt_buf)
        be, bst, bbt, bill, bk, _ = sa_single_orbit(ct, R83_OFFS, TU, TV, fam, S, w, True, NLOGN, 12, 300000, 950000 + fam)
        print(f"  MLE_CTRL_FLAT41 {FAM_NAMES[fam]:14s}: true={te:7.1f} | SA_E={be:7.1f} (bt={bbt:2d}, ill={bill}, K={bk:2d})", flush=True)
        mle_ctrls.append({"fam": FAM_NAMES[fam], "S": S, "w": w, "true_E": round(float(te), 2),
                          "sa_E": round(float(be), 2), "bt": int(bbt), "ill": int(bill), "k_used": int(bk)})

    df_arr = np.array([x["fam_id"] for x in top_for_deep], dtype=np.int32)
    dS_arr = np.array([x["S"] for x in top_for_deep], dtype=np.int32)
    dw_arr = np.array([x["w"] for x in top_for_deep], dtype=np.int32)
    de_ic, dst_ic, dbt_ic, dill_ic, dk_ic = sweep_orbits(
        R83_CT, R83_OFFS, TU, TV, df_arr, dS_arr, dw_arr, False, NLOGN, 24, 500000, 990000
    )
    de_ml, dst_ml, dbt_ml, dill_ml, dk_ml = sweep_orbits(
        R83_CT, R83_OFFS, TU, TV, df_arr, dS_arr, dw_arr, True, NLOGN, 16, 300000, 995000
    )
    total_evals += len(top_for_deep) * (24 * 500000 + 16 * 300000)
    for i, rec in enumerate(top_for_deep):
        print(
            f"  DEEP {rec['fam']:14s} S={rec['S']:2d} w={rec['w']}: "
            f"IC_E={de_ic[i]:7.2f} (bt={dbt_ic[i]:2d}, ill={dill_ic[i]}, K={dk_ic[i]:2d}) | "
            f"MLE_E={de_ml[i]:7.1f} (bt={dbt_ml[i]:2d}, ill={dill_ml[i]}, K={dk_ml[i]:2d})",
            flush=True
        )
        deep_results.append({
            "fam": rec["fam"], "S": rec["S"], "w": rec["w"],
            "deep_ic_E": round(float(de_ic[i]), 3), "deep_ic_bt": int(dbt_ic[i]),
            "deep_ic_ill": int(dill_ic[i]), "deep_ic_k": int(dk_ic[i]),
            "deep_mle_E": round(float(de_ml[i]), 2), "deep_mle_bt": int(dbt_ml[i]),
            "deep_mle_ill": int(dill_ml[i]), "deep_mle_k": int(dk_ml[i]),
        })

    total_elapsed = round(time.time() - t0, 2)
    print(f"\n=== N2309 DONE in {total_elapsed}s | total_target_evals={total_evals:,} ===", flush=True)
    payload = {
        "experiment_id": "N2309",
        "title": "Calibrated Blind SA Scan of Local Interval-Reversal & Rotating Card-Slide Ciphers (H82 & R83, 996 Canonical Orbits)",
        "corpus_sha256": sha256_file(CORPUS_PATH),
        "script_sha256": sha256_file(SCRIPT_PATH),
        "coordinates": "zero-based, header-inclusive, half-open [start:end)",
        "elapsed_sec": total_elapsed,
        "total_target_evals": int(total_evals),
        "controls_ic": ctrl_results,
        "controls_mle_flat41": mle_ctrls,
        "families": fam_summaries,
        "deep_top12": deep_results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
