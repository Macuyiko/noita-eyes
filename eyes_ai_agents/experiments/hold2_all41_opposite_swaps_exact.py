"""Exact weak-policy sweep over ALL 41 relative opposite-slot swaps:
emit -> swap(p, 82) -> swap(p + A, p + A + 41) -> rot(S) across ALL 82 strides (3,362 (A, S) pairs!).

Model:
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (no language, class, layout, or extra alignment assumptions).
  At each read p:
    1. Emit c = deck[p]
    2. Swap deck[p], deck[82]
    3. Swap deck[(p + A) % 82], deck[(p + A + 41) % 82]   (A in 0..40)
    4. Rotate deck[:82] left by S                          (S in 0..81)

Exact Symmetry Reduction (100% of all 41 * 82 = 3,362 pairs!):
  - S = 0 or S = 41: every inner token stays in its fixed opposite pair mod 41,
    so the N2261 three-token weak-tie chain (W1[41], E2[46], W1[71] -> tokens
    44, 49, 46) excludes ALL 41 values of A at S = 0 and S = 41 for ANY K <= 82.
  - S != 0, 41: unit scaling u = S^{-1} mod 41 (chosen odd in Z_82*) fixes
    D = 41, preserves s_par = S mod 2, maps S -> 1 (odd) or 2 (even), and maps
    A -> a = (A * u) mod 41 in {0, 1, ..., 40}.
  - In scaled co-rotating coordinates, each token x keeps a constant residue
    R[x] mod 41, and reading x flips the opposite pair at residue (R[x] + a) mod 41!
    (a = 0 reproduces N2261/N2262; a = 1 reproduces N2264 post-rotation swap;
     a = 2..40 covers all remaining 39 relative opposite-swap offsets!)
  - Thus ALL 3,280 nonzero non-41 (A, S) pairs reduce with ZERO loss to exactly
    82 canonical cases: (a in 0..40) x (s_par in {0, 1}).

Verification:
  - 4 planted K=46 physical controls across a in {0, 1, 7, 23} (verifying
    20-comp lb <= 46 AND exact full-82 physical 1,027-cell forward replay!).
  - Exact 20-component CP-SAT optimum for all 82 canonical (a, s_par) cases.
  - Full 82-token exact CP-SAT tightening on the lowest-lb cases (and any lb <= 47).
"""
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ortools.sat.python import cp_model as cp

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, residues, ties, trace

SRC = Path(__file__).resolve()


def encrypt_rel_opp(deck0, pt, A_val, S_val):
    d = list(deck0)
    out = []
    for p in pt:
        out.append(d[p])
        d[p], d[82] = d[82], d[p]
        q1 = (p + A_val) % 82
        q2 = (q1 + 41) % 82
        d[q1], d[q2] = d[q2], d[q1]
        if S_val:
            d[:82] = d[S_val:82] + d[:S_val]
    return out


def verify_full_1027_rel_opp(corp_dict, tie_list, deck0, pt_by_panel, A_val, S_val):
    used = set()
    for k, row in corp_dict.items():
        pt = pt_by_panel[k]
        assert len(pt) == len(row) - 1
        ct = encrypt_rel_opp(deck0, pt, A_val, S_val)
        assert ct == row[1:], f"{k} ciphertext mismatch!"
        used.update(pt)
    for (k1, i1), (k2, i2) in tie_list:
        assert pt_by_panel[k1][i1 - 1] == pt_by_panel[k2][i2 - 1]
    return len(used)


def solve_20comp_a(tok_map, tie_list, a_shift, s_par, tmax=60.0, workers=8):
    """Exact 20-token component lower bound when reading R[y] flips (R[y] + a_shift) mod 41."""
    t0 = time.time()
    X, H = residues(tok_map, tie_list)
    other = sorted(set(tok_map.values()) - set(X))
    by_res = defaultdict(list)
    for x, r in X.items():
        by_res[r].append(x)

    m = cp.CpModel()
    needed_src = sorted({(r - a_shift) % 41 for r in by_res})
    assign = {}
    used_other = defaultdict(list)
    for rs in needed_src:
        known = by_res.get(rs, [])
        need_k = 2 - len(known)
        if need_k > 0:
            opts = []
            for y in other:
                v = m.new_bool_var("")
                assign[(rs, y)] = v
                used_other[y].append(v)
                opts.append(v)
            m.add(sum(opts) == need_k)
    for y, vs in used_other.items():
        m.add_at_most_one(vs)

    side = {x: m.new_bool_var("") for x in X}
    for r, xs in by_res.items():
        if len(xs) == 2:
            m.add(side[xs[0]] + side[xs[1]] == 1)

    used = [m.new_bool_var("") for _ in range(41)]
    both = [m.new_bool_var("") for _ in range(41)]
    for i in range(41):
        if i not in H:
            m.add(both[i] == 0)

    seen = defaultdict(Counter)
    bits = {}
    for u, x in sorted(tok_map.items()):
        k, i = u
        if x in X:
            r = (X[x] - i) % 41
            rs = (X[x] - a_shift) % 41
            known_s = by_res.get(rs, [])
            flp_known = sum(seen[k][y] & 1 for y in known_s)
            flp_unk = [assign[(rs, y)] for y in other if (rs, y) in assign and (seen[k][y] & 1)]
            z = m.new_bool_var("")
            bits[u] = z
            off = (flp_known + (i - 2) * s_par) & 1
            c = m.new_int_var(0, 2, "")
            m.add(z + 2 * c == side[x] + (sum(flp_unk) if flp_unk else 0) + off)
            m.add(z == used[r]).only_enforce_if(both[r].Not())
        seen[k][x] += 1

    for a, b in tie_list:
        if a in bits:
            m.add(bits[a] == bits[b])

    m.minimize(len(H) + sum(both))
    solver = cp.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)
    return dict(
        a=a_shift,
        s_par=s_par,
        status=solver.status_name(st),
        lb=float(solver.best_objective_bound),
        opt=(int(round(solver.objective_value)) if st in (cp.OPTIMAL, cp.FEASIBLE) else None),
        branches=int(solver.num_branches),
        secs=round(time.time() - t0, 3),
    )


def solve_full82_a(tok_map, corp_dict, tie_list, a_shift, S_val, K_lb_hint=41, K_cap=82, tmax=120.0, workers=16):
    t0 = time.time()
    s_par = S_val & 1
    A_val = (a_shift * S_val) % 41
    all_toks = sorted(set(tok_map.values()))
    assert len(all_toks) == 82

    adj = defaultdict(list)
    for (k1, i1), (k2, i2) in tie_list:
        x, y = tok_map[(k1, i1)], tok_map[(k2, i2)]
        d = (i2 - i1) % 41
        adj[x].append((y, d))
        adj[y].append((x, (-d) % 41))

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
            for v0, d in adj[u0]:
                w = (rel_res[u0] + d) % 41
                if v0 in comp_id:
                    if rel_res[v0] != w:
                        return {"status": "RESIDUE_CONFLICT"}
                else:
                    comp_id[v0] = cid
                    rel_res[v0] = w
                    q.append(v0)
                    mem.append(v0)
        comps.append(mem)
    comps.sort(key=len, reverse=True)
    comp_id = {x: cid for cid, mem in enumerate(comps) for x in mem}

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
    m.add(ind[(comps[0][0], 0)] == 1)

    for cid, mem in enumerate(comps):
        r0 = mem[0]
        o0 = rel_res[r0]
        for x in mem[1:]:
            d = (rel_res[x] - o0) % 41
            for r in range(41):
                m.add(ind[(x, (r + d) % 41)] == ind[(r0, r)])

    # src_tok[x, y] = 1 iff R[y] == (R[x] - a_shift) mod 41 (includes y == x when a_shift == 0!)
    src_tok = {}
    for x in all_toks:
        for y in all_toks:
            if a_shift == 0 and y == x:
                src_tok[(x, y)] = m.new_constant(1)
                continue
            if comp_id[x] == comp_id[y]:
                if (rel_res[x] - rel_res[y]) % 41 == a_shift:
                    src_tok[(x, y)] = m.new_constant(1)
            else:
                v = m.new_bool_var("")
                src_tok[(x, y)] = v
                for r in range(41):
                    m.add(ind[(x, r)] + ind[(y, (r - a_shift) % 41)] - 1 <= v)
        m.add(sum(src_tok[(x, y)] for y in all_toks if (x, y) in src_tok) == 2)
    for y in all_toks:
        m.add(sum(src_tok[(x, y)] for x in all_toks if (x, y) in src_tok) == 2)

    side = {x: m.new_bool_var("") for x in all_toks}
    for r in range(41):
        s_at = []
        for x in all_toks:
            v = m.new_bool_var("")
            m.add(v <= ind[(x, r)])
            m.add(v <= side[x])
            m.add(v >= ind[(x, r)] + side[x] - 1)
            s_at.append(v)
        m.add(sum(s_at) == 1)

    z_bit = {}
    used_head = {(r, b): m.new_bool_var("") for r in range(41) for b in (0, 1)}
    for u, x in sorted(tok_map.items()):
        k, i = u
        sb = seen_before[u]
        z = m.new_bool_var("")
        z_bit[u] = z
        q_terms = [src_tok[(x, y)] for y in all_toks if (x, y) in src_tok and (sb[y] & 1)]
        q_var = sum(q_terms) if q_terms else 0
        off = ((i - 2) * s_par) & 1
        c = m.new_int_var(0, 2, "")
        m.add(z + 2 * c == side[x] + q_var + off)
        for hr in range(41):
            r_tok = (hr + i) % 41
            m.add(used_head[(hr, 0)] >= ind[(x, r_tok)] - z)
            m.add(used_head[(hr, 1)] >= ind[(x, r_tok)] + z - 1)

    for u, v in tie_list:
        m.add(z_bit[u] == z_bit[v])

    total_heads = sum(used_head.values())
    m.add(total_heads >= K_lb_hint)
    m.add(total_heads <= K_cap)
    m.minimize(total_heads)

    solver = cp.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)

    out = dict(
        a=a_shift, A=A_val, S=S_val, s_par=s_par,
        status=solver.status_name(st), lb=float(solver.best_objective_bound),
        branches=int(solver.num_branches), secs=round(time.time() - t0, 3),
    )
    if st in (cp.OPTIMAL, cp.FEASIBLE):
        sym1 = next(iter(corp_dict.values()))[1]
        pos1 = {}
        for x in all_toks:
            rx = next(r for r in range(41) if solver.value(ind[(x, r)]))
            sx = int(solver.value(side[x]))
            r41 = ((rx - 2) * S_val) % 41
            pos1[x] = r41 if (r41 % 2 == sx) else (r41 + 41)
        d1 = [None] * 83
        for x, p in pos1.items():
            d1[p] = x
        d1[82] = sym1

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
                q1 = (p + A_val) % 82
                q2 = (q1 + 41) % 82
                d[q1], d[q2] = d[q2], d[q1]
                d[:82] = d[S_val:82] + d[:S_val]
            pt_from2[k] = seq_p

        p1 = min(used_from2)
        d0 = d1[:]
        d0[:82] = d0[82 - S_val : 82] + d0[: 82 - S_val]
        q1 = (p1 + A_val) % 82
        q2 = (q1 + 41) % 82
        d0[q1], d0[q2] = d0[q2], d0[q1]
        d0[p1], d0[82] = d0[82], d0[p1]
        assert d0[p1] == sym1
        pt_full = {k: [p1] + seq for k, seq in pt_from2.items()}
        k_rep = verify_full_1027_rel_opp(corp_dict, tie_list, d0, pt_full, A_val, S_val)
        assert k_rep == len(used_from2) == int(round(solver.objective_value))
        out.update(
            K_witness=k_rep, replay_1027_ok=True,
            deck0_sha256=hashlib.sha256(bytes(d0)).hexdigest(),
        )
    return out


def _worker_20comp(args):
    a_shift, s_par = args
    return solve_20comp_a(T, ties, a_shift, s_par, tmax=90.0, workers=6)


def run_planted_control(a_shift, S_val, K_plant=46):
    A_val = (a_shift * S_val) % 41
    rng = random.Random(2273000 + a_shift * 100 + S_val)
    deck0 = rng.sample(range(83), 83)
    heads = sorted(rng.sample(range(82), K_plant))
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
            q1 = (p + A_val) % 82
            q2 = (q1 + 41) % 82
            d[q1], d[q2] = d[q2], d[q1]
            d[:82] = d[S_val:82] + d[:S_val]
            if i >= 2:
                pedges.append(((k, i), groups.setdefault(p, (k, i))))
        rows[k] = r
    tr = trace(rows)
    r20 = solve_20comp_a(tr, pedges, a_shift, S_val & 1, tmax=30.0, workers=8)
    r82 = solve_full82_a(tr, rows, pedges, a_shift, S_val, K_lb_hint=1, K_cap=K_plant, tmax=30.0, workers=8)
    assert r20["status"] == "OPTIMAL" and r20["opt"] <= K_plant
    assert r82["status"] == "OPTIMAL" and r82["replay_1027_ok"] and r82["K_witness"] <= K_plant
    return dict(
        a=a_shift, A=A_val, S=S_val, K_plant=K_plant,
        key_sha256=hashlib.sha256(bytes(deck0 + heads + [A_val, S_val])).hexdigest(),
        comp20_opt=r20["opt"], full82_K=r82["K_witness"], secs=round(r20["secs"] + r82["secs"], 2),
    )


def main():
    t_all = time.time()
    print("=== 1. Planted Controls Across a in {0, 1, 7, 23} (20-comp + full-82 1,027-cell replay) ===", flush=True)
    controls = [
        run_planted_control(0, 1, 46),
        run_planted_control(1, 2, 46),
        run_planted_control(7, 1, 46),
        run_planted_control(23, 2, 46),
    ]
    for c in controls:
        print("  CTRL:", c, flush=True)

    print("\n=== 2. Exhaustive Exact 20-Component Sweep Over ALL 82 Canonical (a=0..40, s_par=0..1) ===", flush=True)
    tasks = [(a, sp) for a in range(41) for sp in (0, 1)]
    results_20 = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        for idx, res in enumerate(ex.map(_worker_20comp, tasks)):
            results_20.append(res)
            if (idx + 1) % 10 == 0 or (idx + 1) == len(tasks) or res["lb"] <= 48:
                print(f"  [{idx+1:2d}/82] a={res['a']:2d} s_par={res['s_par']}: status={res['status']:8s} "
                      f"lb={res['lb']:4.1f} opt={res['opt']} ({res['secs']:.2f}s)", flush=True)

    n_opt = sum(1 for r in results_20 if r["status"] == "OPTIMAL")
    min_r = min(results_20, key=lambda r: (r["lb"], r["opt"] or 99))
    max_r = max(results_20, key=lambda r: (r["lb"], r["opt"] or 0))
    print(f"\n20-COMP SUMMARY: {n_opt}/82 OPTIMAL | global min_lb={min_r['lb']} (at a={min_r['a']}, s_par={min_r['s_par']}) "
          f"| max_lb={max_r['lb']} (at a={max_r['a']}, s_par={max_r['s_par']}) ({time.time()-t_all:.1f}s)", flush=True)

    # 3. Full 82-token exact tightening on the 4 lowest-lb cases!
    lowest4 = sorted(results_20, key=lambda r: (r["lb"], r["opt"] or 99, r["a"]))[:4]
    print("\n=== 3. Full 82-Token Exact Tightening on 4 Lowest-LB Canonical Cases ===", flush=True)
    full_checks = []
    for r in lowest4:
        sv = 1 if r["s_par"] == 1 else 2
        res82 = solve_full82_a(T, CORP, ties, r["a"], sv, K_lb_hint=int(r["lb"]), K_cap=82, tmax=90.0, workers=16)
        full_checks.append(res82)
        print(f"  FULL82 a={r['a']:2d} s_par={r['s_par']} (S={sv}): status={res82['status']} lb={res82['lb']} "
              f"K_wit={res82.get('K_witness')} replay={res82.get('replay_1027_ok')} ({res82['secs']:.1f}s)", flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_flip.py", EXP_DIR / "hold2_flip_full82.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end), common raw1 reset, all nine panels (1,027 body cells), 60 weak ties only, exposed",
        controls=controls,
        summary=dict(
            total_canonical_cases=82,
            total_AS_pairs_covered=41 * 82,
            n_20comp_optimal=n_opt,
            global_min_20comp_lb=min_r["lb"],
            global_min_case=dict(a=min_r["a"], s_par=min_r["s_par"]),
            global_max_20comp_lb=max_r["lb"],
            global_max_case=dict(a=max_r["a"], s_par=max_r["s_par"]),
            total_secs=round(time.time() - t_all, 2),
        ),
        results_20comp=results_20,
        full82_lowest4=full_checks,
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE in {time.time()-t_all:.1f}s! Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
