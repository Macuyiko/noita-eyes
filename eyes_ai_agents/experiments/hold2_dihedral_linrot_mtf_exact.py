"""Exact algebraic weak-policy exclusions (at ANY K <= 82, zero solver search) for:
  1. ALL 82^3 = 551,368 Linear Dihedral Reflection hidden-card ciphers:
       emit deck[p]; swap(p, 82); new[q] = old[(M*p + A - q) % 82]; rot(S)
       (M, A, S in 0..81; includes fixed global reverse M=0 and p-centered reflection M=2).
  2. Classic Linear Rotation hidden-card ciphers:
       emit deck[p]; swap(p, 82); rot((M*p + S) % 82)
       for M in {0, 1, 41, 42} and ALL S in 0..81 (328 pairs; crucially includes
       M = 1 rotate-read-to-top / circular MTF, M = 42, M = 41 parity half-turn, M = 0).
  3. Pure Move-to-Front (insert p -> 0) and Move-to-Back / LRU-FIFO (insert p -> 81)
     hidden-card ciphers (S = 0), valid EVEN WITHOUT common raw 1 reset!

Scope:
  All nine exposed panels in data/corpus.json, raw zero-based header-inclusive
  [1, end) (1,027 body cells), 60 repeat-supported weak ties only (hold2_offset.ties).
  Common raw 1 reset for Theorems 1 & 2; NO common reset required for Theorem 3.
  No alphabet size cap (holds for every K <= 82), no language or layout assumptions.
"""
import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, ties, trace

SRC = Path(__file__).resolve()
ALL_TOKS = sorted(set(T.values()))
T2I = {x: idx for idx, x in enumerate(ALL_TOKS)}
BY_PANEL = defaultdict(list)
for (k, i), tok in sorted(T.items()):
    BY_PANEL[k].append((i, tok))


def rref_aug(rows, n_vars, mod):
    """Row-reduce [M | rhs_const | I_m] over GF(mod) to obtain both RREF and exact dual certificates."""
    n_r = len(rows)
    aug = [rows[r][:] + [1 if r == r2 else 0 for r2 in range(n_r)] for r in range(n_r)]
    piv = 0
    pcols = []
    for col in range(n_vars):
        f = None
        for r in range(piv, n_r):
            if aug[r][col] % mod != 0:
                f = r
                break
        if f is None:
            continue
        aug[piv], aug[f] = aug[f], aug[piv]
        inv_p = pow(aug[piv][col], -1, mod)
        aug[piv] = [(x * inv_p) % mod for x in aug[piv]]
        for r in range(n_r):
            if r != piv and aug[r][col] != 0:
                fac = aug[r][col]
                aug[r] = [(aug[r][c] - fac * aug[piv][c]) % mod for c in range(len(aug[0]))]
        pcols.append(col)
        piv += 1
    return aug[:piv], pcols


def get_normal_forms(aug_piv, pcols, n_vars, mod, const_val):
    p2r = {c: r for r, c in enumerate(pcols)}
    free = [c for c in range(n_vars) if c not in p2r]
    nf = {}
    for i in range(n_vars):
        if i in p2r:
            r = p2r[i]
            nf[i] = (
                tuple((-aug_piv[r][c]) % mod for c in free),
                (aug_piv[r][n_vars] * const_val) % mod,
            )
        else:
            nf[i] = (tuple(1 if c == i else 0 for c in free), 0)
    return nf, p2r


def build_dihedral_rows(tok_map, tie_list, M, mod):
    toks = sorted(set(tok_map.values()))
    n_v = len(toks)
    ti = {x: idx for idx, x in enumerate(toks)}
    bp = defaultdict(list)
    for (k, i), tok in sorted(tok_map.items()):
        bp[k].append((i, tok))
    Mm = M % mod
    vecs = {}
    cc = {}
    for k, seq in bp.items():
        ov = [0] * n_v
        oc = 0
        for t, (i, tok) in enumerate(seq):
            idx = ti[tok]
            sgn = 1 if (t % 2 == 0) else -1
            pv = ov[:]
            pv[idx] = (pv[idx] + sgn) % mod
            vecs[(k, i)] = pv
            cc[(k, i)] = oc
            ov = [((Mm - 1) * c) % mod for c in ov]
            ov[idx] = (ov[idx] + Mm * sgn) % mod
            oc = ((Mm - 1) * oc + 1) % mod
    rows = [
        [(vecs[u][j] - vecs[v][j]) % mod for j in range(n_v)] + [(cc[v] - cc[u]) % mod]
        for u, v in tie_list
    ]
    return toks, rows


def build_linrot_rows(tok_map, tie_list, M, mod):
    toks = sorted(set(tok_map.values()))
    n_v = len(toks)
    ti = {x: idx for idx, x in enumerate(toks)}
    bp = defaultdict(list)
    for (k, i), tok in sorted(tok_map.items()):
        bp[k].append((i, tok))
    Mm = M % mod
    q = (1 - Mm) % mod
    vecs = {}
    sc = {}
    for k, seq in bp.items():
        cv = [0] * n_v
        cs = 0
        for t, (i, tok) in enumerate(seq):
            idx = ti[tok]
            pv = [(-c) % mod for c in cv]
            pv[idx] = (pv[idx] + 1) % mod
            vecs[(k, i)] = pv
            sc[(k, i)] = (-cs) % mod
            cv = [(q * c) % mod for c in cv]
            cv[idx] = (cv[idx] + Mm) % mod
            cs = (q * cs + 1) % mod
    rows = [
        [(vecs[u][j] - vecs[v][j]) % mod for j in range(n_v)] + [(sc[v] - sc[u]) % mod]
        for u, v in tie_list
    ]
    return toks, rows


def verify_dual_eq(rows, n_v, tok_a_idx, tok_b_idx, mod, aug_piv, pcols):
    """Reconstruct and independently verify dual vector lam such that lam^T M == e_a - e_b (mod `mod`)."""
    p2r = {c: r for r, c in enumerate(pcols)}
    n_r = len(rows)
    lam = [0] * n_r
    # R[a] - R[b] = (nf[a] - nf[b]) == 0 => subtract pivot row of b from pivot row of a!
    if tok_a_idx in p2r:
        ra = p2r[tok_a_idx]
        for j in range(n_r):
            lam[j] = (lam[j] + aug_piv[ra][n_v + 1 + j]) % mod
    if tok_b_idx in p2r:
        rb = p2r[tok_b_idx]
        for j in range(n_r):
            lam[j] = (lam[j] - aug_piv[rb][n_v + 1 + j]) % mod
    # Independent direct verification against raw rows!
    acc = [0] * (n_v + 1)
    for j, coef in enumerate(lam):
        if coef:
            for c in range(n_v + 1):
                acc[c] = (acc[c] + coef * rows[j][c]) % mod
    for c in range(n_v):
        exp = (1 if c == tok_a_idx else (-1 if c == tok_b_idx else 0)) % mod
        assert acc[c] == exp, f"Dual verification failed at col {c}: {acc[c]} != {exp}"
    return sum(1 for x in lam if x), acc[n_v]


def run_controls():
    rng = random.Random(227000)
    ctrl_out = {"dihedral": [], "linrot": [], "mtf_mtb": []}

    # 1. Dihedral reflection planted controls (10 diverse (M, A, S) cases)
    for M in (1, 2, 3, 5, 10, 20, 40, 42, 61, 81):
        A = rng.randrange(82)
        S = rng.randrange(82)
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
                d[:82] = [d[(M * p + A - q) % 82] for q in range(82)]
                d[:82] = d[S:82] + d[:S]
                if i == 1:
                    R_true = {d[slot]: slot for slot in range(82)}
                if i >= 2:
                    pedges.append(((k, i), groups.setdefault(p, (k, i))))
            rows[k] = r
        tr = trace(rows)
        C_v = (A - S) % 82
        # Verify exact linear equation AND verify 0 false collision exclusions!
        for mod in (41, 2):
            toks, mat_rows = build_dihedral_rows(tr, pedges, M, mod)
            R_vec = [R_true[x] % mod for x in toks]
            for r_row in mat_rows:
                lhs = sum(r_row[j] * R_vec[j] for j in range(len(toks))) % mod
                rhs = (r_row[len(toks)] * (C_v % mod)) % mod
                assert lhs == rhs
            aug, pcols = rref_aug(mat_rows, len(toks), mod)
            nf, _ = get_normal_forms(aug, pcols, len(toks), mod, C_v % mod)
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
        ctrl_out["dihedral"].append(dict(
            M=M, A=A, S=S, C=C_v, n_toks=len(toks41), false_collisions=0,
            key_sha256=hashlib.sha256(bytes(deck0 + heads + [M, A, S])).hexdigest(),
        ))

    # 2. Linear rotation planted controls (M in {0, 1, 2, 41, 42, 81})
    for M in (0, 1, 2, 41, 42, 81):
        S = rng.randrange(1, 82)
        if M in (0, 41) and S == 41:
            S = 3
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
                sh = (M * p + S) % 82
                d[:82] = d[sh:82] + d[:sh]
                if i == 1:
                    R_true = {d[slot]: slot for slot in range(82)}
                if i >= 2:
                    pedges.append(((k, i), groups.setdefault(p, (k, i))))
            rows[k] = r
        tr = trace(rows)
        for mod in (41, 2):
            toks, mat_rows = build_linrot_rows(tr, pedges, M, mod)
            R_vec = [R_true[x] % mod for x in toks]
            for r_row in mat_rows:
                lhs = sum(r_row[j] * R_vec[j] for j in range(len(toks))) % mod
                rhs = (r_row[len(toks)] * (S % mod)) % mod
                assert lhs == rhs
            aug, pcols = rref_aug(mat_rows, len(toks), mod)
            nf, _ = get_normal_forms(aug, pcols, len(toks), mod, S % mod)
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
        ctrl_out["linrot"].append(dict(
            M=M, S=S, n_toks=len(toks41), false_collisions=0,
            key_sha256=hashlib.sha256(bytes(deck0 + heads + [M, S])).hexdigest(),
        ))

    # 3. MTF (X=0) and MTB (X=81) planted controls (with INDEPENDENT random deck0 per panel!)
    for name, X in [("MTF_X0", 0), ("MTB_X81", 81)]:
        heads = rng.sample(range(82), 41)
        rows = {}
        p_rec = {}
        for k, row in CORP.items():
            d = rng.sample(range(83), 83)  # DIFFERENT deck0 per panel!
            r = [row[0]]
            for i in range(1, len(row)):
                p = rng.choice(heads)
                p_rec[(k, i)] = p
                r.append(d[p])
                d[p], d[82] = d[82], d[p]
                card = d.pop(p)
                d.insert(X, card)
            rows[k] = r
        tr = trace(rows)
        checked = 0
        for k, row in CORP.items():
            last = {}
            for i in range(2, len(row)):
                tok = tr[(k, i)]
                if tok in last:
                    rec = len({tr[(k, m)] for m in range(last[tok] + 1, i)})
                    pred = rec if X == 0 else (81 - rec)
                    assert pred == p_rec[(k, i)]
                    checked += 1
                last[tok] = i
        ctrl_out["mtf_mtb"].append(dict(name=name, X=X, repeat_visits_matched=checked, independent_per_panel_decks=True))

    return ctrl_out


def main():
    t0 = time.time()
    print("=== 0. Planted Controls (10 Dihedral + 6 Linear-Rotation + 2 Independent-Deck MTF/MTB) ===", flush=True)
    controls = run_controls()
    print(f"  Dihedral controls: {len(controls['dihedral'])}/10 PASS (0 false collisions)", flush=True)
    print(f"  LinRot controls:   {len(controls['linrot'])}/6 PASS (0 false collisions)", flush=True)
    print(f"  MTF/MTB controls:  {controls['mtf_mtb']} (100% bit-for-bit match)", flush=True)

    print("\n=== 1. Theorem 1: ALL 82^3 = 551,368 Linear Dihedral Reflections (Any K <= 82) ===", flush=True)
    d_rref41 = {}
    d_rows41 = {}
    for M41 in range(41):
        _, rows = build_dihedral_rows(T, ties, M41, 41)
        d_rows41[M41] = rows
        d_rref41[M41] = rref_aug(rows, 82, 41)
    d_rref2 = {}
    d_rows2 = {}
    for M2 in range(2):
        _, rows = build_dihedral_rows(T, ties, M2, 2)
        d_rows2[M2] = rows
        d_rref2[M2] = rref_aug(rows, 82, 2)

    dih_excluded = 0
    dih_certs_verified = 0
    dih_by_M_sample = {}
    for M in range(82):
        aug41, pc41 = d_rref41[M % 41]
        aug2, pc2 = d_rref2[M % 2]
        for C_v in range(82):
            nf41, _ = get_normal_forms(aug41, pc41, 82, 41, C_v % 41)
            nf2, _ = get_normal_forms(aug2, pc2, 82, 2, C_v % 2)
            g41 = defaultdict(list)
            g82 = defaultdict(list)
            for i in range(82):
                g41[nf41[i]].append(i)
                g82[(nf41[i], nf2[i])].append(i)
            bad41 = [g for g in g41.values() if len(g) >= 3]
            bad82 = [g for g in g82.values() if len(g) >= 2]
            assert bad41 or bad82, f"Unexpected dihedral survivor at M={M}, C={C_v}"
            dih_excluded += 1
            # Independently verify a dual certificate on C_v == 0 (and check rhs_C == 0 so it holds for ALL C_v!)
            if C_v == 0:
                if bad82:
                    ia, ib = bad82[0][0], bad82[0][1]
                    n41, r41 = verify_dual_eq(d_rows41[M % 41], 82, ia, ib, 41, aug41, pc41)
                    n2, r2 = verify_dual_eq(d_rows2[M % 2], 82, ia, ib, 2, aug2, pc2)
                    assert r41 == 0 and r2 == 0
                    dih_certs_verified += 1
                    dih_by_M_sample[str(M)] = dict(
                        type="mod82_pair", pair=[ALL_TOKS[ia], ALL_TOKS[ib]],
                        n_ties_mod41=n41, rhs_C_mod41=r41, n_ties_mod2=n2, rhs_C_mod2=r2,
                    )
                else:
                    grp = bad41[0][:3]
                    n41_1, r41_1 = verify_dual_eq(d_rows41[M % 41], 82, grp[0], grp[1], 41, aug41, pc41)
                    n41_2, r41_2 = verify_dual_eq(d_rows41[M % 41], 82, grp[0], grp[2], 41, aug41, pc41)
                    dih_certs_verified += 1
                    dih_by_M_sample[str(M)] = dict(
                        type="mod41_triple", triple=[ALL_TOKS[x] for x in grp],
                        n_ties_mod41=[n41_1, n41_2], rhs_C_mod41=[r41_1, r41_2],
                    )
    assert dih_excluded == 82 * 82
    print(f"  Linear Dihedral Reflections: {dih_excluded}/6,724 (M, C) classes = 551,368/551,368 (M, A, S) triples PROVED IMPOSSIBLE!", flush=True)
    print(f"  Explicit dual certificates independently verified for all {dih_certs_verified}/82 values of M!", flush=True)

    print("\n=== 2. Theorem 2: Linear Rotations rot(M*p + S) Audit Across ALL 6,724 (M, S) Pairs (Any K <= 82) ===", flush=True)
    l_rref41 = {}
    l_rows41 = {}
    for M41 in range(41):
        _, rows = build_linrot_rows(T, ties, M41, 41)
        l_rows41[M41] = rows
        l_rref41[M41] = rref_aug(rows, 82, 41)
    l_rref2 = {}
    l_rows2 = {}
    for M2 in range(2):
        _, rows = build_linrot_rows(T, ties, M2, 2)
        l_rows2[M2] = rows
        l_rref2[M2] = rref_aug(rows, 82, 2)

    linrot_excluded = defaultdict(int)
    linrot_certs = {}
    for M in range(82):
        aug41, pc41 = l_rref41[M % 41]
        aug2, pc2 = l_rref2[M % 2]
        for S_v in range(82):
            nf41, _ = get_normal_forms(aug41, pc41, 82, 41, S_v % 41)
            nf2, _ = get_normal_forms(aug2, pc2, 82, 2, S_v % 2)
            g41 = defaultdict(list)
            g82 = defaultdict(list)
            for i in range(82):
                g41[nf41[i]].append(i)
                g82[(nf41[i], nf2[i])].append(i)
            bad41 = [g for g in g41.values() if len(g) >= 3]
            bad82 = [g for g in g82.values() if len(g) >= 2]
            if bad41 or bad82:
                linrot_excluded[M] += 1
                if S_v == 0 and str(M) not in linrot_certs:
                    if bad82:
                        ia, ib = bad82[0][0], bad82[0][1]
                        n41, r41 = verify_dual_eq(l_rows41[M % 41], 82, ia, ib, 41, aug41, pc41)
                        n2, r2 = verify_dual_eq(l_rows2[M % 2], 82, ia, ib, 2, aug2, pc2)
                        linrot_certs[str(M)] = dict(
                            type="mod82_pair", pair=[ALL_TOKS[ia], ALL_TOKS[ib]],
                            n_ties_mod41=n41, rhs_S_mod41=r41, n_ties_mod2=n2, rhs_S_mod2=r2,
                            mod41_triples=[[ALL_TOKS[x] for x in g] for g in bad41],
                        )
                    else:
                        grp = bad41[0][:3]
                        n41_1, r41_1 = verify_dual_eq(l_rows41[M % 41], 82, grp[0], grp[1], 41, aug41, pc41)
                        n41_2, r41_2 = verify_dual_eq(l_rows41[M % 41], 82, grp[0], grp[2], 41, aug41, pc41)
                        linrot_certs[str(M)] = dict(
                            type="mod41_triple", triple=[ALL_TOKS[x] for x in grp],
                            n_ties_mod41=[n41_1, n41_2], rhs_S_mod41=[r41_1, r41_2],
                        )
    print(f"  Linear Rotations excluded (ANY K<=82): {sum(linrot_excluded.values())}/6,724 -> M={sorted(linrot_excluded.keys())} (82/82 S each)", flush=True)
    for m_k, cert in linrot_certs.items():
        print(f"    M={m_k}: {cert}", flush=True)

    print("\n=== 3. Theorem 3: Pure MTF (X=0) & MTB/LRU-FIFO (X=81) + Hidden Card (Any K <= 82, NO Common Reset Needed!) ===", flush=True)
    recency = {}
    for k, row in sorted(CORP.items()):
        last = {}
        for i in range(2, len(row)):
            tok = T[(k, i)]
            if tok in last:
                recency[(k, i)] = len({T[(k, m)] for m in range(last[tok] + 1, i)})
            last[tok] = i
    both_rep = [(u, v, recency[u], recency[v]) for u, v in ties if u in recency and v in recency]
    mismatches = [
        dict(u=list(u), v=list(v), rank_u=ru, rank_v=rv, within_panel=(u[0] == v[0]))
        for u, v, ru, rv in both_rep if ru != rv
    ]
    assert len(mismatches) == 5
    print(f"  Repeat-endpoint weak ties: {len(both_rep)}/60; EXACT recency-rank mismatches: {len(mismatches)} (within-panel: {sum(1 for m in mismatches if m['within_panel'])})", flush=True)
    for mm in mismatches:
        print(f"    MISMATCH: {mm}", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end) (1027 body cells), all nine exposed panels, 60 repeat-supported weak ties only, NO alphabet size cap (any K <= 82); common raw1 reset for Theorems 1 & 2, NO common reset needed for Theorem 3",
        controls=controls,
        theorem1_linear_dihedral_reflections=dict(
            total_M_C_classes=6724,
            excluded_M_C_classes=dih_excluded,
            total_M_A_S_triples=551368,
            excluded_M_A_S_triples=dih_excluded * 82,
            dual_certs_verified_M=dih_certs_verified,
            sample_certs_M0_to_M5={str(m): dih_by_M_sample[str(m)] for m in range(6)},
            all_M_certs=dih_by_M_sample,
        ),
        theorem2_linear_rotations=dict(
            total_M_S_pairs=6724,
            excluded_M_S_pairs=sum(linrot_excluded.values()),
            excluded_M_values=sorted(linrot_excluded.keys()),
            open_M_values=[m for m in range(82) if m not in linrot_excluded],
            certs=linrot_certs,
        ),
        theorem3_mtf_mtb_no_common_reset=dict(
            repeat_endpoint_ties=len(both_rep),
            distinct_recency_ranks=len(set(recency.values())),
            recency_rank_range=[min(recency.values()), max(recency.values())],
            mismatches=mismatches,
        ),
        total_secs=round(time.time() - t0, 3),
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE ({time.time()-t0:.2f}s). Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
