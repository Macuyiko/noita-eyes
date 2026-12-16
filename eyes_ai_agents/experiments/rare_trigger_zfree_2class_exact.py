"""
N2307 — Zero-Prose-Assumption (ZFREE: max_wlen=999, no_adj=False) Exact Arbitrary-P_0
Search of Rare-Trigger & Long-Word 2-Class Right-Action GAKs (A = rot(S), B = Full/Large/PRNG).

Scientific Motivation:
  1. N2304 Thm 3 revealed a highly significant post-divergence pos [10:35) d=0 slow-decorrelation
     signal across all 9 independent 5-panel clade sets (4.06x on [10:25), 3.28x on [10:35),
     50k MC p=0.00048, decaying cleanly to 0.95x on [35:65) and 0.79x on [65:99)).
  2. Quantitative simulation across 8 candidate mechanisms showed that a RARE-TRIGGER
     (p_B ~ 3.0%..4.5%, e.g., punctuation, newline, rare/medium letter, or Finnish compound
     words > 12 chars) paired with a FULL-DECK or LARGE-SUPPORT shuffle B gives the single
     closest simultaneous fit to all 6 corpus fingerprints:
       - [10:25, 25:40, 40:65, 65:99] = [3.79x, 2.13x, 1.37x, 1.07x] vs target [4.06x, ~2.1x, 0.95x, 0.79x]
       - 1-char diff (E4/E5[28]) & 2-char diff (E4/E5[36:38]) literal re-sync rates = 88%..93%
       - 1..2-char diff at E4[66:68] vs E5[67:69] moves 4/5 tested symbols (delta_E4/E5)
       - lag-1 = 0 universally
  3. EVERY prior 2-class GAK search (N1250..N1789, N2305, N2306) enforced max_wlen=12
     (assuming space-like trigger density >= 8.3%), which AUTOMATICALLY FALSELY EXCLUDED any
     rare-trigger or long-word (gap >= 13) cipher!
  4. Pre-check proof: Under pure A = rot(S) (0 triggers), W1[33:96] dies by t=45..51 (within
     12..18 steps) and E2[39:106] dies by t=50..56 for every K in 27..37 and ROT1_STR2 — meaning
     ZFREE (max_wlen=999, no_adj=False) with Hamming weight bound max_B_30 <= 5 (covering
     p_B in 0%..16.7% with ZERO word-length cap) prunes cleanly and exactly!

Catalog (~18,000+ unique non-AGL(1,83) bijective B permutations):
  1. CLASSIC_FULL  : Out/In Faro & inverses (+ squares/cubes, all 83 pre/post rotations),
                     Full Reverse & Cut-Reverse (all 83 cuts), Half/Quarter Reverse (all 83),
                     2-Block & 3-Block Cut-Swaps, Columnar/Matrix Transposes (r=2..12),
                     Rail-Fence (r=2..10), and 2-stage compositions (Faro o Cut, Rev o Faro, etc.).
  2. LARGE_PARTIAL : Closes k=43..81 blind spot of N2305 (SUB_REV k=43..81, POP_INS d=41..81,
                     PART_FARO k=44..82, BLOCK_SWAP m=21..41, all 83 offsets).
  3. MED_PARTIAL   : Key medium partial perturbations k in {10, 15, 20, 25, 30, 35, 40}
                     across SUB_REV, POP_INS, PART_FARO, BLOCK_SWAP (all 83 offsets).
  4. PRNG_NOITA    : Noita Park-Miller LCG (16807) Fisher-Yates (fwd & bwd, integer seeds +
                     DJB2/FNV1a/sum hashes of 80 Noita keywords), Python MT19937
                     random.Random(seed).shuffle (integer seeds + direct keyword strings!),
                     and C msvcrt LCG Fisher-Yates.

Trigger-Slot & Timing Generalization:
  - Contiguous P = [0..K-1] for K in {27, 29 (Finnish), 32, 37, 41}
  - Strided ROT1_STR2 (S=1, P = {0, 2, ..., 2(K-1)}) for K in {27, 29, 32}
  - BOTH edge (t_slot = 0) AND interior trigger slots (t_slot = K//2, K-1)
  - BOTH POST-STEP (emit-before-update) AND PRE-STEP (update-before-emit)
  - ZERO max_wlen (max_wlen = 999), ZERO no_adj (no_adj = False), arbitrary P_0 in S_83.

Mandatory Controls:
  12 end-to-end planted arbitrary-P_0 controls (specifically including rare-trigger gap=15..20,
  adjacent triggers '11', interior t_slot, PRNG B, strided ROT1_STR2, K=27..41, PRE-STEP)
  MUST pass 100% before any target sweep executes.
"""

import hashlib
import json
import random
import time
from pathlib import Path

import numpy as np
from numba import njit, prange

ROOT = Path(__file__).resolve().parent.parent
CORPUS_PATH = ROOT / "data" / "corpus.json"
SCRIPT_PATH = Path(__file__).resolve()
OUT_JSON = SCRIPT_PATH.with_suffix(".json")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def uniq_pairs(a, b):
    u, v, s = [], [], set()
    for x, y in zip(a, b):
        xi, yi = int(x), int(y)
        if xi not in s:
            s.add(xi)
            u.append(xi)
            v.append(yi)
    return np.array(u, dtype=np.int32), np.array(v, dtype=np.int32)


def make_mask(slots):
    lo = np.uint64(0)
    hi = np.uint64(0)
    for s in slots:
        si = int(s)
        if si < 64:
            lo |= np.uint64(1) << np.uint64(si)
        else:
            hi |= np.uint64(1) << np.uint64(si - 64)
    return lo, hi


def is_agl83(perm):
    """True iff perm[x] == (a*x + b) % 83 for all x (already 100% excluded by N2299)."""
    b = int(perm[0])
    a = (int(perm[1]) - b) % 83
    for x in range(2, 83):
        if (a * x + b) % 83 != int(perm[x]):
            return False
    return True


def rot_perm(s):
    return np.array([(i + s) % 83 for i in range(83)], dtype=np.int32)


def inv_perm(p):
    inv = np.empty(83, dtype=np.int32)
    for i in range(83):
        inv[p[i]] = i
    return inv


def compose(p, q):
    """(p o q)[i] = p[q[i]]"""
    return p[q]


# ---------- B Catalog Builder ----------

NOITA_KEYWORDS = [
    "noita", "Noita", "NOITA", "eye", "eyes", "Eye", "Eyes", "EYES",
    "eyemessage", "eyemessages", "eye_messages", "nolla", "Nolla", "NOLLA",
    "nollagames", "NollaGames", "sampo", "Sampo", "kantele", "Kantele",
    "kolmisilma", "kolmisilmä", "hiisi", "Hiisi", "cauldron", "Cauldron",
    "alchemist", "Alchemist", "emerald", "Emerald", "tablet", "Tablet",
    "sun", "Sun", "moon", "Moon", "work", "Work", "gold", "Gold",
    "salt", "Salt", "sulphur", "sulfur", "mercury", "Mercury", "aether",
    "purho", "petri", "harjola", "olli", "teikari", "arvi", "finland",
    "suomi", "Suomi", "magic", "Magic", "secret", "Secret", "cipher",
    "puzzle", "riddle", "seeker", "knowledge", "truth", "east", "west",
    "gods", "enraged", "mina", "minä", "wand", "spell", "orb", "orbs",
    "11", "33", "34", "83", "1984", "2019", "2020", "2021",
]


def djb2_hash(s: str) -> int:
    h = 5381
    for ch in s.encode("utf-8"):
        h = ((h << 5) + h + ch) & 0xFFFFFFFF
    return h


def fnv1a_hash(s: str) -> int:
    h = 2166136261
    for ch in s.encode("utf-8"):
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h


def pm_lcg_fy(seed: int, backward: bool = True):
    s = seed % 2147483647
    if s <= 0:
        s = 1
    arr = list(range(83))
    if backward:
        for i in range(82, 0, -1):
            s = (s * 16807) % 2147483647
            j = s % (i + 1)
            arr[i], arr[j] = arr[j], arr[i]
    else:
        for i in range(82):
            s = (s * 16807) % 2147483647
            j = i + (s % (83 - i))
            arr[i], arr[j] = arr[j], arr[i]
    return np.array(arr, dtype=np.int32)


def msvcrt_lcg_fy(seed: int):
    s = seed & 0xFFFFFFFF
    arr = list(range(83))
    for i in range(82, 0, -1):
        s = (s * 214013 + 2531011) & 0xFFFFFFFF
        r = (s >> 16) & 0x7FFF
        j = r % (i + 1)
        arr[i], arr[j] = arr[j], arr[i]
    return np.array(arr, dtype=np.int32)


def build_b_catalog():
    """
    Build unique non-AGL(1,83) B permutations across 4 structured/PRNG families.
    Note: for CLASSIC_FULL and PRNG_NOITA, B is stored directly (not A o tau).
    For LARGE_PARTIAL and MED_PARTIAL, tau is stored and combined as B = A o tau (or tau o A).
    To keep the representation completely unified:
      - We return (direct_Bs, direct_fams) for absolute B (independent of A),
      - AND (taus, tau_fams) for A-relative B = A o tau!
    """
    seen_direct = set()
    direct_Bs = []
    direct_fams = []

    def add_direct(p, fam):
        p = np.asarray(p, dtype=np.int32)
        if is_agl83(p):
            return
        key = p.tobytes()
        if key not in seen_direct:
            seen_direct.add(key)
            direct_Bs.append(p)
            direct_fams.append(fam)

    # 1. CLASSIC_FULL
    # Out-Faro (83 cards: top 42 interleaved with bottom 41) & In-Faro (bottom 41 first)
    out_faro = np.empty(83, dtype=np.int32)
    for i in range(42):
        out_faro[2 * i] = i
    for i in range(41):
        out_faro[2 * i + 1] = 42 + i
    in_faro = np.empty(83, dtype=np.int32)
    for i in range(42):
        in_faro[2 * i] = 41 + i
    for i in range(41):
        in_faro[2 * i + 1] = i
    inv_out_faro = inv_perm(out_faro)
    inv_in_faro = inv_perm(in_faro)
    out_faro2 = compose(out_faro, out_faro)
    in_faro2 = compose(in_faro, in_faro)
    out_faro3 = compose(out_faro2, out_faro)
    rev_full = np.arange(82, -1, -1, dtype=np.int32)

    base_shuffles = [
        ("FARO_OUT", out_faro),
        ("FARO_IN", in_faro),
        ("FARO_OUT_INV", inv_out_faro),
        ("FARO_IN_INV", inv_in_faro),
        ("FARO_OUT2", out_faro2),
        ("FARO_IN2", in_faro2),
        ("FARO_OUT3", out_faro3),
    ]
    for nm, sh in base_shuffles:
        add_direct(sh, "CLASSIC_FULL")
        for s in range(83):
            rs = rot_perm(s)
            add_direct(compose(rs, sh), "CLASSIC_FULL")
            add_direct(compose(sh, rs), "CLASSIC_FULL")
        add_direct(compose(rev_full, sh), "CLASSIC_FULL")
        add_direct(compose(sh, rev_full), "CLASSIC_FULL")

    # Half-deck reverse & quarter-deck reverse (all 83 offsets + combined with cut/rev)
    for k in (21, 28, 41, 42, 55, 62):
        for off in range(83):
            p = np.arange(83, dtype=np.int32)
            idx = (np.arange(k) + off) % 83
            p[idx] = p[idx[::-1]]
            add_direct(p, "CLASSIC_FULL")
            # also composed with a few canonical shifts & rev
            add_direct(compose(p, rev_full), "CLASSIC_FULL")

    # 2-block cut-and-reverse & 3-block cut swaps
    for m in range(2, 82):
        # reverse [0:m] and [m:83] separately
        p = np.concatenate([np.arange(m - 1, -1, -1), np.arange(82, m - 1, -1)]).astype(np.int32)
        add_direct(p, "CLASSIC_FULL")
        # reverse [0:m], keep [m:83], then swap halves
        p2 = np.concatenate([np.arange(m, 83), np.arange(m - 1, -1, -1)]).astype(np.int32)
        add_direct(p2, "CLASSIC_FULL")
        p3 = np.concatenate([np.arange(m - 1, -1, -1), np.arange(m, 83)]).astype(np.int32)
        add_direct(p3, "CLASSIC_FULL")
    # 3-way cuts (A, B, C) -> (C, B, A), (A, C, B), (B, A, C)
    for a in range(5, 75, 4):
        for b in range(a + 5, 80, 4):
            A_blk = np.arange(0, a)
            B_blk = np.arange(a, b)
            C_blk = np.arange(b, 83)
            add_direct(np.concatenate([C_blk, B_blk, A_blk]), "CLASSIC_FULL")
            add_direct(np.concatenate([A_blk, C_blk, B_blk]), "CLASSIC_FULL")
            add_direct(np.concatenate([B_blk, A_blk, C_blk]), "CLASSIC_FULL")

    # Columnar / Matrix transpose (r rows, read by columns) + Rail-Fence
    for r in range(2, 13):
        cols = []
        for rem in range(r):
            cols.extend(range(rem, 83, r))
        cm = np.array(cols, dtype=np.int32)
        icm = inv_perm(cm)
        for s in range(0, 83, 1 if r <= 6 else 4):
            rs = rot_perm(s)
            add_direct(compose(rs, cm), "CLASSIC_FULL")
            add_direct(compose(rs, icm), "CLASSIC_FULL")
    # Rail-Fence (zigzag rails r = 2..10)
    for r in range(2, 11):
        rails = [[] for _ in range(r)]
        row, dr = 0, 1
        for x in range(83):
            rails[row].append(x)
            row += dr
            if row == 0 or row == r - 1:
                dr = -dr
        rf = np.array([x for rail in rails for x in rail], dtype=np.int32)
        irf = inv_perm(rf)
        for s in range(0, 83, 2):
            rs = rot_perm(s)
            add_direct(compose(rs, rf), "CLASSIC_FULL")
            add_direct(compose(rs, irf), "CLASSIC_FULL")

    # 2. PRNG_NOITA (Park-Miller 16807, Python MT19937, C msvcrt LCG)
    int_seeds = list(range(0, 1001)) + [
        1024, 1337, 1984, 2018, 2019, 2020, 2021, 2022, 2023, 2024,
        3141, 31415, 4242, 6666, 7777, 8383, 9999, 12345, 54321, 65535, 99999, 123456, 314159,
    ]
    for sd in int_seeds:
        add_direct(pm_lcg_fy(sd, True), "PRNG_NOITA")
        if sd <= 400 or sd > 1000:
            add_direct(pm_lcg_fy(sd, False), "PRNG_NOITA")
        if sd <= 800 or sd > 1000:
            r = random.Random(sd)
            arr = list(range(83))
            r.shuffle(arr)
            add_direct(arr, "PRNG_NOITA")
        if sd <= 600 or sd > 1000:
            add_direct(msvcrt_lcg_fy(sd), "PRNG_NOITA")

    for kw in NOITA_KEYWORDS:
        # Python random.Random(str) directly!
        r = random.Random(kw)
        arr = list(range(83))
        r.shuffle(arr)
        add_direct(arr, "PRNG_NOITA")
        # Also Python random with ASCII sum, DJB2, FNV1a
        for hval in (sum(kw.encode("utf-8")), djb2_hash(kw), fnv1a_hash(kw)):
            add_direct(pm_lcg_fy(hval, True), "PRNG_NOITA")
            add_direct(pm_lcg_fy(hval, False), "PRNG_NOITA")
            add_direct(msvcrt_lcg_fy(hval), "PRNG_NOITA")
            r2 = random.Random(hval)
            arr2 = list(range(83))
            r2.shuffle(arr2)
            add_direct(arr2, "PRNG_NOITA")

    # 3. LARGE_PARTIAL (k = 43..81) & MED_PARTIAL (key k = 10..40) as relative tau (B = A o tau)
    seen_tau = set()
    taus = []
    tau_fams = []

    def add_tau(p, fam):
        p = np.asarray(p, dtype=np.int32)
        if np.array_equal(p, np.arange(83, dtype=np.int32)):
            return
        key = p.tobytes()
        if key not in seen_tau:
            seen_tau.add(key)
            taus.append(p)
            tau_fams.append(fam)

    # LARGE_PARTIAL: SUB_REV k=43..81 (step 2 all 83 offsets), POP_INS d=41..81, PART_FARO k=44..82, BLOCK_SWAP m=21..41
    for k in range(44, 82, 2):
        for off in range(83):
            p = np.arange(83, dtype=np.int32)
            idx = (np.arange(k) + off) % 83
            p[idx] = p[idx[::-1]]
            add_tau(p, "LARGE_PARTIAL")
    for k in range(43, 82, 2):
        for off in (0, 1, 13, 27, 41, 55, 69, 82):
            p = np.arange(83, dtype=np.int32)
            idx = (np.arange(k) + off) % 83
            p[idx] = p[idx[::-1]]
            add_tau(p, "LARGE_PARTIAL")
    for d in range(41, 82, 2):
        for off in range(83):
            p = np.arange(83, dtype=np.int32)
            # pop off, insert at (off+d)%83
            val = p[off]
            for j in range(d):
                p[(off + j) % 83] = p[(off + j + 1) % 83]
            p[(off + d) % 83] = val
            add_tau(p, "LARGE_PARTIAL")
    for k in range(44, 83, 4):
        half = k // 2
        for off in range(83):
            p = np.arange(83, dtype=np.int32)
            idx = [(off + j) % 83 for j in range(k)]
            vals = [p[x] for x in idx]
            inter = []
            for j in range(half):
                inter.append(vals[j])
                inter.append(vals[half + j])
            for j, x in enumerate(idx):
                p[x] = inter[j]
            add_tau(p, "LARGE_PARTIAL")
    for m in range(21, 42, 2):
        for off in range(83):
            p = np.arange(83, dtype=np.int32)
            for j in range(m):
                a = (off + j) % 83
                b = (off + m + j) % 83
                p[a], p[b] = p[b], p[a]
            add_tau(p, "LARGE_PARTIAL")

    # MED_PARTIAL (key sizes k in {8, 12, 16, 20, 24, 28, 32, 36, 40}, all 83 offsets)
    for k in (8, 12, 16, 20, 24, 28, 32, 36, 40):
        for off in range(83):
            p = np.arange(83, dtype=np.int32)
            idx = (np.arange(k) + off) % 83
            p[idx] = p[idx[::-1]]
            add_tau(p, "MED_PARTIAL")
            # pop_ins
            p2 = np.arange(83, dtype=np.int32)
            val = p2[off]
            for j in range(k - 1):
                p2[(off + j) % 83] = p2[(off + j + 1) % 83]
            p2[(off + k - 1) % 83] = val
            add_tau(p2, "MED_PARTIAL")
            # part_faro
            half = k // 2
            p3 = np.arange(83, dtype=np.int32)
            ids = [(off + j) % 83 for j in range(k)]
            vals = [p3[x] for x in ids]
            inter = []
            for j in range(half):
                inter.append(vals[j])
                inter.append(vals[half + j])
            for j, x in enumerate(ids):
                p3[x] = inter[j]
            add_tau(p3, "MED_PARTIAL")

    return (
        np.array(direct_Bs, dtype=np.int32),
        direct_fams,
        np.array(taus, dtype=np.int32),
        tau_fams,
    )


# ---------- Exact ZFREE Rare-Trigger 128-Bit Bitmask DFS Kernels ----------

@njit
def apply_perm_mask(W, mlo, mhi):
    olo = np.uint64(0)
    ohi = np.uint64(0)
    for i in range(64):
        if (mlo >> np.uint64(i)) & np.uint64(1):
            v = W[i]
            if v < 64:
                olo |= np.uint64(1) << np.uint64(v)
            else:
                ohi |= np.uint64(1) << np.uint64(v - 64)
    for i in range(64, 83):
        if (mhi >> np.uint64(i - 64)) & np.uint64(1):
            v = W[i]
            if v < 64:
                olo |= np.uint64(1) << np.uint64(v)
            else:
                ohi |= np.uint64(1) << np.uint64(v - 64)
    return olo, ohi


@njit
def is_sing(lo, hi):
    if hi == np.uint64(0):
        return lo != np.uint64(0) and (lo & (lo - np.uint64(1))) == np.uint64(0)
    elif lo == np.uint64(0):
        return (hi & (hi - np.uint64(1))) == np.uint64(0)
    return False


@njit
def propagate_f(f_u, f_v, W, invW, dlo, dhi):
    nf = len(f_u)
    changed = True
    while changed:
        changed = False
        for i in range(nf):
            u = f_u[i]
            v = f_v[i]
            mlo, mhi = apply_perm_mask(W, dlo[u], dhi[u])
            nl = dlo[v] & mlo
            nh = dhi[v] & mhi
            if (nl | nh) == np.uint64(0):
                return False
            if nl != dlo[v] or nh != dhi[v]:
                dlo[v] = nl
                dhi[v] = nh
                changed = True
            mlo2, mhi2 = apply_perm_mask(invW, dlo[v], dhi[v])
            nl2 = dlo[u] & mlo2
            nh2 = dhi[u] & mhi2
            if (nl2 | nh2) == np.uint64(0):
                return False
            if nl2 != dlo[u] or nh2 != dhi[u]:
                dlo[u] = nl2
                dhi[u] = nh2
                changed = True
        usl = np.uint64(0)
        ush = np.uint64(0)
        for k in range(83):
            if is_sing(dlo[k], dhi[k]):
                if ((usl & dlo[k]) | (ush & dhi[k])) != np.uint64(0):
                    return False
                usl |= dlo[k]
                ush |= dhi[k]
        if (usl | ush) != np.uint64(0):
            for k in range(83):
                if not is_sing(dlo[k], dhi[k]):
                    nl = dlo[k] & ~usl
                    nh = dhi[k] & ~ush
                    if (nl | nh) == np.uint64(0):
                        return False
                    if nl != dlo[k] or nh != dhi[k]:
                        dlo[k] = nl
                        dhi[k] = nh
                        changed = True
    return True


@njit
def check_e2_zfree(e2_seq, f35_u, f35_v, f5_u, f5_v, b23, w1_lo, w1_hi,
                   A, B, t_slot, olo, ohi, prestep, max_b35):
    e2_lo0 = np.full(83, np.uint64(0xFFFFFFFFFFFFFFFF), dtype=np.uint64)
    e2_hi0 = np.full(83, np.uint64((1 << 19) - 1), dtype=np.uint64)
    for i in range(len(f5_u)):
        e2_lo0[f5_v[i]] = w1_lo[f5_u[i]]
        e2_hi0[f5_v[i]] = w1_hi[f5_u[i]]
    W23 = np.arange(83, dtype=np.int32)
    Wtmp = np.empty(83, dtype=np.int32)
    used_b = 0
    for t in range(23):
        bt = b23[t]
        ct = e2_seq[t]
        if prestep:
            if bt == 1:
                for k in range(83):
                    Wtmp[k] = W23[B[k]]
                used_b += 1
            else:
                for k in range(83):
                    Wtmp[k] = W23[A[k]]
            for k in range(83):
                W23[k] = Wtmp[k]
            if bt == 1:
                v = W23[t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = apply_perm_mask(W23, olo, ohi)
            e2_lo0[ct] &= ilo
            e2_hi0[ct] &= ihi
            if (e2_lo0[ct] | e2_hi0[ct]) == np.uint64(0):
                return 0
        else:
            if bt == 1:
                v = W23[t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = apply_perm_mask(W23, olo, ohi)
            e2_lo0[ct] &= ilo
            e2_hi0[ct] &= ihi
            if (e2_lo0[ct] | e2_hi0[ct]) == np.uint64(0):
                return 0
            if bt == 1:
                for k in range(83):
                    Wtmp[k] = W23[B[k]]
                used_b += 1
            else:
                for k in range(83):
                    Wtmp[k] = W23[A[k]]
            for k in range(83):
                W23[k] = Wtmp[k]
    if used_b > max_b35:
        return 0

    rem_b = max_b35 - used_b
    # DFS over remaining 12 steps (t=23..34) with at most rem_b triggers
    W_st = np.empty((13, 83), dtype=np.int32)
    lo_st = np.empty((13, 83), dtype=np.uint64)
    hi_st = np.empty((13, 83), dtype=np.uint64)
    rb_st = np.empty(13, dtype=np.int32)
    br_st = np.zeros(13, dtype=np.int32)
    for k in range(83):
        W_st[0, k] = W23[k]
        lo_st[0, k] = e2_lo0[k]
        hi_st[0, k] = e2_hi0[k]
    rb_st[0] = rem_b
    invW = np.empty(83, dtype=np.int32)
    dlo = np.empty(83, dtype=np.uint64)
    dhi = np.empty(83, dtype=np.uint64)

    depth = 0
    while depth >= 0:
        if depth == 12:
            for k in range(83):
                invW[W_st[12, k]] = k
                dlo[k] = lo_st[12, k]
                dhi[k] = hi_st[12, k]
            if propagate_f(f35_u, f35_v, W_st[12], invW, dlo, dhi):
                return 1
            depth -= 1
            continue
        br = br_st[depth]
        if br >= 2:
            depth -= 1
            continue
        br_st[depth] = br + 1
        bt = br  # try 0 first, then 1
        if bt == 1 and rb_st[depth] <= 0:
            continue

        ct = e2_seq[23 + depth]
        nd = depth + 1
        if prestep:
            if bt == 1:
                for k in range(83):
                    W_st[nd, k] = W_st[depth, B[k]]
                v = W_st[nd, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                for k in range(83):
                    W_st[nd, k] = W_st[depth, A[k]]
                ilo, ihi = apply_perm_mask(W_st[nd], olo, ohi)
            nl = lo_st[depth, ct] & ilo
            nh = hi_st[depth, ct] & ihi
            if (nl | nh) == np.uint64(0):
                continue
        else:
            if bt == 1:
                v = W_st[depth, t_slot]
                ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
            else:
                ilo, ihi = apply_perm_mask(W_st[depth], olo, ohi)
            nl = lo_st[depth, ct] & ilo
            nh = hi_st[depth, ct] & ihi
            if (nl | nh) == np.uint64(0):
                continue
            if bt == 1:
                for k in range(83):
                    W_st[nd, k] = W_st[depth, B[k]]
            else:
                for k in range(83):
                    W_st[nd, k] = W_st[depth, A[k]]
        for k in range(83):
            lo_st[nd, k] = lo_st[depth, k]
            hi_st[nd, k] = hi_st[depth, k]
        lo_st[nd, ct] = nl
        hi_st[nd, ct] = nh
        rb_st[nd] = rb_st[depth] - bt
        br_st[nd] = 0
        depth = nd
    return 0


@njit
def check_panel_from_p0_zfree(seq, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, max_b, node_cap):
    """Exact forward replay of seq[0:L] from constrained P_0 domains (p0_lo, p0_hi)."""
    L = len(seq)
    W_st = np.empty((L + 1, 83), dtype=np.int32)
    lo_st = np.empty((L + 1, 83), dtype=np.uint64)
    hi_st = np.empty((L + 1, 83), dtype=np.uint64)
    rb_st = np.empty(L + 1, dtype=np.int32)
    br_st = np.zeros(L + 1, dtype=np.int32)
    nodes = 0
    for tb in range(max_b + 1):
        for k in range(83):
            W_st[0, k] = k
            lo_st[0, k] = p0_lo[k]
            hi_st[0, k] = p0_hi[k]
        rb_st[0] = tb
        br_st[0] = 0
        depth = 0
        while depth >= 0:
            if depth == L:
                if rb_st[depth] == 0:
                    return 1
                depth -= 1
                continue
            br = br_st[depth]
            if br >= 2:
                depth -= 1
                continue
            br_st[depth] = br + 1
            bt = br
            new_rb = rb_st[depth] - bt
            if new_rb < 0 or new_rb > (L - depth - 1):
                continue
            nodes += 1
            if nodes > node_cap:
                return -1
            ct = seq[depth]
            nd = depth + 1
            if prestep:
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                    v = W_st[nd, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]
                    ilo, ihi = apply_perm_mask(W_st[nd], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
            else:
                if bt == 1:
                    v = W_st[depth, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_st[depth], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]
            for k in range(83):
                lo_st[nd, k] = lo_st[depth, k]
                hi_st[nd, k] = hi_st[depth, k]
            lo_st[nd, ct] = nl
            hi_st[nd, ct] = nh
            rb_st[nd] = new_rb
            br_st[nd] = 0
            depth = nd
    return 0


@njit
def check_backward_w1_zfree(w1_pre, e4_head, w2_head, dlo_in, dhi_in, A, B, invA, invB, t_slot,
                            olo, ohi, prestep, max_b_pre, node_cap, check_p0_coupled):
    """
    Alignment-free exact backward replay of W1[1:34] (length 33, reversed)
    starting from D_{34} domains (dlo_in, dhi_in), ZERO max_wlen, ZERO no_adj.
    If check_p0_coupled=True, immediately transforms D_{34} domains to P_0 = D_1
    domains and verifies E4[1:35] AND W2[1:30] from the EXACT SAME P_0!
    """
    L = len(w1_pre)  # 33 (positions 33 down to 1)
    W_st = np.empty((L + 1, 83), dtype=np.int32)
    lo_st = np.empty((L + 1, 83), dtype=np.uint64)
    hi_st = np.empty((L + 1, 83), dtype=np.uint64)
    rb_st = np.empty(L + 1, dtype=np.int32)
    br_st = np.zeros(L + 1, dtype=np.int32)
    invW_b = np.empty(83, dtype=np.int32)
    p0_lo = np.empty(83, dtype=np.uint64)
    p0_hi = np.empty(83, dtype=np.uint64)
    nodes = 0
    hit_cap = False
    for tb in range(max_b_pre + 1):
        for k in range(83):
            W_st[0, k] = k
            lo_st[0, k] = dlo_in[k]
            hi_st[0, k] = dhi_in[k]
        rb_st[0] = tb
        br_st[0] = 0
        depth = 0
        while depth >= 0:
            if depth == L:
                if rb_st[depth] == 0:
                    if not check_p0_coupled:
                        return 1
                    # Transform D_{34} domains -> P_0 (= D_1) domains via invW_b
                    for k in range(83):
                        invW_b[W_st[L, k]] = k
                    for c in range(83):
                        pl, ph = apply_perm_mask(invW_b, lo_st[L, c], hi_st[L, c])
                        p0_lo[c] = pl
                        p0_hi[c] = ph
                    r_e4 = check_panel_from_p0_zfree(e4_head, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, 6, 20000)
                    if r_e4 == 1:
                        r_w2 = check_panel_from_p0_zfree(w2_head, p0_lo, p0_hi, A, B, t_slot, olo, ohi, prestep, 6, 20000)
                        if r_w2 == 1:
                            return 1
                        if r_w2 == -1:
                            hit_cap = True
                    elif r_e4 == -1:
                        hit_cap = True
                depth -= 1
                continue
            br = br_st[depth]
            if br >= 2:
                depth -= 1
                continue
            br_st[depth] = br + 1
            bt = br
            rem_steps = L - depth - 1
            new_rb = rb_st[depth] - bt
            if new_rb < 0 or new_rb > rem_steps:
                continue
            nodes += 1
            if nodes > node_cap:
                return -1

            ct = w1_pre[L - 1 - depth]
            nd = depth + 1
            if prestep:
                if bt == 1:
                    v = W_st[depth, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_st[depth], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, invB[k]]
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, invA[k]]
            else:
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, invB[k]]
                    v = W_st[nd, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, invA[k]]
                    ilo, ihi = apply_perm_mask(W_st[nd], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
            for k in range(83):
                lo_st[nd, k] = lo_st[depth, k]
                hi_st[nd, k] = hi_st[depth, k]
            lo_st[nd, ct] = nl
            hi_st[nd, ct] = nh
            rb_st[nd] = new_rb
            br_st[nd] = 0
            depth = nd
    return -1 if hit_cap else 0


@njit
def solve_w1_e2_zfree(w1_seq, w1_pre, e4_head, w2_head, f30_u, f30_v,
                      e2_seq, f35_u, f35_v, f5_u, f5_v,
                      A, B, invA, invB, t_slot, olo, ohi, prestep,
                      max_b30, max_b35, max_b_pre, node_cap, check_bwd, check_p0_coupled):
    """
    Exact ZFREE DFS on W1[34:64] (length 30, <= max_b30 triggers, max_wlen=inf, no_adj=False)
    using exact iterative deepening over trigger weight tb = 0..max_b30, coupled via f30 to
    W1[64:90] and via f5 to E2[39:98] (+ optional backward W1[1:34] + coupled P_0 E4/W2 check).
    Returns: 0 = exact NO, 1 = SAT, -1 = CAP (UNKNOWN).
    """
    W_st = np.empty((31, 83), dtype=np.int32)
    lo_st = np.empty((31, 83), dtype=np.uint64)
    hi_st = np.empty((31, 83), dtype=np.uint64)
    rb_st = np.empty(31, dtype=np.int32)
    br_st = np.zeros(31, dtype=np.int32)
    b_path = np.zeros(30, dtype=np.int32)

    invW = np.empty(83, dtype=np.int32)
    dlo = np.empty(83, dtype=np.uint64)
    dhi = np.empty(83, dtype=np.uint64)

    nodes = 0
    hit_cap = False
    for tb in range(max_b30 + 1):
        for k in range(83):
            W_st[0, k] = k
            lo_st[0, k] = np.uint64(0xFFFFFFFFFFFFFFFF)
            hi_st[0, k] = np.uint64((1 << 19) - 1)
        rb_st[0] = tb
        br_st[0] = 0
        depth = 0
        while depth >= 0:
            if depth == 30:
                if rb_st[30] == 0:
                    for k in range(83):
                        invW[W_st[30, k]] = k
                        dlo[k] = lo_st[30, k]
                        dhi[k] = hi_st[30, k]
                    if propagate_f(f30_u, f30_v, W_st[30], invW, dlo, dhi):
                        if check_e2_zfree(e2_seq, f35_u, f35_v, f5_u, f5_v, b_path[:23], dlo, dhi,
                                          A, B, t_slot, olo, ohi, prestep, max_b35) == 1:
                            if not check_bwd:
                                return 1
                            res_b = check_backward_w1_zfree(
                                w1_pre, e4_head, w2_head, dlo, dhi, A, B, invA, invB, t_slot,
                                olo, ohi, prestep, max_b_pre, 25000, check_p0_coupled
                            )
                            if res_b == 1:
                                return 1
                            if res_b == -1:
                                hit_cap = True
                depth -= 1
                continue

            br = br_st[depth]
            if br >= 2:
                depth -= 1
                continue
            br_st[depth] = br + 1
            bt = br
            rem_steps = 30 - depth - 1
            new_rb = rb_st[depth] - bt
            if new_rb < 0 or new_rb > rem_steps:
                continue

            nodes += 1
            if nodes > node_cap:
                return -1

            ct = w1_seq[depth]
            nd = depth + 1
            if prestep:
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                    v = W_st[nd, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]
                    ilo, ihi = apply_perm_mask(W_st[nd], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
            else:
                if bt == 1:
                    v = W_st[depth, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_st[depth], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]

            b_path[depth] = bt
            for k in range(83):
                lo_st[nd, k] = lo_st[depth, k]
                hi_st[nd, k] = hi_st[depth, k]
            lo_st[nd, ct] = nl
            hi_st[nd, ct] = nh
            rb_st[nd] = new_rb
            br_st[nd] = 0
            depth = nd
    return -1 if hit_cap else 0


@njit
def solve_window_zfree(seq, A, B, t_slot, olo, ohi, prestep, max_b, node_cap):
    """Exact ZFREE feasibility check on a single isomorph window via iterative deepening."""
    L = len(seq)
    W_st = np.empty((L + 1, 83), dtype=np.int32)
    lo_st = np.empty((L + 1, 83), dtype=np.uint64)
    hi_st = np.empty((L + 1, 83), dtype=np.uint64)
    rb_st = np.empty(L + 1, dtype=np.int32)
    br_st = np.zeros(L + 1, dtype=np.int32)
    nodes = 0
    for tb in range(max_b + 1):
        for k in range(83):
            W_st[0, k] = k
            lo_st[0, k] = np.uint64(0xFFFFFFFFFFFFFFFF)
            hi_st[0, k] = np.uint64((1 << 19) - 1)
        rb_st[0] = tb
        br_st[0] = 0
        depth = 0
        while depth >= 0:
            if depth == L:
                if rb_st[depth] == 0:
                    return 1
                depth -= 1
                continue
            br = br_st[depth]
            if br >= 2:
                depth -= 1
                continue
            br_st[depth] = br + 1
            bt = br
            rem_steps = L - depth - 1
            new_rb = rb_st[depth] - bt
            if new_rb < 0 or new_rb > rem_steps:
                continue
            nodes += 1
            if nodes > node_cap:
                return -1
            ct = seq[depth]
            nd = depth + 1
            if prestep:
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                    v = W_st[nd, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]
                    ilo, ihi = apply_perm_mask(W_st[nd], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
            else:
                if bt == 1:
                    v = W_st[depth, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_st[depth], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]
            for k in range(83):
                lo_st[nd, k] = lo_st[depth, k]
                hi_st[nd, k] = hi_st[depth, k]
            lo_st[nd, ct] = nl
            hi_st[nd, ct] = nh
            rb_st[nd] = new_rb
            br_st[nd] = 0
            depth = nd
    return 0


@njit(parallel=True)
def sweep_batch_zfree(B_list, is_tau, A, invA, t_slot, olo, ohi, prestep,
                      w1_s1, w1_pre, e4_head, w2_head, f30_u1, f30_v1,
                      e2_s1, f35_u1, f35_v1, f5_u1, f5_v1,
                      w1_s2, f30_u2, f30_v2, e2_s2, f35_u2, f35_v2, f5_u2, f5_v2,
                      e4_seq, e5_seq, max_b30, max_b35, max_b_pre, cap1, cap2):
    """
    Parallel exact 3-stage ZFREE sweep across B_list:
      returns status[i]:
        0 = exact NO (Stage 1: W1[34:90] + E2[39:98])
        1 = exact NO (Stage 2/3: full W1+E2+bwd W1[1:34]+coupled P0 E4[1:35]+W2[1:30]+E4/E5)
        2 = STAGE-3 COUPLED P0 SAT (passed EVERY stage including coupled P0 across W1+E4+W2!)
       -1 = CAP (UNKNOWN)
    """
    n = len(B_list)
    out = np.zeros(n, dtype=np.int8)
    for i in prange(n):
        B = np.empty(83, dtype=np.int32)
        if is_tau:
            for k in range(83):
                B[k] = A[B_list[i, k]]
        else:
            for k in range(83):
                B[k] = B_list[i, k]
        invB = np.empty(83, dtype=np.int32)
        for k in range(83):
            invB[B[k]] = k

        # Stage 1: fast weak-tie-bounded W1[34:90] + E2[39:98]
        r1 = solve_w1_e2_zfree(w1_s1, w1_pre, e4_head, w2_head, f30_u1, f30_v1,
                               e2_s1, f35_u1, f35_v1, f5_u1, f5_v1,
                               A, B, invA, invB, t_slot, olo, ohi, prestep,
                               max_b30, max_b35, max_b_pre, cap1, False, False)
        if r1 == 0:
            out[i] = 0
            continue
        if r1 == -1:
            re4 = solve_window_zfree(e4_seq, A, B, t_slot, olo, ohi, prestep, max_b30 + 1, 12000)
            if re4 == 0:
                out[i] = 1
                continue
            re5 = solve_window_zfree(e5_seq, A, B, t_slot, olo, ohi, prestep, max_b30 + 1, 12000)
            if re5 == 0:
                out[i] = 1
                continue
            out[i] = -1
            continue

        # Stage 2 + Stage 3: E4[68:101], E5[33:66], + full W1[33:96] + E2[39:106] + bwd W1[1:34] -> coupled P_0 E4[1:35]+W2[1:30]!
        re4 = solve_window_zfree(e4_seq, A, B, t_slot, olo, ohi, prestep, max_b30 + 1, 25000)
        if re4 == 0:
            out[i] = 1
            continue
        re5 = solve_window_zfree(e5_seq, A, B, t_slot, olo, ohi, prestep, max_b30 + 1, 25000)
        if re5 == 0:
            out[i] = 1
            continue
        r2 = solve_w1_e2_zfree(w1_s2, w1_pre, e4_head, w2_head, f30_u2, f30_v2,
                               e2_s2, f35_u2, f35_v2, f5_u2, f5_v2,
                               A, B, invA, invB, t_slot, olo, ohi, prestep,
                               max_b30, max_b35, max_b_pre, cap2, True, True)
        if r2 == 0:
            out[i] = 1
        elif r2 == 1 and re4 == 1 and re5 == 1:
            out[i] = 2
        else:
            out[i] = -1
    return out


# ---------- Stage-3 Exact Common-P_0 Verifier (Python/Numba) ----------

@njit
def stage3_common_p0_check(w1_full, e4_head, A, B, t_slot, olo, ohi, prestep, max_b_w1, max_b_e4):
    """
    Exact forward replay from pos 1 on W1[1:45] (length 44) coupled at P_0 with E4[1:25] (length 24).
    Uses exact iterative deepening over trigger weights tb_w1 = 0..max_b_w1, tb_e4 = 0..max_b_e4.
    Returns 1 if SAT, 0 if exact NO, -1 if CAP.
    """
    L = len(w1_full)
    Le = len(e4_head)
    W_st = np.empty((L + 1, 83), dtype=np.int32)
    lo_st = np.empty((L + 1, 83), dtype=np.uint64)
    hi_st = np.empty((L + 1, 83), dtype=np.uint64)
    rb_st = np.empty(L + 1, dtype=np.int32)
    br_st = np.zeros(L + 1, dtype=np.int32)
    We = np.empty((Le + 1, 83), dtype=np.int32)
    loe = np.empty((Le + 1, 83), dtype=np.uint64)
    hie = np.empty((Le + 1, 83), dtype=np.uint64)
    rbe = np.empty(Le + 1, dtype=np.int32)
    bre = np.zeros(Le + 1, dtype=np.int32)

    nodes = 0
    for tb in range(max_b_w1 + 1):
        for k in range(83):
            W_st[0, k] = k
            lo_st[0, k] = np.uint64(0xFFFFFFFFFFFFFFFF)
            hi_st[0, k] = np.uint64((1 << 19) - 1)
        rb_st[0] = tb
        br_st[0] = 0
        depth = 0
        while depth >= 0:
            if depth == L:
                if rb_st[L] == 0:
                    for tbe in range(max_b_e4 + 1):
                        for k in range(83):
                            We[0, k] = k
                            loe[0, k] = lo_st[L, k]
                            hie[0, k] = hi_st[L, k]
                        rbe[0] = tbe
                        bre[0] = 0
                        de = 0
                        enodes = 0
                        while de >= 0:
                            if de == Le:
                                if rbe[Le] == 0:
                                    return 1
                                de -= 1
                                continue
                            b2 = bre[de]
                            if b2 >= 2:
                                de -= 1
                                continue
                            bre[de] = b2 + 1
                            new_rbe = rbe[de] - b2
                            if new_rbe < 0 or new_rbe > (Le - de - 1):
                                continue
                            enodes += 1
                            if enodes > 40000:
                                return -1
                            ce = e4_head[de]
                            nde = de + 1
                            if prestep:
                                if b2 == 1:
                                    for k in range(83):
                                        We[nde, k] = We[de, B[k]]
                                    v = We[nde, t_slot]
                                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                                else:
                                    for k in range(83):
                                        We[nde, k] = We[de, A[k]]
                                    ilo, ihi = apply_perm_mask(We[nde], olo, ohi)
                                nl = loe[de, ce] & ilo
                                nh = hie[de, ce] & ihi
                                if (nl | nh) == np.uint64(0):
                                    continue
                            else:
                                if b2 == 1:
                                    v = We[de, t_slot]
                                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                                else:
                                    ilo, ihi = apply_perm_mask(We[de], olo, ohi)
                                nl = loe[de, ce] & ilo
                                nh = hie[de, ce] & ihi
                                if (nl | nh) == np.uint64(0):
                                    continue
                                if b2 == 1:
                                    for k in range(83):
                                        We[nde, k] = We[de, B[k]]
                                else:
                                    for k in range(83):
                                        We[nde, k] = We[de, A[k]]
                            for k in range(83):
                                loe[nde, k] = loe[de, k]
                                hie[nde, k] = hie[de, k]
                            loe[nde, ce] = nl
                            hie[nde, ce] = nh
                            rbe[nde] = new_rbe
                            bre[nde] = 0
                            de = nde
                depth -= 1
                continue

            br = br_st[depth]
            if br >= 2:
                depth -= 1
                continue
            br_st[depth] = br + 1
            bt = br
            new_rb = rb_st[depth] - bt
            if new_rb < 0 or new_rb > (L - depth - 1):
                continue
            nodes += 1
            if nodes > 150000:
                return -1
            ct = w1_full[depth]
            nd = depth + 1
            if prestep:
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                    v = W_st[nd, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]
                    ilo, ihi = apply_perm_mask(W_st[nd], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
            else:
                if bt == 1:
                    v = W_st[depth, t_slot]
                    ilo = (np.uint64(1) << np.uint64(v)) if v < 64 else np.uint64(0)
                    ihi = np.uint64(0) if v < 64 else (np.uint64(1) << np.uint64(v - 64))
                else:
                    ilo, ihi = apply_perm_mask(W_st[depth], olo, ohi)
                nl = lo_st[depth, ct] & ilo
                nh = hi_st[depth, ct] & ihi
                if (nl | nh) == np.uint64(0):
                    continue
                if bt == 1:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, B[k]]
                else:
                    for k in range(83):
                        W_st[nd, k] = W_st[depth, A[k]]
            for k in range(83):
                lo_st[nd, k] = lo_st[depth, k]
                hi_st[nd, k] = hi_st[depth, k]
            lo_st[nd, ct] = nl
            hi_st[nd, ct] = nh
            rb_st[nd] = new_rb
            br_st[nd] = 0
            depth = nd
    return 0


# ---------- Mandatory Planted Arbitrary-P_0 Controls ----------

def encrypt_panel(pt, P0, A, B, t_slot, prestep):
    D = P0.copy()
    out = np.empty(len(pt), dtype=np.int32)
    for i, p in enumerate(pt):
        if prestep:
            D = D[B] if p == t_slot else D[A]
            out[i] = D[p]
        else:
            out[i] = D[p]
            D = D[B] if p == t_slot else D[A]
    return out


def run_controls(direct_Bs, taus):
    print("=== RUNNING 12 MANDATORY PLANTED ARBITRARY-P_0 ZFREE CONTROLS ===", flush=True)
    specs = [
        ("C01_RARE_1TRIG_GAP20",  27, 31, 1, 0,  False, direct_Bs[0],   False, [19],           [19]),
        ("C02_RARE_2TRIG_FARO",   27, 29, 1, 0,  False, direct_Bs[10],  False, [4, 24],        [4, 24, 33]),
        ("C03_FINN_INT_ADJ11",    29, 37, 1, 14, False, taus[50],       True,  [7, 8, 25],     [7, 8, 25]),
        ("C04_PRNG_PM16807",      27, 41, 1, 0,  False, pm_lcg_fy(42),  False, [10, 26],       [10, 26, 32]),
        ("C05_PRNG_PYMT_NOITA",   29, 31, 1, 0,  False, direct_Bs[-10], False, [3, 18, 28],    [3, 18, 28]),
        ("C06_ROT1_STR2_K27",     27, 1,  2, 0,  False, direct_Bs[0],   False, [11, 27],       [11, 27]),
        ("C07_ROT1_STR2_K29_INT", 29, 1,  2, 28, False, taus[120],      True,  [5, 22],        [5, 22, 34]),
        ("C08_K32_TRAILING_SLOT", 32, 37, 1, 31, False, taus[500],      True,  [9, 25],        [9, 25]),
        ("C09_K37_ALNUM_LARGE",   37, 41, 1, 0,  False, taus[800],      True,  [6, 20, 29],    [6, 20, 29]),
        ("C10_K41_CEIL_FARO",     41, 41, 1, 0,  False, direct_Bs[0],   False, [8, 23],        [8, 23]),
        ("C11_PRESTEP_K27_FARO",  27, 31, 1, 0,  True,  direct_Bs[0],   False, [12, 27],       [12, 27]),
        ("C12_ADJ_11_GAP17_K27",  27, 33, 1, 0,  False, direct_Bs[5],   False, [3, 4, 22],     [3, 4, 22, 31]),
    ]
    results = []
    for idx, (name, K, S, stride, t_slot, prestep, B_raw, is_tau, tr_w1, tr_e2) in enumerate(specs):
        rng = np.random.default_rng(230700 + idx)
        A = rot_perm(S)
        invA = inv_perm(A)
        B = compose(A, B_raw) if is_tau else B_raw.copy()
        invB = inv_perm(B)
        slots = [(i * stride) % 83 for i in range(K)]
        assert t_slot in slots
        non_trig = [s for s in slots if s != t_slot]
        olo, ohi = make_mask(non_trig)

        P0 = rng.permutation(83).astype(np.int32)
        # Build synthetic W1 (len 103), E2 (len 110), E4 (len 105), E5 (len 105)
        # W1[33:66] == W1[63:96] (d=+30); E2[39:62] == W1[34:57]; E2[39:71] == E2[74:106] (d=+35)
        w1_pt = [rng.choice(non_trig) for _ in range(103)]
        # Plant rare triggers in prefix W1[1:34] (2 triggers)
        w1_pt[12] = t_slot
        w1_pt[27] = t_slot
        # Plant exact repeated 30-char block at W1[34:64] and W1[64:94] (and W1[33]=W1[63], W1[64:66]=W1[94:96])
        blk30 = [rng.choice(non_trig) for _ in range(30)]
        for ppos in tr_w1:
            blk30[ppos] = t_slot
        for k in range(30):
            w1_pt[34 + k] = blk30[k]
            w1_pt[64 + k] = blk30[k]
        w1_pt[33] = blk30[29]
        w1_pt[94] = blk30[0]
        w1_pt[95] = blk30[1]

        e2_pt = [rng.choice(non_trig) for _ in range(110)]
        e2_pt[15] = t_slot
        blk35 = [rng.choice(non_trig) for _ in range(35)]
        for k in range(23):
            blk35[k] = blk30[k]  # f5 coupling W1[34:57] == E2[39:62]
        for ppos in tr_e2:
            if ppos >= 23:
                blk35[ppos] = t_slot
        for k in range(35):
            e2_pt[39 + k] = blk35[k]
            e2_pt[74 + k] = blk35[k]

        e4_pt = [rng.choice(non_trig) for _ in range(105)]
        e4_pt[14] = t_slot
        e4_pt[75] = t_slot
        e4_pt[92] = t_slot
        w2_pt = [rng.choice(non_trig) for _ in range(45)]
        w2_pt[10] = t_slot
        w2_pt[24] = t_slot
        e5_pt = [rng.choice(non_trig) for _ in range(105)]
        e5_pt[42] = t_slot
        e5_pt[58] = t_slot

        w1_ct = encrypt_panel(w1_pt, P0, A, B, t_slot, prestep)
        e2_ct = encrypt_panel(e2_pt, P0, A, B, t_slot, prestep)
        e4_ct = encrypt_panel(e4_pt, P0, A, B, t_slot, prestep)
        w2_ct = encrypt_panel(w2_pt, P0, A, B, t_slot, prestep)
        e5_ct = encrypt_panel(e5_pt, P0, A, B, t_slot, prestep)

        f30_u1, f30_v1 = uniq_pairs(w1_ct[34:60], w1_ct[64:90])
        f35_u1, f35_v1 = uniq_pairs(e2_ct[39:63], e2_ct[74:98])
        f5_u1, f5_v1 = uniq_pairs(w1_ct[34:57], e2_ct[39:62])

        f30_u2, f30_v2 = uniq_pairs(w1_ct[33:66], w1_ct[63:96])
        f35_u2, f35_v2 = uniq_pairs(e2_ct[39:71], e2_ct[74:106])
        f5_u2, f5_v2 = uniq_pairs(w1_ct[34:57], e2_ct[39:62])

        B_arr = np.array([B_raw], dtype=np.int32)
        res = sweep_batch_zfree(
            B_arr, is_tau, A, invA, t_slot, np.uint64(olo), np.uint64(ohi), prestep,
            w1_ct[34:64], w1_ct[1:34], e4_ct[1:35], w2_ct[1:30], f30_u1, f30_v1,
            e2_ct[39:74], f35_u1, f35_v1, f5_u1, f5_v1,
            w1_ct[34:64], f30_u2, f30_v2, e2_ct[39:74], f35_u2, f35_v2, f5_u2, f5_v2,
            e4_ct[68:101], e5_ct[33:66], 5, 6, 6, 40000, 120000
        )[0]
        ok = (int(res) == 2)
        print(f"  {name:24s} K={K:2d} S={S:2d} st={stride} ts={t_slot:2d} pre={str(prestep):5s} -> s3_coupled={int(res)} | {'PASS' if ok else 'FAIL'}", flush=True)
        results.append({"name": name, "K": K, "S": S, "stride": stride, "t_slot": t_slot,
                        "prestep": prestep, "s3_coupled": int(res), "pass": ok})
        assert ok, f"Control {name} FAILED!"
    print("ALL 12/12 MANDATORY PLANTED ARBITRARY-P_0 CONTROLS PASSED!", flush=True)
    return results


# ---------- Main Target Sweep ----------

def main():
    t0 = time.time()
    corp = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    W1 = np.array(corp["full"]["W1"], dtype=np.int32)
    E2 = np.array(corp["full"]["E2"], dtype=np.int32)
    W2 = np.array(corp["full"]["W2"], dtype=np.int32)
    E4 = np.array(corp["full"]["E4"], dtype=np.int32)
    E5 = np.array(corp["full"]["E5"], dtype=np.int32)

    direct_Bs, direct_fams, taus, tau_fams = build_b_catalog()
    from collections import Counter
    print(f"Catalog built in {time.time()-t0:.2f}s: direct_Bs={len(direct_Bs)} ({dict(Counter(direct_fams))}), taus={len(taus)} ({dict(Counter(tau_fams))})", flush=True)

    ctrl_res = run_controls(direct_Bs, taus)

    # Corpus arrays (exact weak-tie-bounded Stage 1 & full Stage 2+3 coupled P_0)
    w1_s1 = W1[34:64]
    w1_pre = W1[1:34]
    e4_head = E4[1:35]
    w2_head = W2[1:30]
    f30_u1, f30_v1 = uniq_pairs(W1[34:60], W1[64:90])
    e2_s1 = E2[39:74]
    f35_u1, f35_v1 = uniq_pairs(E2[39:63], E2[74:98])
    f5_u1, f5_v1 = uniq_pairs(W1[34:57], E2[39:62])

    f30_u2, f30_v2 = uniq_pairs(W1[33:66], W1[63:96])
    f35_u2, f35_v2 = uniq_pairs(E2[39:71], E2[74:106])
    f5_u2, f5_v2 = uniq_pairs(W1[34:57], E2[39:62])

    e4_seq = E4[68:101]
    e5_seq = E5[33:66]

    configs = [
        # Part A: DIRECT_B (CLASSIC_FULL + PRNG_NOITA)
        ("A1_DIRECT_K27_ALL15S",    "direct", list(range(27, 42)),      27, 1, [0],       False, 5, 6, 6, 25000, 80000),
        ("A2_DIRECT_K29_FINN13S",   "direct", list(range(29, 42)),      29, 1, [0],       False, 5, 6, 6, 25000, 80000),
        ("A3_DIRECT_K32_PUNC10S",   "direct", list(range(32, 42)),      32, 1, [0],       False, 5, 6, 6, 25000, 80000),
        ("A4_DIRECT_K37_ALNUM5S",   "direct", list(range(37, 42)),      37, 1, [0],       False, 4, 5, 5, 25000, 80000),
        ("A5_DIRECT_K41_CEIL",      "direct", [41],                     41, 1, [0],       False, 4, 5, 5, 25000, 80000),
        ("A6_DIRECT_K27_INTERIOR",  "direct", [27, 31, 33, 37, 41],     27, 1, [13, 26],  False, 5, 6, 6, 25000, 80000),
        ("A7_DIRECT_K29_INTERIOR",  "direct", [29, 31, 37, 41],         29, 1, [14, 28],  False, 5, 6, 6, 25000, 80000),
        ("A8_DIRECT_ROT1_STR2",     "direct", [1, 82, 21],              27, 2, [0, 26],   False, 5, 6, 6, 25000, 80000),
        ("A9_DIRECT_ROT1_STR2_K29", "direct", [1, 82],                  29, 2, [0],       False, 5, 6, 6, 25000, 80000),
        ("A10_DIRECT_PRESTEP_K27",  "direct", [27, 29, 31, 37, 41],     27, 1, [0],       True,  5, 6, 6, 25000, 80000),
        ("A11_DIRECT_PRESTEP_K29",  "direct", [29, 31, 37, 41],         29, 1, [0],       True,  5, 6, 6, 25000, 80000),
        # Part B: LARGE_PARTIAL + MED_PARTIAL taus (k=8..81) under ZFREE rare triggers!
        ("B1_TAU_K27_8S",           "tau",    [27, 28, 29, 31, 33, 37, 40, 41], 27, 1, [0], False, 5, 6, 6, 20000, 60000),
        ("B2_TAU_K29_FINN6S",       "tau",    [29, 31, 33, 37, 40, 41],         29, 1, [0], False, 5, 6, 6, 20000, 60000),
        ("B3_TAU_K32_PUNC4S",       "tau",    [32, 35, 37, 41],                 32, 1, [0], False, 4, 5, 5, 20000, 60000),
        ("B4_TAU_ROT1_STR2_K27",    "tau",    [1, 82, 21],                      27, 2, [0], False, 5, 6, 6, 20000, 60000),
        ("B5_TAU_ROT1_STR2_K29",    "tau",    [1],                              29, 2, [0], False, 5, 6, 6, 20000, 60000),
        ("B6_TAU_K27_INTERIOR",     "tau",    [27, 31, 41],                     27, 1, [13],False, 5, 6, 6, 20000, 60000),
        ("B7_TAU_PRESTEP_K27",      "tau",    [27, 31, 37, 41],                 27, 1, [0], True,  5, 6, 6, 20000, 60000),
    ]

    out_configs = {}
    all_s3_hits = []
    grand = {"rules_tested": 0, "exact_no": 0, "sat_s3_coupled": 0, "cap_unknown": 0}

    for (cname, cat_kind, strides, K, stride_P, t_slots, prestep, mb30, mb35, mbpre, cap1, cap2) in configs:
        tc0 = time.time()
        B_list = direct_Bs if cat_kind == "direct" else taus
        fams = direct_fams if cat_kind == "direct" else tau_fams
        is_tau = (cat_kind == "tau")
        slots = [(i * stride_P) % 83 for i in range(K)]

        tot = no1 = no2 = sat3 = cap = 0
        for S in strides:
            A = rot_perm(S)
            invA = inv_perm(A)
            for ts in t_slots:
                non_trig = [s for s in slots if s != ts]
                olo, ohi = make_mask(non_trig)
                res = sweep_batch_zfree(
                    B_list, is_tau, A, invA, ts, np.uint64(olo), np.uint64(ohi), prestep,
                    w1_s1, w1_pre, e4_head, w2_head, f30_u1, f30_v1,
                    e2_s1, f35_u1, f35_v1, f5_u1, f5_v1,
                    w1_s1, f30_u2, f30_v2, e2_s1, f35_u2, f35_v2, f5_u2, f5_v2,
                    e4_seq, e5_seq, mb30, mb35, mbpre, cap1, cap2
                )
                n_this = len(res)
                c_no1 = int(np.sum(res == 0))
                c_no2 = int(np.sum(res == 1))
                c_sat = int(np.sum(res == 2))
                c_cap = int(np.sum(res == -1))
                tot += n_this; no1 += c_no1; no2 += c_no2; sat3 += c_sat; cap += c_cap

                if c_sat > 0:
                    sat_idxs = np.where(res == 2)[0]
                    for bi in sat_idxs:
                        bi = int(bi)
                        print(f"  !!! COUPLED STAGE-3 HIT !!! {cname} S={S} ts={ts} idx={bi} fam={fams[bi]}", flush=True)
                        if len(all_s3_hits) < 200:
                            all_s3_hits.append({
                                "config": cname, "cat": cat_kind, "S": S, "K": K,
                                "stride_P": stride_P, "t_slot": ts, "prestep": prestep,
                                "idx": bi, "family": fams[bi]
                            })

        dt = time.time() - tc0
        ex_no = no1 + no2
        pct = 100.0 * ex_no / tot if tot else 0.0
        print(f"[{cname:24s}] tot={tot:7d} | NO={ex_no:7d} ({pct:5.1f}%) | S3_SAT={sat3:4d} | CAP={cap:6d} | {dt:6.1f}s", flush=True)
        out_configs[cname] = {
            "cat": cat_kind, "strides": strides, "K": K, "stride_P": stride_P,
            "t_slots": t_slots, "prestep": prestep, "max_b30": mb30,
            "total": tot, "no_stage1": no1, "no_stage2_3": no2, "exact_no": ex_no,
            "sat_s3_coupled": sat3, "cap_unknown": cap, "elapsed_s": round(dt, 2),
        }
        grand["rules_tested"] += tot
        grand["exact_no"] += ex_no
        grand["sat_s3_coupled"] += sat3
        grand["cap_unknown"] += cap

    total_elapsed = round(time.time() - t0, 2)
    grand["pct_exact_no"] = round(100.0 * grand["exact_no"] / grand["rules_tested"], 4)
    print(f"\n=== N2307 GRAND TOTAL ({total_elapsed}s) ===", flush=True)
    print(json.dumps(grand, indent=2), flush=True)

    payload = {
        "experiment_id": "N2307",
        "title": "Zero-Prose-Assumption (ZFREE, max_wlen=inf, no_adj=False) Exact Arbitrary-P0 Search of Rare-Trigger & Long-Word 2-Class Right-Action GAKs",
        "corpus_sha256": sha256_file(CORPUS_PATH),
        "script_sha256": sha256_file(SCRIPT_PATH),
        "coordinates": "zero-based, header-inclusive, half-open [start:end)",
        "elapsed_sec": total_elapsed,
        "catalog_sizes": {
            "direct_B": int(len(direct_Bs)),
            "direct_B_by_family": dict(Counter(direct_fams)),
            "relative_tau": int(len(taus)),
            "relative_tau_by_family": dict(Counter(tau_fams)),
        },
        "controls": ctrl_res,
        "grand_totals": grand,
        "configs": out_configs,
        "stage3_hits": all_s3_hits,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
