"""Exact algebraic weak-policy exclusions (at ANY K <= 82, zero solver search) for:
  1. ALL 82! = 4.75e122 input-independent fixed shuffles pi in S_82 behind a hidden card:
       emit c = deck[p]; swap(p, 82); deck[:82] = [deck[pi[q]] for q in range(82)]
       (covers every fixed rotation, Faro in/out-shuffle, reversal, and multi-cycle permutation).
  2. Complete exact classification of ALL 40 * 82 * 82 = 268,960 affine linear-feedback
     hidden-card ciphers in AGL(1, 82):
       emit c = deck[p]; swap(p, 82); slot x -> (A*x + M*p + C) % 82
       (A in Z_82* [40 units], M in 0..81, C in 0..81).

Key exact discoveries:
  - Theorem 1 (S_82 fixed shuffle): T[E4, 68] == T[E4, 90] == 25 while weak-tied
    W4 partners have T[W4, 71] == 63 != 8 == T[W4, 93] at identical time offset +3,
    forcing R[63] == pi^3(R[25]) == R[8], impossible for EVERY pi in S_82 and ANY K <= 82.
  - Theorem 2 (AGL(1, 82) linear feedback): Across all 268,960 (A, M, C) triples,
    exact GF(41) x GF(2) RREF formally excludes 107,256 / 268,960 (39.88%) at ANY K <= 82:
      * 100% (6,724/6,724 each) for ALL 15 units A whose mod-41 multiplicative order
        is an EVEN divisor of 20 (ord_41(A) in {2, 4, 10, 20}, i.e., A%41 in
        {2, 4, 5, 8, 9, 20, 21, 23, 25, 31, 32, 33, 36, 39, 40}, including doubling A=2
        and dihedral reflection A=40=-1).
      * 328/6,724 each for A%41 in {1, 17, 26}, and 246/6,724 each for all 22
        remaining units (always excluding M = 0, M = 41, and the telescoping slope
        M = -A mod 41 where A + M = 0 mod 41).
      * Remaining 161,704 (A, M, C) triples have 0 forced R[x] == R[y] linear collisions
        under the 60 weak ties alone and are explicitly kept open.
"""
import hashlib
import json
import math
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, ties, trace
from hold2_dihedral_linrot_mtf_exact import get_normal_forms, rref_aug, verify_dual_eq

SRC = Path(__file__).resolve()
ALL_TOKS = sorted(set(T.values()))
T2I = {x: idx for idx, x in enumerate(ALL_TOKS)}
BY_PANEL = defaultdict(list)
for (k, i), tok in sorted(T.items()):
    BY_PANEL[k].append((i, tok))


def mult_order(a, mod):
    cur = a % mod
    for k in range(1, mod):
        if cur == 1:
            return k
        cur = (cur * a) % mod
    return 0


def build_agl_rows(tok_map, tie_list, A, M, mod):
    toks = sorted(set(tok_map.values()))
    n_v = len(toks)
    ti = {x: idx for idx, x in enumerate(toks)}
    bp = defaultdict(list)
    for (k, i), tok in sorted(tok_map.items()):
        bp[k].append((i, tok))
    Am = A % mod
    Mm = M % mod
    fac = (Am + Mm) % mod
    vecs = {}
    cc = {}
    for k, seq in bp.items():
        ov = [0] * n_v
        oc = 0
        Ap = 1
        for t, (i, tok) in enumerate(seq):
            idx = ti[tok]
            pv = ov[:]
            pv[idx] = (pv[idx] + Ap) % mod
            vecs[(k, i)] = pv
            cc[(k, i)] = oc
            ov = [(fac * c) % mod for c in ov]
            ov[idx] = (ov[idx] + Mm * Ap) % mod
            oc = (fac * oc + 1) % mod
            Ap = (Ap * Am) % mod
    rows = [
        [(vecs[u][j] - vecs[v][j]) % mod for j in range(n_v)] + [(cc[v] - cc[u]) % mod]
        for u, v in tie_list
    ]
    return toks, rows


def run_controls():
    rng = random.Random(227100)
    ctrl_s82 = []
    ctrl_agl = []

    # 1. Fixed S_82 shuffle control (random multi-cycle pi in S_82 + Faro out-shuffle)
    faro_out = [0] + [(2 * q) % 81 for q in range(1, 81)] + [81]
    rand_pi = rng.sample(range(82), 82)
    for name, pi in [("FARO_OUT", faro_out), ("RAND_S82", rand_pi)]:
        deck0 = rng.sample(range(83), 83)
        heads = rng.sample(range(82), 45)
        rows = {}
        groups = {}
        pedges = []
        for k, row in CORP.items():
            d = deck0[:]
            r = [row[0]]
            for i in range(1, len(row)):
                p = heads[0] if i == 1 else rng.choice(heads)
                r.append(d[p])
                d[p], d[82] = d[82], d[p]
                d[:82] = [d[pi[q]] for q in range(82)]
                if i >= 2:
                    pedges.append(((k, i), groups.setdefault(p, (k, i))))
            rows[k] = r
        tr = trace(rows)
        # Verify: whenever two ties have equal time diff and equal first-side token, second-side tokens MUST agree!
        by_dt_tok = {}
        conflicts = 0
        for u, v in pedges:
            key = (v[1] - u[1], tr[u])
            if key in by_dt_tok and by_dt_tok[key] != tr[v]:
                conflicts += 1
            by_dt_tok[key] = tr[v]
        assert conflicts == 0
        ctrl_s82.append(dict(name=name, ties_checked=len(pedges), conflicts=conflicts))

    # 2. AGL(1, 82) planted controls across all order classes: A%41 in {1, 2, 3, 4, 9, 17, 20, 40}
    units_by_a41 = {a % 41: a for a in range(1, 82) if math.gcd(a, 82) == 1}
    for A41 in (1, 2, 3, 4, 9, 17, 20, 40):
        A_val = units_by_a41[A41]
        M_val = rng.randrange(1, 82)
        if (A_val + M_val) % 41 == 0:
            M_val = (M_val + 1) % 82
        C_val = rng.randrange(82)
        deck0 = rng.sample(range(83), 83)
        heads = rng.sample(range(82), 50)
        rows = {}
        groups = {}
        pedges = []
        for k, row in CORP.items():
            d = deck0[:]
            r = [row[0]]
            for i in range(1, len(row)):
                p = heads[0] if i == 1 else rng.choice(heads)
                r.append(d[p])
                d[p], d[82] = d[82], d[p]
                # forward map: slot x moves to (A*x + M*p + C) % 82
                nxt = [None] * 82
                for x in range(82):
                    nxt[(A_val * x + M_val * p + C_val) % 82] = d[x]
                d[:82] = nxt
                if i == 1:
                    R_true = {d[slot]: slot for slot in range(82)}
                if i >= 2:
                    pedges.append(((k, i), groups.setdefault(p, (k, i))))
            rows[k] = r
        tr = trace(rows)
        for mod in (41, 2):
            toks, mat_rows = build_agl_rows(tr, pedges, A_val, M_val, mod)
            R_vec = [R_true[x] % mod for x in toks]
            for r_row in mat_rows:
                lhs = sum(r_row[j] * R_vec[j] for j in range(len(toks))) % mod
                rhs = (r_row[len(toks)] * (C_val % mod)) % mod
                assert lhs == rhs
            aug, pcols = rref_aug(mat_rows, len(toks), mod)
            nf, _ = get_normal_forms(aug, pcols, len(toks), mod, C_val % mod)
            if mod == 41:
                nf41, toks41 = nf, toks
            else:
                nf2 = nf
        g41 = defaultdict(list)
        g82 = defaultdict(list)
        for i in range(len(toks41)):
            g41[nf41[i]].append(toks41[i])
            g82[(nf41[i], nf2[i])].append(toks41[i])
        assert not any(len(g) >= 3 for g in g41.values())
        assert not any(len(g) >= 2 for g in g82.values())
        ctrl_agl.append(dict(
            A=A_val, A41=A41, ord41=mult_order(A41, 41), M=M_val, C=C_val,
            n_toks=len(toks41), false_collisions=0,
            key_sha256=hashlib.sha256(bytes(deck0 + heads + [A_val, M_val, C_val])).hexdigest(),
        ))

    return dict(fixed_s82=ctrl_s82, agl82=ctrl_agl)


def main():
    t0 = time.time()
    print("=== 0. Planted Controls (2 Fixed S_82 + 8 AGL(1,82) Across All Order Classes) ===", flush=True)
    controls = run_controls()
    print(f"  Fixed S_82 controls: {controls['fixed_s82']}", flush=True)
    print(f"  AGL(1, 82) controls: {len(controls['agl82'])}/8 PASS (0 false collisions)", flush=True)

    print("\n=== 1. Theorem 1: Universal Fixed Shuffle pi in S_82 (82! = 4.75e122) ===", flush=True)
    e1 = (("E4", 68), ("W4", 71))
    e2 = (("E4", 90), ("W4", 93))
    assert e1 in ties and e2 in ties
    assert T[e1[0]] == T[e2[0]] == 25
    assert T[e1[1]] == 63 and T[e2[1]] == 8 and T[e1[1]] != T[e2[1]]
    print(f"  T[E4,68]==T[E4,90]==25, T[W4,71]==63 != T[W4,93]==8 (same dt=+3) -> ALL 82! fixed shuffles EXCLUDED!", flush=True)

    print("\n=== 2. Theorem 2: Complete Exact AGL(1, 82) Classification (40*82*82 = 268,960 Ciphers) ===", flush=True)
    units_by_a41 = {a % 41: a for a in range(1, 82) if math.gcd(a, 82) == 1}
    rref2 = {}
    rows2 = {}
    for m2 in (0, 1):
        _, rws = build_agl_rows(T, ties, 1, m2, 2)
        rows2[m2] = rws
        rref2[m2] = rref_aug(rws, 82, 2)
    nf2_cache = {
        (m2, c2): get_normal_forms(rref2[m2][0], rref2[m2][1], 82, 2, c2)[0]
        for m2 in (0, 1) for c2 in (0, 1)
    }

    total_excl = 0
    full_excluded_A41 = []
    per_A = []
    dual_certs_verified = 0

    for A41 in range(1, 41):
        A_unit = units_by_a41[A41]
        ord41 = mult_order(A41, 41)
        excl_this_A = 0
        excl_M_counts = defaultdict(int)
        sample_cert = None

        for M41 in range(41):
            _, rws41 = build_agl_rows(T, ties, A41, M41, 41)
            aug41, pc41 = rref_aug(rws41, 82, 41)
            p2r = {c: r for r, c in enumerate(pc41)}
            free = [c for c in range(82) if c not in p2r]
            c41_base = {}
            for i in range(82):
                if i in p2r:
                    r = p2r[i]
                    c41_base[i] = (tuple((-aug41[r][c]) % 41 for c in free), aug41[r][82])
                else:
                    c41_base[i] = (tuple(1 if c == i else 0 for c in free), 0)
            by_c = defaultdict(list)
            for i in range(82):
                by_c[c41_base[i][0]].append(i)
            if not any(len(v) >= 2 for v in by_c.values()):
                continue

            for M2 in (0, 1):
                M_full = M41 if (M41 & 1) == M2 else (M41 + 41)
                for C41 in range(41):
                    g41 = defaultdict(list)
                    for i in range(82):
                        g41[(c41_base[i][0], (c41_base[i][1] * C41) % 41)].append(i)
                    bad41 = [g for g in g41.values() if len(g) >= 3]
                    if bad41:
                        excl_this_A += 2
                        excl_M_counts[M_full] += 2
                        if sample_cert is None and M41 != 0 and C41 == 0:
                            grp = bad41[0][:3]
                            n1, rc1 = verify_dual_eq(rws41, 82, grp[0], grp[1], 41, aug41, pc41)
                            n2, rc2 = verify_dual_eq(rws41, 82, grp[0], grp[2], 41, aug41, pc41)
                            dual_certs_verified += 1
                            sample_cert = dict(
                                M=M_full, type="mod41_triple", triple=[ALL_TOKS[x] for x in grp],
                                n_ties_mod41=[n1, n2], rhs_C_mod41=[rc1, rc2],
                            )
                        continue
                    pairs41 = [g for g in g41.values() if len(g) == 2]
                    if not pairs41:
                        continue
                    for C2 in (0, 1):
                        nf2 = nf2_cache[(M2, C2)]
                        hit = next((g for g in pairs41 if nf2[g[0]] == nf2[g[1]]), None)
                        if hit is not None:
                            excl_this_A += 1
                            excl_M_counts[M_full] += 1
                            if sample_cert is None and M41 != 0 and C41 == 0 and C2 == 0:
                                ia, ib = hit[0], hit[1]
                                n41, rc41 = verify_dual_eq(rws41, 82, ia, ib, 41, aug41, pc41)
                                n2, rc2 = verify_dual_eq(rows2[M2], 82, ia, ib, 2, rref2[M2][0], rref2[M2][1])
                                dual_certs_verified += 1
                                sample_cert = dict(
                                    M=M_full, type="mod82_pair", pair=[ALL_TOKS[ia], ALL_TOKS[ib]],
                                    n_ties_mod41=n41, rhs_C_mod41=rc41, n_ties_mod2=n2, rhs_C_mod2=rc2,
                                )

        total_excl += excl_this_A
        if excl_this_A == 6724:
            full_excluded_A41.append(A41)
        per_A.append(dict(
            A_unit=A_unit, A41=A41, ord41=ord41,
            excluded_M_C=excl_this_A, total_M_C=6724,
            fully_excluded=(excl_this_A == 6724),
            excluded_M_values=sorted(excl_M_counts.keys()) if excl_this_A < 6724 else "ALL_82",
            sample_nonzero_M_cert=sample_cert,
        ))

    expected_even_div20 = [a for a in range(1, 41) if mult_order(a, 41) in (2, 4, 10, 20)]
    assert full_excluded_A41 == expected_even_div20
    print(f"  100%-excluded units (15/40, ALL with ord_41(A) in {{2,4,10,20}}): A%41 = {full_excluded_A41}", flush=True)
    print(f"  GRAND TOTAL AGL(1, 82) EXCLUDED: {total_excl:,d} / {40*82*82:,d} ({100*total_excl/(40*82*82):.2f}%), "
          f"dual certs verified={dual_certs_verified}/40 ({time.time()-t0:.2f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_dihedral_linrot_mtf_exact.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end) (1027 body cells), common raw1 reset, all nine exposed panels, 60 weak ties only, NO alphabet-size cap (any K <= 82)",
        controls=controls,
        theorem1_universal_fixed_s82=dict(
            total_permutations="82! = 4.75e122",
            tie1=[list(e1[0]), list(e1[1]), T[e1[0]], T[e1[1]]],
            tie2=[list(e2[0]), list(e2[1]), T[e2[0]], T[e2[1]]],
            excluded="ALL 82! at any K <= 82",
        ),
        theorem2_agl82_linear_feedback=dict(
            total_triples=40 * 82 * 82,
            excluded_triples=total_excl,
            open_triples=40 * 82 * 82 - total_excl,
            excluded_pct=round(100.0 * total_excl / (40 * 82 * 82), 2),
            fully_excluded_15_units_A41=full_excluded_A41,
            dual_certs_verified=dual_certs_verified,
            per_unit_summary=per_A,
        ),
        total_secs=round(time.time() - t0, 3),
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
