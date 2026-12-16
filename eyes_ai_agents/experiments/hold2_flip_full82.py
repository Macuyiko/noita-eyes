"""Exact full 82-token global alphabet optimum for D=41 moving-offset swap under the 60 weak ties.

Model (N2260/N2261):
  Common reset at raw 1, all nine panels in data/corpus.json, raw zero-based
  header-inclusive [1, end), 60 repeat-supported weak ties only.
  At each read p:
    1. Emit c = deck[p]
    2. Swap deck[p], deck[82]
    3. Swap deck[p], deck[(p + 41) % 82]
    4. Rotate deck[:82] left by S (S != 0, 41; S=0, 41 excluded in N2261)

Unit-scaling symmetry (u in Z_82*, always odd) maps every odd S != 41 to S = 1
and every even S != 0 to S = 2 while fixing D = 41 and preserving all arbitrary
input-position subsets.

Unlike N2261 (which modeled only the single 20-token weak-tie component to get
K >= 56), this script models ALL 82 inner tokens and ALL 8 weak-tie components
simultaneously. The model is both necessary and sufficient for full 1,027-cell
physical encryption replay from a common 83-card initial deck at raw 1.
"""
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

from ortools.sat.python import cp_model as cp

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, ties, trace

SRC = Path(__file__).resolve()


def encrypt_panel(deck0, pt, D_val, S_val):
    d = list(deck0)
    out = []
    for p in pt:
        out.append(d[p])
        d[p], d[82] = d[82], d[p]
        q = (p + D_val) % 82
        d[p], d[q] = d[q], d[p]
        if S_val:
            d[:82] = d[S_val:82] + d[:S_val]
    return out


def verify_full_1027_replay(corp_dict, tie_list, deck0, pt_by_panel, D_val, S_val):
    """Independent raw forward encryption check over all 1,027 body cells raw[1, end)."""
    used_heads = set()
    for k, row in corp_dict.items():
        pt = pt_by_panel[k]
        assert len(pt) == len(row) - 1, f"{k} length mismatch"
        ct = encrypt_panel(deck0, pt, D_val, S_val)
        assert ct == row[1:], f"{k} ciphertext mismatch!"
        used_heads.update(pt)
    for (k1, i1), (k2, i2) in tie_list:
        assert pt_by_panel[k1][i1 - 1] == pt_by_panel[k2][i2 - 1], f"Weak tie failed: {(k1, i1)} vs {(k2, i2)}"
    return len(used_heads)


def solve_full82_D41(tok_map, corp_dict, tie_list, S_val, K_cap=82, tmax=60.0, minimize_K=True, plant_check=None):
    t0 = time.time()
    s_par = S_val & 1
    assert S_val % 41 != 0, "S=0 and S=41 are already excluded by N2261"
    all_toks = sorted(set(tok_map.values()))
    assert len(all_toks) == 82

    # 1. Build all weak-tie components with exact scaled residues mod 41.
    # Let u = S^{-1} mod 41; then r_scaled(x) = u * pos1(x) mod 41 moves by -1 per step.
    adj = defaultdict(list)
    for (k1, i1), (k2, i2) in tie_list:
        x, y = tok_map[(k1, i1)], tok_map[(k2, i2)]
        diff = (i2 - i1) % 41
        adj[x].append((y, diff))
        adj[y].append((x, (-diff) % 41))

    comp_id = {}
    rel_res = {}
    comps = []
    for x in all_toks:
        if x in comp_id:
            continue
        cid = len(comps)
        comp_id[x] = cid
        rel_res[x] = 0
        q = deque([x])
        mem = [x]
        while q:
            a = q.popleft()
            for b, d in adj[a]:
                want = (rel_res[a] + d) % 41
                if b in comp_id:
                    if rel_res[b] != want:
                        return {"status": "RESIDUE_CONFLICT", "secs": round(time.time() - t0, 3)}
                else:
                    comp_id[b] = cid
                    rel_res[b] = want
                    q.append(b)
                    mem.append(b)
        comps.append(mem)

    comps.sort(key=len, reverse=True)
    comp_id = {}
    for cid, mem in enumerate(comps):
        for x in mem:
            comp_id[x] = cid
        if max(Counter(rel_res[x] for x in mem).values()) > 2:
            return {"status": "COMP_MULT3_CONFLICT", "cid": cid, "secs": round(time.time() - t0, 3)}

    by_panel = defaultdict(list)
    for (k, i), x in sorted(tok_map.items()):
        by_panel[k].append((i, x))

    seen_before = {}
    for k, seq in by_panel.items():
        cnt = Counter()
        for i, x in seq:
            seen_before[(k, i)] = cnt.copy()
            cnt[x] += 1

    m = cp.CpModel()
    ind = {(x, r): m.new_bool_var("") for x in all_toks for r in range(41)}
    for x in all_toks:
        m.add_exactly_one([ind[(x, r)] for r in range(41)])
    for r in range(41):
        m.add(sum(ind[(x, r)] for x in all_toks) == 2)

    # Fix rotational symmetry mod 41 (unless verifying a pinned planted key)
    if plant_check is None:
        m.add(ind[(comps[0][0], 0)] == 1)

    for cid, mem in enumerate(comps):
        r0 = mem[0]
        o0 = rel_res[r0]
        for x in mem[1:]:
            d = (rel_res[x] - o0) % 41
            for r in range(41):
                m.add(ind[(x, (r + d) % 41)] == ind[(r0, r)])

    forced_mate = {}
    for cid, mem in enumerate(comps):
        by_rr = defaultdict(list)
        for x in mem:
            by_rr[rel_res[x]].append(x)
        for xs in by_rr.values():
            if len(xs) == 2:
                a, b = sorted(xs)
                forced_mate[a] = b
                forced_mate[b] = a

    mate = {}
    for idx_i, x in enumerate(all_toks):
        for y in all_toks[idx_i + 1 :]:
            if x in forced_mate:
                if forced_mate[x] == y:
                    v = m.new_constant(1)
                    mate[(x, y)] = v
                    mate[(y, x)] = v
                continue
            if y in forced_mate or comp_id[x] == comp_id[y]:
                continue
            v = m.new_bool_var("")
            mate[(x, y)] = v
            mate[(y, x)] = v
            for r in range(41):
                m.add(ind[(x, r)] + ind[(y, r)] - 1 <= v)

    for x in all_toks:
        if x not in forced_mate:
            m.add_exactly_one([mate[(x, y)] for y in all_toks if y != x and (x, y) in mate])

    side = {x: m.new_bool_var("") for x in all_toks}
    for idx_i, x in enumerate(all_toks):
        for y in all_toks[idx_i + 1 :]:
            if (x, y) in mate:
                v = mate[(x, y)]
                if x in forced_mate:
                    m.add(side[x] + side[y] == 1)
                else:
                    m.add(side[x] + side[y] == 1).only_enforce_if(v)

    z_bit = {}
    used_head = {(r, b): m.new_bool_var("") for r in range(41) for b in (0, 1)}
    for u, x in sorted(tok_map.items()):
        k, i = u
        sb = seen_before[u]
        z = m.new_bool_var("")
        z_bit[u] = z
        q_terms = [mate[(x, y)] for y in all_toks if y != x and (x, y) in mate and (sb[y] & 1)]
        q_var = sum(q_terms) if q_terms else 0
        off = (sb[x] + (i - 2) * s_par) & 1
        carry = m.new_int_var(0, 2, "")
        m.add(z + 2 * carry == side[x] + q_var + off)
        for hr in range(41):
            r_tok = (hr + i) % 41
            m.add(used_head[(hr, 0)] >= ind[(x, r_tok)] - z)
            m.add(used_head[(hr, 1)] >= ind[(x, r_tok)] + z - 1)

    for u, v in tie_list:
        m.add(z_bit[u] == z_bit[v])

    if plant_check is not None:
        init_pos1, exp_heads = plant_check
        inv_s = pow(S_val, -1, 41)
        for x in all_toks:
            r_true = (init_pos1[x] * inv_s + 2) % 41
            m.add(ind[(x, r_true)] == 1)
            m.add(side[x] == (init_pos1[x] & 1))
        m.add(sum(used_head.values()) <= len(exp_heads))

    total_heads = sum(used_head.values())
    m.add(total_heads <= K_cap)
    if minimize_K:
        m.minimize(total_heads)

    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 8
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)

    out = dict(
        S=S_val,
        s_par=s_par,
        status=solver.status_name(st),
        lb=float(solver.best_objective_bound),
        branches=int(solver.num_branches),
        secs=round(time.time() - t0, 3),
        nontriv_comp_sizes=[len(c) for c in comps if len(c) > 1],
    )
    if st in (cp.OPTIMAL, cp.FEASIBLE):
        # Reconstruct deck d1 immediately after raw 1 (so d1[82] == sym1, active d1[:82] holds tokens)
        sym1 = next(iter(corp_dict.values()))[1]
        pos1 = {}
        for x in all_toks:
            rx = next(r for r in range(41) if solver.value(ind[(x, r)]))
            sx = int(solver.value(side[x]))
            r41 = ((rx - 2) * S_val) % 41
            pos1[x] = r41 if (r41 % 2 == sx) else (r41 + 41)
        assert len(set(pos1.values())) == 82

        # In hold_class.tokens(row[2:], sym1), initial active token x IS ciphertext symbol x!
        d1 = [None] * 83
        for x, p in pos1.items():
            d1[p] = x
        d1[82] = sym1

        # Simulate raw[2, end) to extract exact p_t for all 1,018 reads
        pt_from2 = {}
        used_from2 = set()
        for k, row in corp_dict.items():
            d = d1[:]
            seq_p = []
            for c_obs in row[2:]:
                p = d[:82].index(c_obs)
                seq_p.append(p)
                used_from2.add(p)
                d[p], d[82] = d[82], d[p]
                q = (p + 41) % 82
                d[p], d[q] = d[q], d[p]
                d[:82] = d[S_val:82] + d[:S_val]
            pt_from2[k] = seq_p

        # Invert step raw 1 using p1 = min(used_from2) so raw 1 adds ZERO extra heads!
        p1 = min(used_from2)
        d0 = d1[:]
        # Inverse of left-rotate by S_val is right-rotate by S_val
        d0[:82] = d0[82 - S_val : 82] + d0[: 82 - S_val]
        q1 = (p1 + 41) % 82
        d0[p1], d0[q1] = d0[q1], d0[p1]
        d0[p1], d0[82] = d0[82], d0[p1]
        assert d0[p1] == sym1

        pt_full = {k: [p1] + seq for k, seq in pt_from2.items()}
        k_replay = verify_full_1027_replay(corp_dict, tie_list, d0, pt_full, 41, S_val)
        assert k_replay == len(used_from2)
        if minimize_K:
            assert k_replay == int(round(solver.objective_value))

        out.update(
            K_opt=k_replay,
            replay_1027_ok=True,
            deck0_sha256=hashlib.sha256(bytes(d0)).hexdigest(),
            deck0=d0,
            raw1_head=p1,
            used_heads=sorted(used_from2),
        )
    return out


def run_planted_control(S_val, K_plant=46):
    rng = random.Random(2262000 + S_val * 100 + K_plant)
    deck0 = rng.sample(range(83), 83)
    heads = sorted(rng.sample(range(82), K_plant))
    rows = {}
    groups = {}
    pedges = []
    init_pos1 = None
    for k, row in CORP.items():
        d = deck0[:]
        r = [row[0]]
        for i in range(1, len(row)):
            p = heads[0] if i == 1 else rng.choice(heads)
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            q = (p + 41) % 82
            d[p], d[q] = d[q], d[p]
            d[:82] = d[S_val:82] + d[:S_val]
            if i == 1:
                init_pos1 = {v: t for t, v in enumerate(d[:82])}
            else:
                pedges.append(((k, i), groups.setdefault(p, (k, i))))
        rows[k] = r
    # Blind recovery (no pinned deck!) + pinned check
    tr = trace(rows)
    res_pinned = solve_full82_D41(tr, rows, pedges, S_val, K_cap=K_plant, tmax=30.0, minimize_K=False, plant_check=(init_pos1, heads))
    res_blind = solve_full82_D41(tr, rows, pedges, S_val, K_cap=K_plant, tmax=30.0, minimize_K=True, plant_check=None)
    assert res_pinned["status"] == "OPTIMAL" and res_pinned["replay_1027_ok"]
    assert res_blind["status"] == "OPTIMAL" and res_blind["replay_1027_ok"] and res_blind["K_opt"] <= K_plant
    return dict(
        S=S_val,
        K_plant=K_plant,
        key_sha256=hashlib.sha256(bytes(deck0 + heads + [S_val])).hexdigest(),
        pinned_secs=res_pinned["secs"],
        blind_K=res_blind["K_opt"],
        blind_secs=res_blind["secs"],
    )


def main():
    print("=== Planted Physical Replay Controls (pinned + blind recovery) ===", flush=True)
    controls = [run_planted_control(s, K_plant=46) for s in (1, 2, 27, 54)]
    for ct in controls:
        print("  CTRL:", ct, flush=True)

    print("\n=== Target Full 82-Token Exact Optimum for D=41 (all 60 weak ties) ===", flush=True)
    res_odd = solve_full82_D41(T, CORP, ties, S_val=1, K_cap=82, tmax=120.0, minimize_K=True)
    print("  S_odd  (canonical S=1):", {k: v for k, v in res_odd.items() if k not in ("deck0", "used_heads")}, flush=True)
    res_even = solve_full82_D41(T, CORP, ties, S_val=2, K_cap=82, tmax=120.0, minimize_K=True)
    print("  S_even (canonical S=2):", {k: v for k, v in res_even.items() if k not in ("deck0", "used_heads")}, flush=True)

    assert res_odd["status"] == "OPTIMAL" and res_odd["replay_1027_ok"]
    assert res_even["status"] == "OPTIMAL" and res_even["replay_1027_ok"]

    # Also cross-check concrete non-canonical strides S=27 (odd) and S=54 (even) directly!
    res_27 = solve_full82_D41(T, CORP, ties, S_val=27, K_cap=82, tmax=120.0, minimize_K=True)
    res_54 = solve_full82_D41(T, CORP, ties, S_val=54, K_cap=82, tmax=120.0, minimize_K=True)
    print("  Cross-check S=27 (odd):", {k: v for k, v in res_27.items() if k not in ("deck0", "used_heads")}, flush=True)
    print("  Cross-check S=54 (even):", {k: v for k, v in res_54.items() if k not in ("deck0", "used_heads")}, flush=True)
    assert res_27["K_opt"] == res_odd["K_opt"] and res_54["K_opt"] == res_even["K_opt"]

    paths = [C, RELATIONS_FILE, SRC] + [
        EXP_DIR / f"{name}.py" for name in ("branch_min", "branch_phase", "hold_class", "hold2_pivot", "hold2_offset", "hold2_flip")
    ]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end), common raw1 reset, all nine panels (1,027 body cells), 60 weak ties only, exposed",
        controls=controls,
        results=dict(S1_odd=res_odd, S2_even=res_even, S27_odd_check=res_27, S54_even_check=res_54),
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
