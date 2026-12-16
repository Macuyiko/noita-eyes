"""
Complete 126-Orbit Calibrated SA Scan of Symmetric Neighbor-Exchange Ciphers
(User #16 #4 Row 4: [if trig[p]:] swap(deck[(p-D)%M], deck[(p+D)%M]); rot(deck[:M], S))
Across BOTH Raw-83 (42 Canonical Orbits = 6,806 * 2^83 = 6.58e28 Ciphers) AND
82+1 Hidden-Card Peeled Deck (84 Canonical Orbits = 6,560 * 2^82 = 3.17e28 Ciphers),
Covering BOTH Binary-Triggered and Fixed Unconditional Modes + IC & Entropy-MLE Deep Passes.

Model (common raw1 reset, strictly data/corpus.json raw[1, end) and the 60 repeat-supported
weak ties only, no language/layout/class-size assumptions, keeping K=41..58+ live):
  - Raw-83 (M=83, 1,027 body cells raw[1, end)):
      emit c = deck[p]; [if trig[p]:] swap(deck[(p-D)%83], deck[(p+D)%83]); rot(deck, S).
  - 82+1 Hidden Card (M=82, 1,018 peeled tokens raw[2, end), exact equivariant peeling of swap(p,82)):
      emit c = deck[p]; swap(deck[p], deck[82]);
      [if trig[p]:] swap(deck[(p-D)%82], deck[(p+D)%82]); rot(deck[:82], S).

Exact Symmetry Reduction:
  - Because swap(p-D, p+D) == swap(p+D, p-D), (D, S) and (-D mod M, S) are identical rules.
  - Unit scaling q -> u*q (u in Z_M*) maps (D, S) -> (u*D mod M, u*S mod M) and preserves
    arbitrary trigger subsets trig in {0,1}^M.
  - Raw-83: ALL 82 * 83 = 6,806 non-degenerate (D!=0, S) pairs collapse losslessly into
    EXACTLY 42 canonical orbits.
  - 82+1: ALL 80 * 82 = 6,560 non-degenerate (2*D != 0 mod 82, S) pairs collapse losslessly
    into EXACTLY 84 canonical orbits.
"""
import hashlib
import json
import math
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

SRC = Path(__file__).resolve()
CORP = ho.D
TIES = ho.ties
PNAMES = hs.PNAMES

# Raw-83 flat corpus (raw[1, end), 1,027 cells)
R83_LENS = np.array([len(CORP[m]) - 1 for m in PNAMES], dtype=np.int32)
R83_OFFS = np.zeros(len(PNAMES) + 1, dtype=np.int32)
R83_OFFS[1:] = np.cumsum(R83_LENS)
R83_TOT = int(R83_OFFS[-1])
R83_CT = np.empty(R83_TOT, dtype=np.int32)
_r83_pm = {}
for _mi, _m in enumerate(PNAMES):
    for _j, _c in enumerate(CORP[_m][1:]):
        _idx = int(R83_OFFS[_mi]) + _j
        R83_CT[_idx] = _c
        _r83_pm[(_m, _j + 1)] = _idx
R83_TU = np.array([_r83_pm[a] for a, b in TIES], dtype=np.int32)
R83_TV = np.array([_r83_pm[b] for a, b in TIES], dtype=np.int32)

# Peeled 82+1 flat corpus (raw[2, end), 1,018 peeled tokens, exact swap(p,82) peel)
_tr_corp = hs.trace(CORP)
H82_SEQS, H82_OFFS, H82_TU, H82_TV, _, _ = hs.pack_instance(_tr_corp, TIES, sym1=CORP[PNAMES[0]][1])
H82_TOT = int(H82_SEQS.shape[0])

NLOGN = np.array([0.0] + [n * np.log(float(n)) for n in range(1, max(R83_TOT, H82_TOT) + 2)], dtype=np.float64)


def build_sym_orbits(M):
    units = [u for u in range(1, M) if math.gcd(u, M) == 1]
    valid_D = [D for D in range(1, M) if (2 * D) % M != 0]
    seen = set()
    orbits = []
    for S in range(M):
        for D in valid_D:
            if (D, S) in seen:
                continue
            orb = set()
            for u in units:
                orb.add(((u * D) % M, (u * S) % M))
                orb.add(((-u * D) % M, (u * S) % M))
            seen |= orb
            rep = min(orb, key=lambda x: (x[1], x[0]))
            orbits.append((rep[0], rep[1], len(orb)))
    assert len(seen) == len(valid_D) * M
    assert sum(sz for _, _, sz in orbits) == len(valid_D) * M
    orbits.sort(key=lambda x: (x[1], x[0]))
    return orbits


# ---------- Exact Evaluators (Numba + Independent Pure-Python Verifier) ----------

@njit
def eval_sym_M(seqs, offs, tu, tv, d0, trig, D_v, S_v, M, nlogn):
    p_arr = np.empty(seqs.shape[0], dtype=np.int32)
    cnt = np.zeros(M, dtype=np.int32)
    d = np.empty(M, dtype=np.int32)
    inv = np.empty(M, dtype=np.int32)
    for mi in range(9):
        for k in range(M):
            c = d0[k]; d[k] = c; inv[c] = k
        rot = 0
        for idx in range(offs[mi], offs[mi + 1]):
            c = seqs[idx]
            phys = inv[c]
            p = phys - rot
            if p < 0:
                p += M
            p_arr[idx] = p
            cnt[p] += 1
            if trig[p] == 1:
                q1 = phys - D_v
                if q1 < 0:
                    q1 += M
                q2 = phys + D_v
                if q2 >= M:
                    q2 -= M
                c1 = d[q1]; c2 = d[q2]
                d[q1] = c2; inv[c2] = q1
                d[q2] = c1; inv[c1] = q2
            rot += S_v
            if rot >= M:
                rot -= M
    bt = 0
    for t in range(tu.shape[0]):
        if p_arr[tu[t]] != p_arr[tv[t]]:
            bt += 1
    ku = 0; sq = 0; ent = 0.0
    for p in range(M):
        c = cnt[p]
        if c > 0:
            ku += 1
            sq += c * c
            ent += nlogn[c]
    return bt, ku, sq, ent


def independent_verify(seqs, offs, tu, tv, d0, trig, D_v, S_v, M, obj_mode):
    assert len(d0) == M and sorted(int(x) for x in d0) == list(range(M)), "d0 not a bijection!"
    assert len(trig) == M and all(int(x) in (0, 1) for x in trig), "trig invalid!"
    p_arr = [0] * int(seqs.shape[0])
    cnt = [0] * M
    for mi in range(9):
        d = [int(x) for x in d0]
        inv = [0] * M
        for k, c in enumerate(d):
            inv[c] = k
        rot = 0
        for idx in range(int(offs[mi]), int(offs[mi + 1])):
            c = int(seqs[idx])
            phys = inv[c]
            p = (phys - rot) % M
            p_arr[idx] = p
            cnt[p] += 1
            if trig[p] == 1:
                q1 = (phys - D_v) % M
                q2 = (phys + D_v) % M
                c1, c2 = d[q1], d[q2]
                d[q1] = c2; inv[c2] = q1
                d[q2] = c1; inv[c1] = q2
            rot = (rot + S_v) % M
    bt = sum(1 for a, b in zip(tu, tv) if p_arr[int(a)] != p_arr[int(b)])
    ku = sum(1 for c in cnt if c > 0)
    sq = sum(c * c for c in cnt)
    ent = sum(float(NLOGN[c]) for c in cnt if c > 0)
    E = (5.0 * bt + 1.5 * ku - 0.022 * sq) if obj_mode == 0 else (5.0 * bt - 2.2 * ent)
    return E, bt, ku, sq, ent


@njit
def xorshift64(s):
    s ^= (s << np.uint64(13))
    s ^= (s >> np.uint64(7))
    s ^= (s << np.uint64(17))
    return s


@njit
def sa_sym_M(seqs, offs, tu, tv, D_v, S_v, M, trig_mode, obj_mode, n_steps, seed, nlogn):
    """
    trig_mode=0: fixed unconditional (trig == all 1s)
    trig_mode=1: binary-triggered (optimize d0 in S_M and trig in {0,1}^M jointly)
    obj_mode=0: Zipfian IC (5.0*bt + 1.5*ku - 0.022*sq)
    obj_mode=1: Shannon Entropy MLE (5.0*bt - 2.2*ent)
    """
    st = np.uint64(seed)
    d0 = np.arange(M, dtype=np.int32)
    for k in range(M - 1, 0, -1):
        st = xorshift64(st); j = np.int64(st % np.uint64(k + 1))
        tmp = d0[k]; d0[k] = d0[j]; d0[j] = tmp

    trig = np.ones(M, dtype=np.int8)
    if trig_mode == 1:
        for k in range(M):
            st = xorshift64(st)
            trig[k] = np.int8(1 if (st % np.uint64(4)) == 0 else 0)

    bt, ku, sq, ent = eval_sym_M(seqs, offs, tu, tv, d0, trig, D_v, S_v, M, nlogn)
    cur_e = (5.0 * bt + 1.5 * ku - 0.022 * sq) if obj_mode == 0 else (5.0 * bt - 2.2 * ent)
    best_e = cur_e; best_bt = bt; best_ku = ku; best_sq = sq
    best_d = d0.copy()
    best_t = trig.copy()

    T0 = 35.0 if obj_mode == 0 else 45.0
    T1 = 0.20
    lr = np.log(T1 / T0)
    temp = T0

    for step in range(n_steps):
        if (step & 1023) == 0:
            temp = T0 * np.exp(lr * (step / float(n_steps)))
        st = xorshift64(st)
        rm = np.int64(st % np.uint64(100))
        if trig_mode == 1 and rm < 25:
            st = xorshift64(st); k = np.int64(st % np.uint64(M))
            trig[k] ^= 1
            nbt, nku, nsq, nent = eval_sym_M(seqs, offs, tu, tv, d0, trig, D_v, S_v, M, nlogn)
            ne = (5.0 * nbt + 1.5 * nku - 0.022 * nsq) if obj_mode == 0 else (5.0 * nbt - 2.2 * nent)
            de = ne - cur_e
            acc = (de <= 0.0)
            if not acc:
                st = xorshift64(st)
                if (st >> np.uint64(11)) * (1.0 / 9007199254740992.0) < np.exp(-de / temp):
                    acc = True
            if acc:
                cur_e = ne; bt = nbt; ku = nku; sq = nsq; ent = nent
                if ne < best_e:
                    best_e = ne; best_bt = bt; best_ku = ku; best_sq = sq
                    for q in range(M):
                        best_d[q] = d0[q]; best_t[q] = trig[q]
            else:
                trig[k] ^= 1
        else:
            if (trig_mode == 0 and rm < 35) or (trig_mode == 1 and rm < 48):
                st = xorshift64(st); a = np.int64(st % np.uint64(M))
                st = xorshift64(st)
                b = (a + 2 * D_v) % M if (st & np.uint64(1)) == 0 else (a + 1) % M
            else:
                st = xorshift64(st); a = np.int64(st % np.uint64(M))
                st = xorshift64(st); b = np.int64(st % np.uint64(M - 1))
                if b >= a:
                    b += 1
            tmp = d0[a]; d0[a] = d0[b]; d0[b] = tmp
            nbt, nku, nsq, nent = eval_sym_M(seqs, offs, tu, tv, d0, trig, D_v, S_v, M, nlogn)
            ne = (5.0 * nbt + 1.5 * nku - 0.022 * nsq) if obj_mode == 0 else (5.0 * nbt - 2.2 * nent)
            de = ne - cur_e
            acc = (de <= 0.0)
            if not acc:
                st = xorshift64(st)
                if (st >> np.uint64(11)) * (1.0 / 9007199254740992.0) < np.exp(-de / temp):
                    acc = True
            if acc:
                cur_e = ne; bt = nbt; ku = nku; sq = nsq; ent = nent
                if ne < best_e:
                    best_e = ne; best_bt = bt; best_ku = ku; best_sq = sq
                    for q in range(M):
                        best_d[q] = d0[q]; best_t[q] = trig[q]
            else:
                tmp = d0[a]; d0[a] = d0[b]; d0[b] = tmp
    return best_e, best_bt, best_ku, best_sq, best_d, best_t


@njit(parallel=True)
def batch_sa(seqs, offs, tu, tv, D_v, S_v, M, trig_mode, obj_mode, nr, n_steps, base_seed, nlogn):
    Es = np.empty(nr, dtype=np.float64)
    bts = np.empty(nr, dtype=np.int32)
    kus = np.empty(nr, dtype=np.int32)
    sqs = np.empty(nr, dtype=np.int32)
    ds = np.empty((nr, M), dtype=np.int32)
    ts = np.empty((nr, M), dtype=np.int8)
    for r in prange(nr):
        e, bt, ku, sq, bd, btr = sa_sym_M(
            seqs, offs, tu, tv, D_v, S_v, M, trig_mode, obj_mode, n_steps, base_seed + r * 1000003, nlogn
        )
        Es[r] = e; bts[r] = bt; kus[r] = ku; sqs[r] = sq
        for q in range(M):
            ds[r, q] = bd[q]; ts[r, q] = btr[q]
    return Es, bts, kus, sqs, ds, ts


# ---------- Planted Control Generators (Full End-to-End Encryption) ----------

def make_planted(arch, D_v, S_v, K_v, alpha, dens, seed):
    rng = np.random.default_rng(seed)
    M = 82 if arch == "H82" else 83
    deck0 = rng.permutation(83).tolist()
    heads = sorted(rng.choice(M, size=K_v, replace=False).tolist())
    w = np.array([1.0 / ((r + 1) ** alpha) for r in range(K_v)], dtype=np.float64)
    w /= w.sum()
    trig = np.ones(M, dtype=np.int8) if dens >= 1.0 else (rng.random(M) < dens).astype(np.int8)

    par = {}
    def fnd(x):
        while par.get(x, x) != x:
            par[x] = par.get(par[x], par[x]); x = par[x]
        return x
    for u, v in TIES:
        a, b = fnd(u), fnd(v)
        if a != b:
            par[a] = b
    cls_h = {}
    rows = {}
    d1_true = None
    for m in PNAMES:
        row = CORP[m]
        d = deck0[:]
        r = [row[0]]
        for i in range(1, len(row)):
            if arch == "H82" and i == 1:
                p = heads[0]
            else:
                rt = fnd((m, i))
                if rt not in cls_h:
                    cls_h[rt] = int(rng.choice(heads, p=w))
                p = cls_h[rt]
            r.append(d[p])
            if arch == "H82":
                d[p], d[82] = d[82], d[p]
            if trig[p] == 1:
                q1 = (p - D_v) % M
                q2 = (p + D_v) % M
                d[q1], d[q2] = d[q2], d[q1]
            if S_v:
                d[:M] = d[S_v:M] + d[:S_v]
            if arch == "H82" and i == 1:
                d1_true = d[:82]
        rows[m] = r

    if arch == "H82":
        tr = hs.trace(rows)
        seqs, offs, tu, tv, t2i, _ = hs.pack_instance(tr, TIES, sym1=rows[PNAMES[0]][1])
        d_true = np.array([t2i[x] for x in d1_true], dtype=np.int32)
    else:
        seqs = np.empty(R83_TOT, dtype=np.int32)
        for mi, m in enumerate(PNAMES):
            seqs[int(R83_OFFS[mi]):int(R83_OFFS[mi + 1])] = rows[m][1:]
        offs, tu, tv = R83_OFFS, R83_TU, R83_TV
        d_true = np.array(deck0, dtype=np.int32)

    key_sha = hashlib.sha256(bytes(deck0 + heads + trig.tolist() + [D_v, S_v])).hexdigest()
    return seqs, offs, tu, tv, d_true, trig, key_sha


def summarize(seqs, offs, tu, tv, D_v, S_v, M, obj_mode, Es, bts, kus, sqs, ds, ts):
    bi = int(np.argmin(Es))
    bd = ds[bi].tolist()
    bt_arr = ts[bi].tolist()
    vE, vbt, vku, vsq, _ = independent_verify(seqs, offs, tu, tv, bd, bt_arr, D_v, S_v, M, obj_mode)
    assert abs(vE - float(Es[bi])) < 1e-6 and vbt == int(bts[bi]) and vku == int(kus[bi]) and vsq == int(sqs[bi]), (
        f"Verifier mismatch: {(vE, vbt, vku, vsq)} vs {(Es[bi], bts[bi], kus[bi], sqs[bi])}"
    )
    return {
        "best_E": round(float(vE), 3),
        "med_E": round(float(np.median(Es)), 3),
        "bt": int(vbt),
        "min_bt": int(np.min(bts)),
        "K": int(vku),
        "sq": int(vsq),
        "bt0_hits": int(np.sum(bts == 0)),
        "trig_ones": int(sum(bt_arr)),
        "n_restarts": int(len(Es)),
        "best_key_sha256": hashlib.sha256(bytes(bd + bt_arr)).hexdigest(),
    }


def main():
    t_all = time.time()
    orbs_r83 = build_sym_orbits(83)
    orbs_h82 = build_sym_orbits(82)
    assert len(orbs_r83) == 42 and len(orbs_h82) == 84

    NR_SCAN = 24
    STEPS_SCAN = 1_200_000
    NR_DEEP = 48
    STEPS_DEEP = 3_000_000

    out = {
        "script": str(SRC.relative_to(ROOT)),
        "script_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
        "corpus_sha256": hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest(),
        "coordinates": "zero-based, header-inclusive raw[1, end) (1,027 R83 body cells; 1,018 peeled H82 tokens raw[2, end)), strictly 60 weak ties only",
        "n_orbits": {"R83": len(orbs_r83), "H82": len(orbs_h82), "total": len(orbs_r83) + len(orbs_h82)},
        "budget": {
            "scan_restarts": NR_SCAN, "scan_steps": STEPS_SCAN,
            "deep_restarts": NR_DEEP, "deep_steps": STEPS_DEEP,
        },
        "controls": {},
        "scans": {},
        "deep": {},
    }

    # ==================== CONTROLS ====================
    print("=== MANDATORY CALIBRATED CONTROLS (24 x 1.2M = 28.8M evals each) ===", flush=True)
    ctrl_specs = [
        ("R83_TRIG_K41_IC",      "R83", 1, 7, 41, 0.95, 0.25, 1, 0, False, 101),
        ("R83_TRIG_K58_IC",      "R83", 1, 7, 58, 0.95, 0.25, 1, 0, False, 102),
        ("R83_TRIG_FLAT41_MLE",  "R83", 1, 7, 41, 0.70, 0.25, 1, 1, False, 103),
        ("R83_UNCOND_K41_IC",    "R83", 1, 7, 41, 0.95, 1.00, 0, 0, False, 104),
        ("R83_UNCOND_K58_IC",    "R83", 1, 7, 58, 0.95, 1.00, 0, 0, False, 105),
        ("H82_TRIG_K41_IC",      "H82", 3, 1, 41, 0.95, 0.25, 1, 0, False, 106),
        ("H82_TRIG_K58_IC",      "H82", 3, 1, 58, 0.95, 0.25, 1, 0, False, 107),
        ("H82_TRIG_UNIF26_MLE",  "H82", 3, 1, 26, 0.00, 0.25, 1, 1, False, 108),
        ("H82_UNCOND_K41_IC",    "H82", 3, 1, 41, 0.95, 1.00, 0, 0, False, 109),
        ("H82_UNCOND_S0_K41_IC", "H82", 1, 0, 41, 0.95, 1.00, 0, 0, False, 110),
        ("NULL_R83_TRIG_IC",     "R83", 1, 7, 41, 0.95, 0.25, 1, 0, True,  111),
        ("NULL_H82_UNCOND_IC",   "H82", 3, 1, 41, 0.95, 1.00, 0, 0, True,  112),
        ("NULL_H82_TRIG_MLE",    "H82", 3, 1, 26, 0.00, 0.25, 1, 1, True,  113),
    ]
    for name, arch, D_v, S_v, K_v, alpha, dens, tmode, omode, wrong_D, seed in ctrl_specs:
        M = 82 if arch == "H82" else 83
        seqs, offs, tu, tv, d_true, trig_true, ksha = make_planted(arch, D_v, S_v, K_v, alpha, dens, seed)
        Et, btt, kut, sqt, _ = independent_verify(seqs, offs, tu, tv, d_true, trig_true, D_v, S_v, M, omode)
        assert btt == 0, f"True roundtrip failed on {name}: bt={btt}"
        tD = (D_v + 6) % M if wrong_D else D_v
        if tD == 0 or (2 * tD) % M == 0:
            tD = (tD + 1) % M
        t0 = time.time()
        Es, bts, kus, sqs, ds, ts = batch_sa(seqs, offs, tu, tv, tD, S_v, M, tmode, omode, NR_SCAN, STEPS_SCAN, seed * 7919, NLOGN)
        dt = time.time() - t0
        sm = summarize(seqs, offs, tu, tv, tD, S_v, M, omode, Es, bts, kus, sqs, ds, ts)
        sm.update({
            "arch": arch, "true_D": D_v, "test_D": tD, "S": S_v, "K_true": K_v, "alpha": alpha,
            "dens": dens, "trig_mode": tmode, "obj": "IC" if omode == 0 else "MLE",
            "true_E": round(float(Et), 3), "true_sq": int(sqt), "key_sha256": ksha, "elapsed_s": round(dt, 2),
        })
        out["controls"][name] = sm
        print(f"  {name:22s}: true_E={Et:8.1f} | best_E={sm['best_E']:8.1f} bt={sm['bt']:2d} K={sm['K']:2d} sq={sm['sq']:6d} bt0={sm['bt0_hits']:2d}/24 [{dt:.2f}s]", flush=True)

    # ==================== 4 COMPLETE TARGET ORBIT SCANS ====================
    suites = [
        ("R83_TRIG",   "R83", orbs_r83, R83_CT,   R83_OFFS, R83_TU, R83_TV, 83, 1),
        ("R83_UNCOND", "R83", orbs_r83, R83_CT,   R83_OFFS, R83_TU, R83_TV, 83, 0),
        ("H82_TRIG",   "H82", orbs_h82, H82_SEQS, H82_OFFS, H82_TU, H82_TV, 82, 1),
        ("H82_UNCOND", "H82", orbs_h82, H82_SEQS, H82_OFFS, H82_TU, H82_TV, 82, 0),
    ]
    total_target_evals = 0
    for s_idx, (sname, arch, orbs, seqs, offs, tu, tv, M, tmode) in enumerate(suites):
        print(f"\n=== TARGET IC SCAN: {sname} ({len(orbs)} canonical orbits, 24 x 1.2M = 28.8M/orbit) ===", flush=True)
        rows = []
        for idx, (D_v, S_v, sz) in enumerate(orbs):
            t0 = time.time()
            Es, bts, kus, sqs, ds, ts = batch_sa(seqs, offs, tu, tv, D_v, S_v, M, tmode, 0, NR_SCAN, STEPS_SCAN, 100000 + s_idx * 500000 + idx * 10007, NLOGN)
            dt = time.time() - t0
            total_target_evals += NR_SCAN * STEPS_SCAN
            sm = summarize(seqs, offs, tu, tv, D_v, S_v, M, 0, Es, bts, kus, sqs, ds, ts)
            sm.update({"orbit_idx": idx, "D": D_v, "S": S_v, "orbit_size": sz, "elapsed_s": round(dt, 2)})
            rows.append(sm)
            if (idx + 1) % 14 == 0 or idx == len(orbs) - 1 or sm["best_E"] < -1100.0 or sm["bt0_hits"] > 0:
                print(f"  [{idx+1:2d}/{len(orbs):2d}] D={D_v:2d} S={S_v:2d}: E={sm['best_E']:8.2f} med={sm['med_E']:8.2f} bt={sm['bt']:2d} min_bt={sm['min_bt']:2d} K={sm['K']:2d} sq={sm['sq']:5d} bt0={sm['bt0_hits']}/24 [{dt:.2f}s]", flush=True)
        out["scans"][sname] = rows

        # Deep pass on top 3 orbits under BOTH IC and Entropy-MLE (48 x 3M = 144M each)
        top3 = sorted(rows, key=lambda x: x["best_E"])[:3]
        out["deep"][sname] = {"IC": [], "MLE": []}
        for rank, row in enumerate(top3):
            D_v, S_v = row["D"], row["S"]
            for omode, oname in [(0, "IC"), (1, "MLE")]:
                t0 = time.time()
                Es, bts, kus, sqs, ds, ts = batch_sa(seqs, offs, tu, tv, D_v, S_v, M, tmode, omode, NR_DEEP, STEPS_DEEP, 9000000 + s_idx * 1000000 + rank * 50021 + omode * 7777, NLOGN)
                dt = time.time() - t0
                total_target_evals += NR_DEEP * STEPS_DEEP
                sm = summarize(seqs, offs, tu, tv, D_v, S_v, M, omode, Es, bts, kus, sqs, ds, ts)
                sm.update({"rank": rank + 1, "D": D_v, "S": S_v, "obj": oname, "elapsed_s": round(dt, 2)})
                out["deep"][sname][oname].append(sm)
                print(f"  DEEP {sname} #{rank+1} ({oname:3s}) D={D_v:2d} S={S_v:2d}: E={sm['best_E']:8.2f} bt={sm['bt']:2d} min_bt={sm['min_bt']:2d} K={sm['K']:2d} sq={sm['sq']:5d} bt0={sm['bt0_hits']}/48 [{dt:.2f}s]", flush=True)

    summary = {"total_target_evals": total_target_evals, "elapsed_total_s": round(time.time() - t_all, 2)}
    for sname in [s[0] for s in suites]:
        rows = out["scans"][sname]
        summary[sname] = {
            "scan_min_E": min(r["best_E"] for r in rows),
            "scan_med_E": round(float(np.median([r["best_E"] for r in rows])), 3),
            "scan_bt0_hits": sum(r["bt0_hits"] for r in rows),
            "scan_min_bt": min(r["min_bt"] for r in rows),
            "deep_IC_best_E": min(r["best_E"] for r in out["deep"][sname]["IC"]),
            "deep_MLE_best_E": min(r["best_E"] for r in out["deep"][sname]["MLE"]),
            "deep_bt0_hits": sum(r["bt0_hits"] for r in out["deep"][sname]["IC"]) + sum(r["bt0_hits"] for r in out["deep"][sname]["MLE"]),
        }
    out["summary"] = summary

    out_path = EXP_DIR / "sym_neighbor_swap_sa_scan.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE in {summary['elapsed_total_s']:.2f}s | Target evals: {total_target_evals:,} | Saved {out_path.name}", flush=True)


if __name__ == "__main__":
    main()
