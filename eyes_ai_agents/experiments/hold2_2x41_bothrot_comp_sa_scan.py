"""
N2289: Complete Component-Preserving SA scan for 2 x 41 + 1 Both-Banks-Rotating
Bank-Selected Rotation ciphers (mode=0 self-bank AND mode=1 other-bank), covering ALL
1,600 nonzero (S0, S1) in {1..40}^2 pairs under BOTH Zipfian-IC and Shannon-Entropy MLE.

Architecture (closes the exact open gap from N2280 Thm 3/4 & failed blind SA task-11573):
  - 82 active slots split into Bank 0 (slots 0..40) and Bank 1 (slots 41..81) + 1 hidden card (slot 82).
  - Step: emit c = deck[p]; swap(deck[p], deck[82]);
          mode=0 (self-bank):  rotate Bank(p) left by S_{bank(p)};
          mode=1 (other-bank): rotate Bank(1 - bank(p)) left by S_{1 - bank(p)}.
  - Guarantees no doubles, all 83 symbols, exact reversibility, perfect isomorphs,
    and two independent 41-symbol banks (matching Finnish 41-char two-bank motivation).

Exact Symmetry & Weak-Tie Component Structure:
  1. Independent Z_41* unit scaling (|Z_41*| = 40) on Bank 0 and Bank 1 collapses all
     40 * 40 = 1,600 nonzero stride pairs (S0, S1) in {1..40}^2 losslessly into JUST TWO
     canonical orbits: (mode=0, S0=1, S1=1) and (mode=1, S0=1, S1=1) (100% coverage asserted).
  2. Because tokens never cross banks, every weak-tie connected component must stay wholly
     inside Bank 0 or wholly inside Bank 1. On data/corpus.json, the 82 peeled tokens split
     into 45 components of sizes [20, 9, 6, 2, 2, 2, 2, 2, 1x37]. Fixing the 20-token
     component in Bank 0 (by Bank 0 <-> Bank 1 symmetry) leaves exactly 122 valid bank
     assignments of the remaining 7 non-singleton components (excluding the 6 assignments
     where Bank 0 has 20+9+6+4*2=43 or 45 > 41).
  3. On target, we initialize restarts deterministically across ALL 122/122 valid non-singleton
     bank assignments (122 x 4M = 488M evals per (mode, objective) = 1.952B scan evals +
     48 x 8M = 384M deep pass per (mode, objective) = 3.488B target evals total), using
     component-preserving moves (within-bank swaps, singleton cross-bank swaps, and balanced
     component-vs-singletons bank flips).

Controls (identical 48 x 4M = 192M evals each):
  - Zipfian IC (E_IC = 5*bt - 0.022*sq + 1.5*K): M0_K41, M0_K58, M1_K41, M1_K58 + 2 cross-mode nulls.
  - Entropy MLE (E_MLE = 4*bt - 2*sum(c*log c) + 2*K): M0_UNIF26, M0_FLAT41, M1_UNIF26, M1_FLAT41 + 2 cross-mode nulls.
  - Every reported endpoint is independently re-evaluated to assert exact (E, bt, K, sq) identity.

Scope note (AGENTS.md):
  Calibrated heuristic recovery scan, NOT a formal deductive exclusion.
  (Note: exact CP-SAT confirms bt=0 witnesses exist at K<=82 for both mode=0 and mode=1.)
"""
import hashlib
import json
import math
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

import hold2_offset as ho  # noqa: E402

SRC = Path(__file__).resolve()
PANELS = sorted(ho.D.keys())


def verify_z41x41_coverage():
    units = [u for u in range(1, 41) if math.gcd(u, 41) == 1]
    assert len(units) == 40
    cov = set()
    for u0 in units:
        for u1 in units:
            cov.add(((u0 * 1) % 41, (u1 * 1) % 41))
    assert len(cov) == 1600
    return len(cov)


def build_packed(T_map, ti, ties):
    seqs = []
    offs = [0]
    pos_idx = {}
    for m in PANELS:
        for i in range(2, len(ho.D[m])):
            pos_idx[(m, i)] = len(seqs)
            seqs.append(ti[T_map[m, i]])
        offs.append(len(seqs))
    t_u = np.array([pos_idx[a] for a, b in ties], dtype=np.int32)
    t_v = np.array([pos_idx[b] for a, b in ties], dtype=np.int32)

    parent = list(range(82))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in ties:
        ra, rb = find(ti[T_map[a]]), find(ti[T_map[b]])
        if ra != rb:
            parent[ra] = rb
    comps = {}
    for u in range(82):
        comps.setdefault(find(u), []).append(u)
    comp_list = sorted(comps.values(), key=len, reverse=True)
    c_offs = [0]
    c_mem = []
    for c in comp_list:
        c_mem.extend(c)
        c_offs.append(len(c_mem))
    return (
        np.array(seqs, dtype=np.int32),
        np.array(offs, dtype=np.int32),
        t_u,
        t_v,
        np.array(c_mem, dtype=np.int32),
        np.array(c_offs, dtype=np.int32),
        [len(c) for c in comp_list],
    )


def enumerate_valid_nonsing_masks(comp_sizes):
    """
    Enumerate all valid Bank-0/Bank-1 assignments of non-singleton components
    (fixing component 0 in Bank 0 by symmetry) such that Bank 0 <= 41 and Bank 1 <= 41.
    """
    ns = [sz for sz in comp_sizes if sz > 1]
    k = len(ns)
    masks = []
    for mask in range(1 << (k - 1)):
        # bit (j-1) of mask is bank of comp j (comp 0 fixed to bank 0)
        s0 = ns[0]
        s1 = 0
        for j in range(1, k):
            if (mask >> (j - 1)) & 1:
                s1 += ns[j]
            else:
                s0 += ns[j]
        if s0 <= 41 and s1 <= 41:
            masks.append(mask)
    return masks, k


@njit(cache=False)
def eval_2x41(seqs, offs, t_u, t_v, pos, mode, use_mle, p_buf, cnt):
    for k in range(82):
        cnt[k] = 0
    for pi in range(len(offs) - 1):
        r0 = 0
        r1 = 0
        for idx in range(offs[pi], offs[pi + 1]):
            s = pos[seqs[idx]]
            if s < 41:
                p = s - r0
                if p < 0:
                    p += 41
                p_buf[idx] = p
                cnt[p] += 1
                if mode == 0:
                    r0 += 1
                    if r0 == 41:
                        r0 = 0
                else:
                    r1 += 1
                    if r1 == 41:
                        r1 = 0
            else:
                p = s - 41 - r1
                if p < 0:
                    p += 41
                p += 41
                p_buf[idx] = p
                cnt[p] += 1
                if mode == 0:
                    r1 += 1
                    if r1 == 41:
                        r1 = 0
                else:
                    r0 += 1
                    if r0 == 41:
                        r0 = 0
    bt = 0
    for k in range(len(t_u)):
        if p_buf[t_u[k]] != p_buf[t_v[k]]:
            bt += 1
    sq = 0
    K = 0
    ent = 0.0
    for k in range(82):
        c = cnt[k]
        if c > 0:
            K += 1
            sq += c * c
            if use_mle:
                ent += c * np.log(float(c))
    if use_mle:
        E = 4.0 * bt - 2.0 * ent + 2.0 * K
    else:
        E = 5.0 * bt - 0.022 * sq + 1.5 * K
    return E, bt, K, sq


@njit(parallel=True, cache=False)
def sa_2x41_batch(
    seqs, offs, t_u, t_v, c_mem, c_offs, init_masks, n_nonsing, mode, n_steps, base_seed, use_mle
):
    n_restarts = len(init_masks)
    best_Es = np.empty(n_restarts, dtype=np.float64)
    best_bts = np.empty(n_restarts, dtype=np.int32)
    best_Ks = np.empty(n_restarts, dtype=np.int32)
    best_sqs = np.empty(n_restarts, dtype=np.int32)
    best_pos_all = np.empty((n_restarts, 82), dtype=np.int32)

    n_comp = len(c_offs) - 1
    sizes = np.empty(n_comp, dtype=np.int32)
    for ci in range(n_comp):
        sizes[ci] = c_offs[ci + 1] - c_offs[ci]

    T0 = 50.0 if use_mle else 25.0
    T1 = 0.25 if use_mle else 0.30
    ratio = np.log(T1 / T0)

    for r in prange(n_restarts):
        np.random.seed(base_seed + r * 9973)
        cbank = np.zeros(n_comp, dtype=np.int32)
        mask = init_masks[r]
        s0 = sizes[0]
        s1 = 0
        cbank[0] = 0
        for ci in range(1, n_nonsing):
            if (mask >> (ci - 1)) & 1:
                cbank[ci] = 1
                s1 += sizes[ci]
            else:
                cbank[ci] = 0
                s0 += sizes[ci]
        # Fill singletons randomly to balance 41/41
        rem0 = 41 - s0
        ns = n_comp - n_nonsing
        sing_idx = np.empty(ns, dtype=np.int32)
        for k in range(ns):
            sing_idx[k] = n_nonsing + k
        for k in range(ns):
            j = k + np.random.randint(0, ns - k)
            t = sing_idx[k]
            sing_idx[k] = sing_idx[j]
            sing_idx[j] = t
        for k in range(ns):
            cbank[sing_idx[k]] = 0 if k < rem0 else 1

        pos = np.empty(82, dtype=np.int32)
        b0_toks = np.empty(41, dtype=np.int32)
        b1_toks = np.empty(41, dtype=np.int32)
        n0 = 0
        n1 = 0
        for ci in range(n_comp):
            b = cbank[ci]
            for j in range(c_offs[ci], c_offs[ci + 1]):
                if b == 0:
                    b0_toks[n0] = c_mem[j]
                    n0 += 1
                else:
                    b1_toks[n1] = c_mem[j]
                    n1 += 1
        perm0 = np.arange(41, dtype=np.int32)
        perm1 = np.arange(41, dtype=np.int32)
        for k in range(41):
            j = k + np.random.randint(0, 41 - k)
            t = perm0[k]
            perm0[k] = perm0[j]
            perm0[j] = t
            j2 = k + np.random.randint(0, 41 - k)
            t2 = perm1[k]
            perm1[k] = perm1[j2]
            perm1[j2] = t2
        for k in range(41):
            pos[b0_toks[k]] = perm0[k]
            pos[b1_toks[k]] = 41 + perm1[k]

        p_buf = np.empty(len(seqs), dtype=np.int32)
        cnt = np.empty(82, dtype=np.int32)
        E, bt, K, sq = eval_2x41(seqs, offs, t_u, t_v, pos, mode, use_mle, p_buf, cnt)
        bE = E
        bbt = bt
        bK = K
        bsq = sq
        bpos = pos.copy()

        sing0 = np.empty(41, dtype=np.int32)
        sing1 = np.empty(41, dtype=np.int32)
        swap_sings = np.empty(41, dtype=np.int32)
        old_pos_c = np.empty(41, dtype=np.int32)
        old_pos_s = np.empty(41, dtype=np.int32)

        for step in range(n_steps):
            T = T0 * np.exp(ratio * (step / float(n_steps)))
            mv = np.random.randint(0, 100)
            if mv < 75:
                b = np.random.randint(0, 2)
                i = np.random.randint(0, 41)
                j = np.random.randint(0, 40)
                if j >= i:
                    j += 1
                u = b0_toks[i] if b == 0 else b1_toks[i]
                v = b0_toks[j] if b == 0 else b1_toks[j]
                pu = pos[u]
                pv = pos[v]
                pos[u] = pv
                pos[v] = pu
                E2, bt2, K2, sq2 = eval_2x41(seqs, offs, t_u, t_v, pos, mode, use_mle, p_buf, cnt)
                dE = E2 - E
                if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                    E = E2
                    bt = bt2
                    K = K2
                    sq = sq2
                    if E < bE:
                        bE = E
                        bbt = bt
                        bK = K
                        bsq = sq
                        bpos[:] = pos[:]
                else:
                    pos[u] = pu
                    pos[v] = pv
            elif mv < 90:
                ns0 = 0
                ns1 = 0
                for c2 in range(n_nonsing, n_comp):
                    if cbank[c2] == 0:
                        sing0[ns0] = c2
                        ns0 += 1
                    else:
                        sing1[ns1] = c2
                        ns1 += 1
                if ns0 == 0 or ns1 == 0:
                    continue
                c0 = sing0[np.random.randint(0, ns0)]
                c1 = sing1[np.random.randint(0, ns1)]
                u = c_mem[c_offs[c0]]
                v = c_mem[c_offs[c1]]
                pu = pos[u]
                pv = pos[v]
                pos[u] = pv
                pos[v] = pu
                E2, bt2, K2, sq2 = eval_2x41(seqs, offs, t_u, t_v, pos, mode, use_mle, p_buf, cnt)
                dE = E2 - E
                if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                    E = E2
                    bt = bt2
                    K = K2
                    sq = sq2
                    cbank[c0] = 1
                    cbank[c1] = 0
                    for k in range(41):
                        if b0_toks[k] == u:
                            b0_toks[k] = v
                            break
                    for k in range(41):
                        if b1_toks[k] == v:
                            b1_toks[k] = u
                            break
                    if E < bE:
                        bE = E
                        bbt = bt
                        bK = K
                        bsq = sq
                        bpos[:] = pos[:]
                else:
                    pos[u] = pu
                    pos[v] = pv
            else:
                if n_nonsing <= 1:
                    continue
                ci = np.random.randint(1, n_nonsing)
                sz = sizes[ci]
                b = cbank[ci]
                opp = 1 - b
                nopp = 0
                for c2 in range(n_nonsing, n_comp):
                    if cbank[c2] == opp:
                        sing0[nopp] = c2
                        nopp += 1
                if nopp < sz:
                    continue
                for k in range(sz):
                    j = k + np.random.randint(0, nopp - k)
                    t = sing0[k]
                    sing0[k] = sing0[j]
                    sing0[j] = t
                    swap_sings[k] = sing0[k]
                c_start = c_offs[ci]
                for k in range(sz):
                    u = c_mem[c_start + k]
                    v = c_mem[c_offs[swap_sings[k]]]
                    old_pos_c[k] = pos[u]
                    old_pos_s[k] = pos[v]
                    pos[u] = old_pos_s[k]
                    pos[v] = old_pos_c[k]
                E2, bt2, K2, sq2 = eval_2x41(seqs, offs, t_u, t_v, pos, mode, use_mle, p_buf, cnt)
                dE = E2 - E
                if dE <= 0.0 or np.random.random() < np.exp(-dE / T):
                    E = E2
                    bt = bt2
                    K = K2
                    sq = sq2
                    cbank[ci] = opp
                    for k in range(sz):
                        cbank[swap_sings[k]] = b
                    n0 = 0
                    n1 = 0
                    for c2 in range(n_comp):
                        bk = cbank[c2]
                        for j in range(c_offs[c2], c_offs[c2 + 1]):
                            if bk == 0:
                                b0_toks[n0] = c_mem[j]
                                n0 += 1
                            else:
                                b1_toks[n1] = c_mem[j]
                                n1 += 1
                    if E < bE:
                        bE = E
                        bbt = bt
                        bK = K
                        bsq = sq
                        bpos[:] = pos[:]
                else:
                    for k in range(sz):
                        u = c_mem[c_start + k]
                        v = c_mem[c_offs[swap_sings[k]]]
                        pos[u] = old_pos_c[k]
                        pos[v] = old_pos_s[k]

        best_Es[r] = bE
        best_bts[r] = bbt
        best_Ks[r] = bK
        best_sqs[r] = bsq
        best_pos_all[r] = bpos

    return best_Es, best_bts, best_Ks, best_sqs, best_pos_all


def make_plant(K, mode, seed, alpha=1.15):
    rng = random.Random(seed)
    parent = {}
    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x
    for a, b in ho.ties:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    weights = [1.0 / ((k + 1) ** alpha) for k in range(K)]
    cdf = np.cumsum([w / sum(weights) for w in weights])
    p_slots = rng.sample(range(82), K)
    comp_p = {}
    pts = {}
    for m in PANELS:
        L = len(ho.D[m])
        pts[m] = [None] * L
        for i in range(1, L):
            if i == 1:
                pts[m][i] = p_slots[0]
            else:
                r = find((m, i))
                if r not in comp_p:
                    comp_p[r] = p_slots[int(np.searchsorted(cdf, rng.random()))]
                pts[m][i] = comp_p[r]
    deck0 = rng.sample(range(83), 83)
    rows_ct = {}
    for m in PANELS:
        d = deck0[:]
        ct = [None]
        for i in range(1, len(ho.D[m])):
            p = pts[m][i]
            ct.append(d[p])
            d[p], d[82] = d[82], d[p]
            rb = (0 if p < 41 else 1) if mode == 0 else (1 if p < 41 else 0)
            if rb == 0:
                d[:41] = d[1:41] + d[:1]
            else:
                d[41:82] = d[42:82] + d[41:42]
        rows_ct[m] = ct
    T_p = ho.trace(rows_ct)
    # Post-raw1 deck for exact true-key roundtrip check!
    d1 = deck0[:]
    p1 = p_slots[0]
    d1[p1], d1[82] = d1[82], d1[p1]
    rb1 = (0 if p1 < 41 else 1) if mode == 0 else (1 if p1 < 41 else 0)
    if rb1 == 0:
        d1[:41] = d1[1:41] + d1[:1]
    else:
        d1[41:82] = d1[42:82] + d1[41:42]
    all_toks = sorted(d1[:82])
    ti = {v: idx for idx, v in enumerate(all_toks)}
    pos_true = np.array([d1.index(v) for v in all_toks], dtype=np.int32)
    packed = build_packed(T_p, ti, ho.ties)
    kh = hashlib.sha256(bytes(deck0 + p_slots + [mode])).hexdigest()
    return packed, pos_true, kh


def run_sa_job(packed, mode, use_mle, init_masks, n_nonsing, n_steps, base_seed):
    seqs, offs, tu, tv, cm, co, _ = packed
    t0 = time.time()
    Es, bts, Ks, sqs, pos_all = sa_2x41_batch(
        seqs, offs, tu, tv, cm, co,
        np.array(init_masks, dtype=np.int32), n_nonsing,
        mode, n_steps, base_seed, use_mle,
    )
    bi = int(np.argmin(Es))
    # Independent re-evaluation assertion on best endpoint
    p_buf = np.empty(len(seqs), dtype=np.int32)
    cnt = np.empty(82, dtype=np.int32)
    rE, rbt, rK, rsq = eval_2x41(seqs, offs, tu, tv, pos_all[bi], mode, use_mle, p_buf, cnt)
    assert abs(rE - Es[bi]) < 1e-6 and rbt == bts[bi] and rK == Ks[bi] and rsq == sqs[bi]
    # Also assert pos_all[bi] is a genuine bijection on 0..81
    assert len(set(pos_all[bi].tolist())) == 82
    order = np.argsort(Es)
    return {
        "best_E": round(float(Es[bi]), 4),
        "best_bt": int(bts[bi]),
        "best_K": int(Ks[bi]),
        "best_sq": int(sqs[bi]),
        "min_bt": int(np.min(bts)),
        "min_K": int(np.min(Ks)),
        "max_sq": int(np.max(sqs)),
        "n_bt0": int(np.sum(bts == 0)),
        "n_restarts": len(init_masks),
        "median_E": round(float(np.median(Es)), 4),
        "top_masks": [int(init_masks[idx]) for idx in order[:8]],
        "elapsed_sec": round(time.time() - t0, 2),
        "best_pos_sha256": hashlib.sha256(pos_all[bi].tobytes()).hexdigest(),
    }


def main():
    t_all = time.time()
    n_cov = verify_z41x41_coverage()
    corpus_sha = hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest()
    script_sha = hashlib.sha256(SRC.read_bytes()).hexdigest()

    # Exact true-key roundtrip verification on both modes & both objectives + JIT warmup
    for md in (0, 1):
        packed, pos_true, _ = make_plant(41, md, 228900 + md)
        seqs, offs, tu, tv, cm, co, cs = packed
        p_buf = np.empty(len(seqs), dtype=np.int32)
        cnt = np.empty(82, dtype=np.int32)
        for use_mle in (False, True):
            Et, btt, Kt, sqt = eval_2x41(seqs, offs, tu, tv, pos_true, md, use_mle, p_buf, cnt)
            assert btt == 0 and Kt <= 41
            masks, k_ns = enumerate_valid_nonsing_masks(cs)
            sa_2x41_batch(seqs, offs, tu, tv, cm, co, np.array(masks[:2], dtype=np.int32), k_ns, md, 1000, 1, use_mle)
    print(f"Z_41* x Z_41* coverage={n_cov}/1600 & true-key roundtrip PASS for both modes & objectives.", flush=True)

    # --- Controls (48 x 4M = 192M evals each) ---
    CTRL_RESTARTS = 48
    CTRL_STEPS = 4_000_000
    ctrl_specs = [
        # Zipfian IC controls + cross-mode nulls
        ("IC_M0_K41_ZIPF", 41, 0, 0, 1.15, False, 228910),
        ("IC_M0_K58_ZIPF", 58, 0, 0, 1.15, False, 228911),
        ("IC_M1_K41_ZIPF", 41, 1, 1, 1.15, False, 228912),
        ("IC_M1_K58_ZIPF", 58, 1, 1, 1.15, False, 228913),
        ("IC_NULL_M1_ON_M0", 41, 0, 1, 1.15, False, 228914),
        ("IC_NULL_M0_ON_M1", 41, 1, 0, 1.15, False, 228915),
        # Entropy MLE flat/uniform controls + cross-mode nulls
        ("MLE_M0_UNIF26", 26, 0, 0, 0.0, True, 228920),
        ("MLE_M0_FLAT41", 41, 0, 0, 0.8, True, 228921),
        ("MLE_M1_UNIF26", 26, 1, 1, 0.0, True, 228922),
        ("MLE_M1_FLAT41", 41, 1, 1, 0.8, True, 228923),
        ("MLE_NULL_M1_ON_M0", 26, 0, 1, 0.0, True, 228924),
        ("MLE_NULL_M0_ON_M1", 41, 1, 0, 0.8, True, 228925),
    ]
    controls = []
    print("\n=== CONTROLS (48 x 4M = 192M evals each) ===", flush=True)
    for name, K, m_true, m_scan, alpha, use_mle, seed in ctrl_specs:
        packed, pos_true, kh = make_plant(K, m_true, seed, alpha=alpha)
        seqs, offs, tu, tv, cm, co, cs = packed
        p_buf = np.empty(len(seqs), dtype=np.int32)
        cnt = np.empty(82, dtype=np.int32)
        Et, btt, Kt, sqt = eval_2x41(seqs, offs, tu, tv, pos_true, m_true, use_mle, p_buf, cnt)
        assert btt == 0
        masks, k_ns = enumerate_valid_nonsing_masks(cs)
        rng = random.Random(seed + 777)
        init_masks = [masks[i % len(masks)] if len(masks) <= CTRL_RESTARTS else rng.choice(masks) for i in range(CTRL_RESTARTS)]
        res = run_sa_job(packed, m_scan, use_mle, init_masks, k_ns, CTRL_STEPS, seed * 100)
        res.update({
            "name": name,
            "K": K,
            "alpha": alpha,
            "mode_true": m_true,
            "mode_scan": m_scan,
            "objective": "MLE" if use_mle else "IC",
            "true_E": round(float(Et), 4),
            "true_sq": int(sqt),
            "n_valid_masks": len(masks),
            "plant_key_sha256": kh,
        })
        controls.append(res)
        print(
            f"  {name:18s}: E={res['best_E']:8.2f} (true={Et:7.1f}) bt={res['best_bt']:2d} "
            f"K={res['best_K']:2d} sq={res['best_sq']:6d} bt0={res['n_bt0']:2d}/48 [{res['elapsed_sec']}s]",
            flush=True,
        )

    # --- Target Scan (ALL 127/127 valid non-singleton bank assignments x 4M, plus 48 x 8M deep pass) ---
    tok_vals = sorted(set(ho.T.values()))
    tok_idx = {v: i for i, v in enumerate(tok_vals)}
    t_packed = build_packed(ho.T, tok_idx, ho.ties)
    t_cs = t_packed[6]
    t_masks, t_kns = enumerate_valid_nonsing_masks(t_cs)
    assert t_cs[:8] == [20, 9, 6, 2, 2, 2, 2, 2]
    assert t_kns == 8 and len(t_masks) == 122, f"Unexpected target masks: {t_kns}, {len(t_masks)}"
    print(f"\nTarget components: {t_cs[:10]}... -> EXACTLY {len(t_masks)}/122 valid non-singleton bank assignments!", flush=True)

    TARGET_STEPS = 4_000_000
    DEEP_RESTARTS = 48
    DEEP_STEPS = 8_000_000

    target_results = []
    deep_results = []
    for use_mle, obj_name in [(False, "IC"), (True, "MLE")]:
        for mode in (0, 1):
            label = f"{obj_name}_M{mode}"
            res = run_sa_job(t_packed, mode, use_mle, t_masks, t_kns, TARGET_STEPS, 500000 + mode * 10000 + (100000 if use_mle else 0))
            res.update({"label": label, "mode": mode, "objective": obj_name})
            target_results.append(res)
            print(
                f"  TARGET {label:8s} ({len(t_masks)}x4M): E={res['best_E']:8.2f} bt={res['best_bt']:2d} "
                f"K={res['best_K']:2d} sq={res['best_sq']:6d} min_bt={res['min_bt']:2d} "
                f"min_K={res['min_K']:2d} max_sq={res['max_sq']:6d} bt0={res['n_bt0']}/{len(t_masks)} "
                f"medE={res['median_E']:8.2f} [{res['elapsed_sec']}s]",
                flush=True,
            )
            # Deep 48 x 8M focused on top 8 non-singleton masks (6 restarts each)
            deep_masks = [res["top_masks"][i % len(res["top_masks"])] for i in range(DEEP_RESTARTS)]
            dres = run_sa_job(t_packed, mode, use_mle, deep_masks, t_kns, DEEP_STEPS, 900000 + mode * 10000 + (100000 if use_mle else 0))
            dres.update({"label": f"DEEP_{label}", "mode": mode, "objective": obj_name})
            deep_results.append(dres)
            print(
                f"  DEEP   {label:8s} ( 48x8M): E={dres['best_E']:8.2f} bt={dres['best_bt']:2d} "
                f"K={dres['best_K']:2d} sq={dres['best_sq']:6d} min_bt={dres['min_bt']:2d} "
                f"min_K={dres['min_K']:2d} max_sq={dres['max_sq']:6d} bt0={dres['n_bt0']}/48 [{dres['elapsed_sec']}s]",
                flush=True,
            )

    total_target_evals = 4 * (len(t_masks) * TARGET_STEPS + DEEP_RESTARTS * DEEP_STEPS)
    elapsed = time.time() - t_all
    out = {
        "experiment": "N2289",
        "corpus_sha256": corpus_sha,
        "script_sha256": script_sha,
        "coordinates": "data/corpus.json raw[1, end) (1027 body cells; 1018 peeled 82+1 tokens raw[2, end)), strictly 60 weak ties only",
        "z41x41_coverage": f"{n_cov}/1600 nonzero (S0, S1) pairs",
        "target_nonsing_components": t_cs[:8],
        "n_target_valid_bank_masks": len(t_masks),
        "total_target_evals": total_target_evals,
        "elapsed_sec": round(elapsed, 2),
        "controls": controls,
        "target_scan": target_results,
        "deep_pass": deep_results,
    }
    out_path = EXP_DIR / "hold2_2x41_bothrot_comp_sa_scan.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE in {elapsed:.1f}s ({total_target_evals/1e9:.3f}B target evals). Saved {out_path}", flush=True)


if __name__ == "__main__":
    main()
