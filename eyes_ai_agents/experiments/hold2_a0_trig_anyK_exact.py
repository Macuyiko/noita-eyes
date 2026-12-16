"""Exact full-82-token weak-policy bounds & physical witnesses for arbitrary-trigger
opposite-slot swaps across ALL 82 * 2^82 = 3.97e26 trigger subsets and ALL K <= 82:
  emit c = deck[p]; swap(p, 82); if p in T_sub: swap(p, p + 41); rot(S).

Model:
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (no language, class, layout, or extra alignment assumptions).
  - Arbitrary active input subset H subset 0..81 (any size K <= 82).
  - Arbitrary deterministic trigger subset T_sub subset H (ALL 2^82 subsets).
  - Any stride S in 0..81 (S = 0, 41 excluded at any K <= 82 via N2261/N2266;
    CRT odd unit scaling u in Z_82* reduces all 40 odd S != 41 to S = 1 and
    all 40 even S != 0 to S = 2 / equivalently S = 42 via u = 43).

Results established here (all exact full 82-token, all 8 weak-tie components):
  1. Controls: 4/4 planted K = 46 instances (n_trig in {1, 5, 20}, S in {1, 2, 27, 54})
     recover exact K = 46 and pass independent 1,027-cell raw forward encryption replay.
  2. Exact minimum trigger count at unconstrained K <= 82: |T_sub|_min = 1 (OPTIMAL)
     for both odd and even strides (contrasting |T_sub| = 0, excluded at any K by N2260),
     with verified 1,027-cell physical witnesses.
  3. Single-trigger (|T_sub| == 1, e.g. space-only) exact full-82 K lower bounds +
     verified 1,027-cell physical witnesses for odd and even strides.
  4. Arbitrary-trigger (ALL 2^82 subsets T_sub subset 0..81) exact full-82 K lower
     bounds + verified 1,027-cell physical witnesses for odd and even strides.
"""
import hashlib
import json
import random
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

from ortools.sat.python import cp_model as cp

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, ties, trace
from hold2_trig_all41_k41_exact import _add_xor2

SRC = Path(__file__).resolve()
PNAMES = sorted(CORP.keys())


def _crt_slot(r, par):
    """Unique slot z in 0..81 with z % 41 == r and z % 2 == par."""
    return r if ((r & 1) == par) else (r + 41)


def _encrypt_panel(deck0, p_seq, trig_set, S_val):
    d = list(deck0)
    out = []
    for p in p_seq:
        out.append(d[p])
        d[p], d[82] = d[82], d[p]
        if p in trig_set:
            q = (p + 41) % 82
            d[p], d[q] = d[q], d[p]
        d[:82] = d[S_val:82] + d[:S_val]
    return out


def verify_witness_1027(corp_dict, tie_list, deck2, trig_set_s, S_phys, sym1=66):
    """Invert raw 1 from deck2 and verify independent 1,027-cell raw forward replay + all 60 weak ties."""
    # First decrypt raw[2, end) deterministically from deck2 (spare = sym1) to get actual heads used
    p_by_panel = {}
    used_heads = set()
    for k in PNAMES:
        d = list(deck2) + [sym1]
        seq_p = []
        for i in range(2, len(corp_dict[k])):
            c = corp_dict[k][i]
            p = d.index(c)
            assert p < 82, f"Ciphertext {c} found in spare slot at {(k, i)}"
            seq_p.append(p)
            used_heads.add(p)
            d[p], d[82] = d[82], d[p]
            if p in trig_set_s:
                q = (p + 41) % 82
                d[p], d[q] = d[q], d[p]
            d[:82] = d[S_phys:82] + d[:S_phys]
        p_by_panel[k] = seq_p

    # Verify all weak ties
    for (k1, i1), (k2, i2) in tie_list:
        assert p_by_panel[k1][i1 - 2] == p_by_panel[k2][i2 - 2], f"Weak tie failed: {(k1, i1)} vs {(k2, i2)}"

    # Invert raw 1 using an already-used head p1 in used_heads so K(raw[1,end)) == K(raw[2,end))
    p1 = min(used_heads)
    d_inv = list(deck2)
    # Undo rot(S_phys) left -> rotate right by S_phys
    d_inv = d_inv[-S_phys:] + d_inv[:-S_phys]
    d_inv.append(sym1)
    # Undo optional opposite swap at p1
    if p1 in trig_set_s:
        q1 = (p1 + 41) % 82
        d_inv[p1], d_inv[q1] = d_inv[q1], d_inv[p1]
    # Undo swap(p1, 82)
    d_inv[p1], d_inv[82] = d_inv[82], d_inv[p1]
    deck0 = d_inv

    # Independent forward encryption replay of ALL 1,027 cells raw[1, end)
    total_cells = 0
    for k in PNAMES:
        p_seq = [p1] + p_by_panel[k]
        ct = _encrypt_panel(deck0, p_seq, trig_set_s, S_phys)
        assert ct == corp_dict[k][1:], f"Forward replay mismatch on panel {k}"
        total_cells += len(ct)
    assert total_cells == 1027
    return dict(
        S_phys=S_phys,
        p1=p1,
        K_verified=len(used_heads),
        n_trig_verified=len(trig_set_s & used_heads),
        trig_positions=sorted(trig_set_s & used_heads),
        total_cells_verified=total_cells,
        deck0_sha256=hashlib.sha256(bytes(deck0)).hexdigest(),
        deck0=deck0,
    )


def solve_a0_full82(tok_map, corp_dict, tie_list, s_par, mode="min_K", max_trig=None, tmax=120.0, workers=16, sym1=66):
    t0 = time.time()
    all_toks = sorted(set(tok_map.values()))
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
            u0 = q.popleft()
            for v0, diff in adj[u0]:
                w = (rel_res[u0] + diff) % 41
                if v0 in comp_id:
                    assert rel_res[v0] == w
                else:
                    comp_id[v0] = cid
                    rel_res[v0] = w
                    q.append(v0)
                    mem.append(v0)
        comps.append(mem)
    comps.sort(key=len, reverse=True)

    by_panel = defaultdict(list)
    for (k, i), tok in sorted(tok_map.items()):
        by_panel[k].append((i, tok))

    m = cp.CpModel()
    b = lambda: m.new_bool_var("")
    trig = {(hr, p): b() for hr in range(41) for p in (0, 1)}
    used = {(hr, p): b() for hr in range(41) for p in (0, 1)}
    for kh in trig:
        m.add(trig[kh] <= used[kh])
    if max_trig is not None:
        m.add(sum(trig.values()) <= max_trig)

    ind = {(x, r): b() for x in all_toks for r in range(41)}
    for x in all_toks:
        m.add_exactly_one([ind[(x, r)] for r in range(41)])
    for r in range(41):
        m.add(sum(ind[(x, r)] for x in all_toks) == 2)
    m.add(ind[(comps[0][0], 0)] == 1)

    for mem in comps:
        r0 = mem[0]
        o0 = rel_res[r0]
        for x in mem[1:]:
            diff = (rel_res[x] - o0) % 41
            for r in range(41):
                m.add(ind[(x, (r + diff) % 41)] == ind[(r0, r)])

    side = {x: b() for x in all_toks}
    for r in range(41):
        s_at = []
        for x in all_toks:
            v = b()
            m.add(v <= ind[(x, r)])
            m.add(v <= side[x])
            m.add(v >= ind[(x, r)] + side[x] - 1)
            s_at.append(v)
        m.add(sum(s_at) == 1)

    fixed_r = {x: (rel_res[x] - rel_res[comps[0][0]]) % 41 for x in comps[0]}
    fixed_cnt = defaultdict(int)
    for rx in fixed_r.values():
        fixed_cnt[rx] += 1
    free_res = [r for r in range(41) if fixed_cnt[r] < 2]
    for x in all_toks:
        if x in fixed_r:
            for r in range(41):
                if r != fixed_r[x]:
                    m.add(ind[(x, r)] == 0)
        else:
            for r in range(41):
                if fixed_cnt[r] == 2:
                    m.add(ind[(x, r)] == 0)

    cur_par_at = {}
    for k, seq in by_panel.items():
        flp = [None] * 41
        for i, tok in seq:
            off = ((i - 2) * s_par) & 1
            p_cur = b()
            cur_par_at[(k, i)] = p_cur
            if tok in fixed_r:
                r = fixed_r[tok]
                hr = (r - i) % 41
                if flp[r] is None:
                    m.add(p_cur == (side[tok] if off == 0 else side[tok].Not()))
                else:
                    if off == 0:
                        _add_xor2(m, side[tok], flp[r], p_cur)
                    else:
                        w = b()
                        _add_xor2(m, side[tok], flp[r], w)
                        m.add(p_cur == w.Not())
                m.add(used[(hr, 1)] == 1).only_enforce_if(p_cur)
                m.add(used[(hr, 0)] == 1).only_enforce_if(p_cur.Not())
                sf = b()
                m.add(sf == trig[(hr, 1)]).only_enforce_if(p_cur)
                m.add(sf == trig[(hr, 0)]).only_enforce_if(p_cur.Not())
                if flp[r] is None:
                    flp[r] = sf
                else:
                    nf = b()
                    _add_xor2(m, flp[r], sf, nf)
                    flp[r] = nf
            else:
                for r in free_res:
                    iv = ind[(tok, r)]
                    hr = (r - i) % 41
                    if flp[r] is None:
                        m.add(p_cur == (side[tok] if off == 0 else side[tok].Not())).only_enforce_if(iv)
                    else:
                        w = b()
                        if off == 0:
                            _add_xor2(m, side[tok], flp[r], w)
                        else:
                            w0 = b()
                            _add_xor2(m, side[tok], flp[r], w0)
                            m.add(w == w0.Not())
                        m.add(p_cur == w).only_enforce_if(iv)
                    m.add(used[(hr, 1)] == 1).only_enforce_if([iv, p_cur])
                    m.add(used[(hr, 0)] == 1).only_enforce_if([iv, p_cur.Not()])
                    sf = b()
                    m.add(sf == 0).only_enforce_if(iv.Not())
                    m.add(sf == trig[(hr, 1)]).only_enforce_if([iv, p_cur])
                    m.add(sf == trig[(hr, 0)]).only_enforce_if([iv, p_cur.Not()])
                    if flp[r] is None:
                        flp[r] = sf
                    else:
                        nf = b()
                        _add_xor2(m, flp[r], sf, nf)
                        flp[r] = nf

    for u, v in tie_list:
        m.add(cur_par_at[u] == cur_par_at[v])

    if mode == "min_trig":
        m.minimize(sum(trig.values()))
    else:
        m.minimize(sum(used.values()))

    solver = cp.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)

    res = dict(
        mode=mode,
        s_par=s_par,
        max_trig=max_trig,
        status=solver.status_name(st),
        lb=int(round(solver.best_objective_bound)),
        ub=int(round(solver.objective_value)) if st in (cp.OPTIMAL, cp.FEASIBLE) else None,
        branches=int(solver.num_branches),
        conflicts=int(solver.num_conflicts),
        secs=round(time.time() - t0, 3),
    )

    if st in (cp.OPTIMAL, cp.FEASIBLE):
        res["K_used"] = sum(int(solver.value(v)) for v in used.values())
        res["n_trig"] = sum(int(solver.value(v)) for v in trig.values())
        # Reconstruct deck2 at S_raw = 1 (odd) or 42 (even), then map S=42 -> S=2 via odd unit u=43!
        deck2_raw = [None] * 82
        for x in all_toks:
            r_x = next(r for r in range(41) if solver.value(ind[(x, r)]))
            par_x = int(solver.value(side[x]))
            slot = _crt_slot(r_x, par_x)
            assert deck2_raw[slot] is None
            deck2_raw[slot] = x
        assert None not in deck2_raw

        # Model indexed heads by hr = (r - i) % 41; actual head residue at step i is (r - (i - 2)) % 41 = (hr + 2) % 41.
        trig_raw = set()
        for hr in range(41):
            for par in (0, 1):
                if solver.value(trig[(hr, par)]):
                    trig_raw.add(_crt_slot((hr + 2) % 41, par))

        if s_par == 1:
            S_phys = 1
            deck2_phys = deck2_raw
            trig_phys = trig_raw
        else:
            # Map S_raw = 42 -> S_phys = 2 via odd unit u = 43 (43 * 42 = 1806 = 2 mod 82)
            S_phys = 2
            deck2_phys = [None] * 82
            for z, tok in enumerate(deck2_raw):
                deck2_phys[(43 * z) % 82] = tok
            trig_phys = {(43 * z) % 82 for z in trig_raw}

        wit = verify_witness_1027(corp_dict, tie_list, deck2_phys, trig_phys, S_phys, sym1=sym1)
        assert wit["K_verified"] == res["K_used"], f"K mismatch: {wit['K_verified']} vs {res['K_used']}"
        assert wit["n_trig_verified"] == res["n_trig"], f"n_trig mismatch: {wit['n_trig_verified']} vs {res['n_trig']}"
        res["witness"] = wit

    return res


def run_planted_control(S_val, n_trig, seed, K_plant=46):
    rng = random.Random(seed)
    deck0 = rng.sample(range(83), 83)
    heads = [r if rng.random() < 0.5 else r + 41 for r in range(41)]
    extra = rng.sample([r + 41 if r in heads else r for r in range(41)], K_plant - 41)
    heads = heads + extra
    trig_set = set(rng.sample(heads, n_trig))
    rows = {}
    groups = {}
    pedges = []
    for k in PNAMES:
        row = CORP[k]
        d = deck0[:]
        r = [row[0]]
        for i in range(1, len(row)):
            p = heads[0] if i == 1 else rng.choice(heads)
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            if p in trig_set:
                q = (p + 41) % 82
                d[p], d[q] = d[q], d[p]
            d[:82] = d[S_val:82] + d[:S_val]
            if i >= 2:
                pedges.append(((k, i), groups.setdefault(p, (k, i))))
        rows[k] = r
    sym1 = rows[PNAMES[0]][1]
    res = solve_a0_full82(trace(rows), rows, pedges, S_val & 1, mode="min_K", tmax=30.0, workers=16, sym1=sym1)
    assert res["status"] == "OPTIMAL" and res["K_used"] == K_plant, f"Control failed: {res}"
    return dict(
        S=S_val, s_par=S_val & 1, K_plant=K_plant, n_trig_plant=n_trig,
        K_recovered=res["K_used"], n_trig_recovered=res["n_trig"],
        verified_1027=res["witness"]["total_cells_verified"],
        key_sha256=hashlib.sha256(bytes(deck0 + heads + sorted(trig_set) + [S_val])).hexdigest(),
        branches=res["branches"], secs=res["secs"],
    )


def main():
    t_all = time.time()
    print("=== 1. Planted Full-82 K=46 Arbitrary-Trigger Controls (4/4 incl. 1-trigger & S=27,54) ===", flush=True)
    ctrl_specs = [
        (1,  1, 226701),
        (2,  1, 226702),
        (27, 5, 226703),
        (54, 20, 226704),
    ]
    controls = [run_planted_control(*sp) for sp in ctrl_specs]
    for c in controls:
        print("  CTRL:", c, flush=True)

    print("\n=== 2. Exact Full-82 Minimum Trigger Count at Unconstrained K<=82 ===", flush=True)
    min_trig_res = {}
    for sp in (1, 0):
        r = solve_a0_full82(T, CORP, ties, sp, mode="min_trig", tmax=60.0, workers=16)
        min_trig_res[f"s_par_{sp}"] = r
        print(f"  min_trig s_par={sp}: status={r['status']} lb={r['lb']} ub={r['ub']} "
              f"K_verified={r['witness']['K_verified']} n_trig={r['n_trig']} ({r['secs']:.2f}s)", flush=True)

    print("\n=== 3. Exact Full-82 Single-Trigger (|T_sub|==1) K_min Bounds & 1027-Cell Witnesses ===", flush=True)
    single_trig_res = {}
    for sp in (1, 0):
        r = solve_a0_full82(T, CORP, ties, sp, mode="min_K", max_trig=1, tmax=120.0, workers=16)
        single_trig_res[f"s_par_{sp}"] = r
        print(f"  single_trig s_par={sp}: status={r['status']} lb={r['lb']} ub={r['ub']} "
              f"K_verified={r['witness']['K_verified']} n_trig={r['n_trig']} br={r['branches']:,d} ({r['secs']:.2f}s)", flush=True)

    print("\n=== 4. Exact Full-82 Arbitrary-Trigger (ALL 2^82 Subsets) K_min Bounds & 1027-Cell Witnesses ===", flush=True)
    any_trig_res = {}
    for sp in (1, 0):
        r = solve_a0_full82(T, CORP, ties, sp, mode="min_K", max_trig=None, tmax=120.0, workers=16)
        any_trig_res[f"s_par_{sp}"] = r
        print(f"  all_2e82_trig s_par={sp}: status={r['status']} lb={r['lb']} ub={r['ub']} "
              f"K_verified={r['witness']['K_verified']} n_trig={r['n_trig']} br={r['branches']:,d} ({r['secs']:.2f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_trig_all41_k41_exact.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end) (1027 body cells), common raw1 reset, all nine exposed panels, 60 weak ties only; ALL 82*2^82 = 3.97e26 arbitrary-trigger opposite-slot swaps (if p in T_sub: swap(p, p+41); rot(S)) at arbitrary K <= 82",
        controls=controls,
        min_trig_unconstrained=min_trig_res,
        single_trigger_min_K=single_trig_res,
        all_triggers_min_K=any_trig_res,
        summary=dict(
            min_trig_odd=min_trig_res["s_par_1"]["lb"],
            min_trig_even=min_trig_res["s_par_0"]["lb"],
            single_trig_K_lb_odd=single_trig_res["s_par_1"]["lb"],
            single_trig_K_ub_odd=single_trig_res["s_par_1"]["ub"],
            single_trig_K_lb_even=single_trig_res["s_par_0"]["lb"],
            single_trig_K_ub_even=single_trig_res["s_par_0"]["ub"],
            all_trig_K_lb_odd=any_trig_res["s_par_1"]["lb"],
            all_trig_K_ub_odd=any_trig_res["s_par_1"]["ub"],
            all_trig_K_lb_even=any_trig_res["s_par_0"]["lb"],
            all_trig_K_ub_even=any_trig_res["s_par_0"]["ub"],
            total_secs=round(time.time() - t_all, 2),
        ),
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE ({time.time()-t_all:.1f}s). Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
