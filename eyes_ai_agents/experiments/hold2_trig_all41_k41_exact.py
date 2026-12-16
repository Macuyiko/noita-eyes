"""Exact weak-policy exclusion of K <= 41 across ALL 41 * 82 * 2^41 = 7.39e15
input-triggered relative opposite-slot swap ciphers (both pre- and post-rotation):
  emit c = deck[p]; swap(p, 82); if p in T_sub: swap(p + A, p + A + 41); rot(S)
  (and identically rot(S) then if p in T_sub: swap(p + A', p + A' + 41), with A = (A' + S) % 41).

Model:
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (no language, class, layout, or extra alignment assumptions).
  - Arbitrary active input subset H of size K <= 41 (since N2260's 20-token
    component forces all 41 residues mod 41 for S != 0, 41, K < 41 is impossible
    and K = 41 forces exactly one active parity used[r] in {0, 1} per residue r in 0..40).
  - Arbitrary deterministic trigger subset T_sub subset H (ALL 2^41 possible
    subsets: empty, single-trigger, space-only, vowels, digits, complements, full, etc.).
  - Any relative opposite-swap offset A in 0..40 and any rotation stride S in 0..81.

Exact Symmetry Reduction & Two-Stage Proof:
  - S = 0 or S = 41 (82 (A, S) pairs): every inner token stays in its opposite
    pair mod 41 regardless of T_sub or A; weak ties force a connected component
    of >= 3 distinct inner tokens into a single mod-41 residue (2 slots max),
    excluding all A and all T_sub at any K <= 82.
  - S != 0, 41 (3,280 (A, S) pairs): odd unit scaling u = S^{-1} mod 41 in Z_82*
    maps S -> 1 (odd) or 42 (even, 1 mod 41 and 0 mod 2), fixes D = 41,
    preserves s_par = S mod 2 (by CRT Z_82 = Z_41 x Z_2), and maps A -> a = (A * u) mod 41.
  - Stage 1: Exact 20-token component CP-SAT with 4-clause binary XOR chains across
    all 82 canonical (a in 0..40, s_par in {0, 1}) cases (proves 79/82 INFEASIBLE).
  - Stage 2: Exact Full-82-token all-8-components CP-SAT on every case not closed
    by Stage 1 ((a=37, s_par=1), (a=37, s_par=0), (a=4, s_par=0)), proving all
    remaining cases INFEASIBLE (~15s each) -> 82/82 = 100% PROVED INFEASIBLE.
"""
import hashlib
import json
import random
import sys
import time
from collections import defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ortools.sat.python import cp_model as cp

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, residues, ties, trace

SRC = Path(__file__).resolve()


def _add_xor2(m, a, b, out):
    """Exact 4-clause linear encoding of out == a XOR b for BoolVars."""
    m.add(out <= a + b)
    m.add(out >= a - b)
    m.add(out >= b - a)
    m.add(out <= 2 - a - b)


def _add_xor_sum(m, terms, target, const_bit=0):
    """Exact binary-tree XOR chain: (XOR of terms) XOR const_bit == target."""
    cur = list(terms)
    if const_bit & 1:
        if not cur:
            m.add(target == 1)
            return
        v0 = m.new_bool_var("")
        m.add(v0 == cur[0].Not())
        cur[0] = v0
    if not cur:
        m.add(target == 0)
        return
    if len(cur) == 1:
        m.add(cur[0] == target)
        return
    while len(cur) > 2:
        nxt = []
        for i in range(0, len(cur), 2):
            if i + 1 < len(cur):
                w = m.new_bool_var("")
                _add_xor2(m, cur[i], cur[i + 1], w)
                nxt.append(w)
            else:
                nxt.append(cur[i])
        cur = nxt
    _add_xor2(m, cur[0], cur[1], target)


def verify_s0_s41_and_order_equiv():
    """Verify (1) S=0,41 exclusion for any A, T_sub, K<=82; (2) pre/post-rot equivalence."""
    # 1. Under S in {0, 41}, weak ties merge tokens into the same residue mod 41 (cap 2 slots).
    adj = defaultdict(set)
    for u, v in ties:
        x, y = T[u], T[v]
        if x != y:
            adj[x].add(y)
            adj[y].add(x)
    seen = set()
    oversized = []
    for x in sorted(adj):
        if x in seen:
            continue
        comp = []
        q = deque([x])
        seen.add(x)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for nxt in adj[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
        if len(comp) > 2:
            oversized.append(sorted(comp))
    assert oversized, "Expected >=3-token weak-tie component for S=0,41 exclusion"

    # 2. Bit-for-bit check: rot(S) then swap(p+A', p+A'+41) == swap(p+A'+S, p+A'+S+41) then rot(S).
    rng = random.Random(226600)
    for _ in range(200):
        d = rng.sample(range(83), 83)
        p = rng.randrange(82)
        A_post = rng.randrange(41)
        S = rng.randrange(82)
        # Post-rotation swap
        d1 = d[:]
        d1[:82] = d1[S:82] + d1[:S]
        q1 = (p + A_post) % 82
        q2 = (q1 + 41) % 82
        d1[q1], d1[q2] = d1[q2], d1[q1]
        # Equivalent pre-rotation swap with A_pre = (A_post + S) % 41
        d2 = d[:]
        A_pre = (A_post + S) % 41
        r1 = (p + A_pre) % 82
        r2 = (r1 + 41) % 82
        d2[r1], d2[r2] = d2[r2], d2[r1]
        d2[:82] = d2[S:82] + d2[:S]
        assert d1 == d2
    return dict(s0_s41_oversized_components=oversized, pre_post_rot_checks=200)


def solve_trig_k41_20comp(tok_map, tie_list, a_shift, s_par, tmax=120.0, workers=6):
    """Stage 1: Exact 20-token component relaxation for K <= 41 over all 2^41 trigger subsets."""
    t0 = time.time()
    X, H = residues(tok_map, tie_list)
    if len(H) > 41:
        return dict(a=a_shift, s_par=s_par, status="INFEASIBLE", branches=0, secs=round(time.time() - t0, 3))
    other = sorted(set(tok_map.values()) - set(X))
    by_res = defaultdict(list)
    for x, r in X.items():
        by_res[r].append(x)

    m = cp.CpModel()
    b = lambda: m.new_bool_var("")
    trig = [b() for _ in range(41)]
    side = {x: b() for x in X}
    used = [b() for _ in range(41)]
    for r, xs in by_res.items():
        if len(xs) == 2:
            m.add(side[xs[0]] + side[xs[1]] == 1)

    needed_src = sorted({(r - a_shift) % 41 for r in by_res})
    assign = {}
    used_other = defaultdict(list)
    for rs in needed_src:
        known = by_res.get(rs, [])
        need_k = 2 - len(known)
        if need_k > 0:
            opts = []
            for y in other:
                v = b()
                assign[(rs, y)] = v
                used_other[y].append(v)
                opts.append(v)
            m.add(sum(opts) == need_k)
    for vs in used_other.values():
        m.add_at_most_one(vs)

    by_panel = defaultdict(list)
    for (k, i), tok in sorted(tok_map.items()):
        by_panel[k].append((i, tok))

    ct_cache = {}
    def get_ct(rs, y, hr):
        key = (rs, y, hr)
        if key not in ct_cache:
            v = b()
            av = assign[(rs, y)]
            th = trig[hr]
            m.add(v <= av)
            m.add(v <= th)
            m.add(v >= av + th - 1)
            ct_cache[key] = v
        return ct_cache[key]

    for k, seq in by_panel.items():
        par_rs = {rs: None for rs in needed_src}
        for i, tok in seq:
            if tok in X:
                rx = X[tok]
                hr_cur = (rx - i) % 41
                rs = (rx - a_shift) % 41
                off = ((i - 2) * s_par) & 1
                p_flp = par_rs[rs]
                if p_flp is None:
                    if off == 0:
                        m.add(used[hr_cur] == side[tok])
                    else:
                        m.add(used[hr_cur] == side[tok].Not())
                else:
                    _add_xor_sum(m, [side[tok], p_flp], used[hr_cur], const_bit=off)

            if tok in X:
                rs_t = X[tok]
                if rs_t in par_rs:
                    hr_t = (rs_t - i) % 41
                    inc = trig[hr_t]
                    if par_rs[rs_t] is None:
                        par_rs[rs_t] = inc
                    else:
                        w = b()
                        _add_xor2(m, par_rs[rs_t], inc, w)
                        par_rs[rs_t] = w
            else:
                for rs_t in needed_src:
                    if (rs_t, tok) in assign:
                        hr_t = (rs_t - i) % 41
                        inc = get_ct(rs_t, tok, hr_t)
                        if par_rs[rs_t] is None:
                            par_rs[rs_t] = inc
                        else:
                            w = b()
                            _add_xor2(m, par_rs[rs_t], inc, w)
                            par_rs[rs_t] = w

    solver = cp.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)
    res = dict(
        a=a_shift,
        s_par=s_par,
        status=solver.status_name(st),
        branches=int(solver.num_branches),
        conflicts=int(solver.num_conflicts),
        secs=round(time.time() - t0, 3),
    )
    if st in (cp.OPTIMAL, cp.FEASIBLE):
        res["n_trig"] = sum(int(solver.value(v)) for v in trig)
        res["trig_hrs"] = [r for r in range(41) if solver.value(trig[r])]
    return res


def solve_trig_k41_full82(tok_map, tie_list, a_shift, s_par, tmax=120.0, workers=16):
    """Stage 2: Exact Full-82-token all-components CP-SAT for K <= 41 over all 2^41 trigger subsets."""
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
                    if rel_res[v0] != w:
                        return dict(a=a_shift, s_par=s_par, status="INFEASIBLE", branches=0, conflicts=0, secs=round(time.time() - t0, 3))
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

    trig = [b() for _ in range(41)]
    used = [b() for _ in range(41)]

    inc_cache = {}
    def get_inc(tok, rs, hr):
        key = (tok, rs, hr)
        if key not in inc_cache:
            v = b()
            iv = ind[(tok, rs)]
            tv = trig[hr]
            m.add(v <= iv)
            m.add(v <= tv)
            m.add(v >= iv + tv - 1)
            inc_cache[key] = v
        return inc_cache[key]

    fixed_r = {x: (rel_res[x] - rel_res[comps[0][0]]) % 41 for x in comps[0]}
    for x, rx in fixed_r.items():
        for r in range(41):
            if r != rx:
                m.add(ind[(x, r)] == 0)

    for k, seq in by_panel.items():
        par_rs = [None] * 41
        for i, tok in seq:
            off = ((i - 2) * s_par) & 1
            if tok in fixed_r:
                rx = fixed_r[tok]
                hr_cur = (rx - i) % 41
                rs = (rx - a_shift) % 41
                if par_rs[rs] is None:
                    m.add(used[hr_cur] == (side[tok] if off == 0 else side[tok].Not()))
                else:
                    _add_xor_sum(m, [side[tok], par_rs[rs]], used[hr_cur], const_bit=off)
            else:
                for r in range(41):
                    hr_cur = (r - i) % 41
                    rs = (r - a_shift) % 41
                    pf = par_rs[rs]
                    if pf is None:
                        if off == 0:
                            m.add(used[hr_cur] == side[tok]).only_enforce_if(ind[(tok, r)])
                        else:
                            m.add(used[hr_cur] == side[tok].Not()).only_enforce_if(ind[(tok, r)])
                    else:
                        w = b()
                        _add_xor_sum(m, [side[tok], pf], w, const_bit=off)
                        m.add(used[hr_cur] == w).only_enforce_if(ind[(tok, r)])

            if tok in fixed_r:
                rs_t = fixed_r[tok]
                hr_t = (rs_t - i) % 41
                inc = trig[hr_t]
                if par_rs[rs_t] is None:
                    par_rs[rs_t] = inc
                else:
                    w = b()
                    _add_xor2(m, par_rs[rs_t], inc, w)
                    par_rs[rs_t] = w
            else:
                for rs_t in range(41):
                    hr_t = (rs_t - i) % 41
                    inc = get_inc(tok, rs_t, hr_t)
                    if par_rs[rs_t] is None:
                        par_rs[rs_t] = inc
                    else:
                        w = b()
                        _add_xor2(m, par_rs[rs_t], inc, w)
                        par_rs[rs_t] = w

    solver = cp.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)
    res = dict(
        a=a_shift,
        s_par=s_par,
        status=solver.status_name(st),
        branches=int(solver.num_branches),
        conflicts=int(solver.num_conflicts),
        secs=round(time.time() - t0, 3),
    )
    if st in (cp.OPTIMAL, cp.FEASIBLE):
        res["n_trig"] = sum(int(solver.value(v)) for v in trig)
        res["trig_hrs"] = [r for r in range(41) if solver.value(trig[r])]
    return res


def _worker(args):
    a_shift, s_par = args
    return solve_trig_k41_20comp(T, ties, a_shift, s_par, tmax=50.0, workers=6)


def make_planted_instance(a_shift, S_val, n_trig, seed):
    rng = random.Random(seed)
    deck0 = rng.sample(range(83), 83)
    heads = [r if rng.random() < 0.5 else r + 41 for r in range(41)]
    trig_set = set(rng.sample(heads, n_trig))
    A_val = (a_shift * S_val) % 41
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
            if p in trig_set:
                q1 = (p + A_val) % 82
                q2 = (q1 + 41) % 82
                d[q1], d[q2] = d[q2], d[q1]
            d[:82] = d[S_val:82] + d[:S_val]
            if i >= 2:
                pedges.append(((k, i), groups.setdefault(p, (k, i))))
        rows[k] = r
    tr = trace(rows)
    key_hash = hashlib.sha256(bytes(deck0 + heads + sorted(trig_set) + [A_val, S_val])).hexdigest()
    return tr, pedges, A_val, key_hash


def run_planted_control(a_shift, S_val, n_trig, seed, mode="20comp"):
    tr, pedges, A_val, key_hash = make_planted_instance(a_shift, S_val, n_trig, seed)
    if mode == "20comp":
        res = solve_trig_k41_20comp(tr, pedges, a_shift, S_val & 1, tmax=30.0, workers=8)
    else:
        res = solve_trig_k41_full82(tr, pedges, a_shift, S_val & 1, tmax=30.0, workers=16)
    assert res["status"] == "OPTIMAL", f"Planted {mode} control failed: {res}"
    return dict(
        mode=mode, a=a_shift, A=A_val, S=S_val, s_par=S_val & 1,
        n_trig_plant=n_trig, n_trig_recovered=res["n_trig"],
        key_sha256=key_hash, branches=res["branches"], secs=res["secs"],
    )


def main():
    t_all = time.time()
    print("=== 0. Algebraic Verification (S=0,41 Exclusion & Pre/Post-Rot Equivalence) ===", flush=True)
    alg = verify_s0_s41_and_order_equiv()
    print(f"  S=0,41 oversized weak-tie components: {alg['s0_s41_oversized_components']}", flush=True)
    print(f"  Pre/post-rotation equivalence checks: {alg['pre_post_rot_checks']}/200 PASS", flush=True)

    print("\n=== 1. Planted K=41 Arbitrary-Trigger-Subset Controls (6x 20-comp + 4x full-82) ===", flush=True)
    ctrl_specs_20 = [
        (0,  1,  1, 227501, "20comp"),   # single trigger (e.g. space only)
        (1,  2,  5, 227502, "20comp"),   # 5 triggers (even stride)
        (2,  1, 10, 227503, "20comp"),   # 10 triggers
        (7, 54, 20, 227504, "20comp"),   # 20 triggers (non-trivial even stride S=54)
        (23, 27, 35, 227505, "20comp"),  # 35 triggers (non-trivial odd stride S=27)
        (37,  2,  3, 227506, "20comp"),  # 3 triggers at hardest offset a=37
    ]
    ctrl_specs_82 = [
        (37,  1,  5, 227601, "full82"),  # a=37, odd S=1
        (37,  2,  1, 227602, "full82"),  # a=37, even S=2, single trigger!
        (4,  54, 15, 227603, "full82"),  # a=4, non-trivial even S=54
        (37, 27, 25, 227604, "full82"),  # a=37, non-trivial odd S=27
    ]
    controls = [run_planted_control(*sp) for sp in (ctrl_specs_20 + ctrl_specs_82)]
    for c in controls:
        print("  CTRL:", c, flush=True)

    print("\n=== 2. Stage 1: Exact 20-Comp K<=41 Sweep Over ALL 82 (a=0..40, s_par=0..1) x ALL 2^41 Triggers ===", flush=True)
    tasks = [(a, sp) for a in range(41) for sp in (0, 1)]
    stage1_results = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        for idx, res in enumerate(ex.map(_worker, tasks)):
            stage1_results.append(res)
            if res["status"] != "INFEASIBLE" or (idx + 1) % 10 == 0 or (idx + 1) == len(tasks):
                print(f"  [{idx+1:2d}/82] a={res['a']:2d} s_par={res['s_par']}: status={res['status']:10s} "
                      f"branches={res['branches']:7,d} ({res['secs']:.2f}s)", flush=True)

    non_unsat = [r for r in stage1_results if r["status"] != "INFEASIBLE"]
    print(f"\nStage 1 summary: INFEASIBLE={82 - len(non_unsat)}/82, remaining={[(r['a'], r['s_par'], r['status']) for r in non_unsat]}", flush=True)

    print("\n=== 3. Stage 2: Exact Full-82-Token All-Components Verification on All Remaining Cases ===", flush=True)
    stage2_results = []
    for r in non_unsat:
        r2 = solve_trig_k41_full82(T, ties, r["a"], r["s_par"], tmax=120.0, workers=16)
        stage2_results.append(r2)
        print(f"  FULL82 a={r2['a']:2d} s_par={r2['s_par']}: status={r2['status']:10s} "
              f"branches={r2['branches']:7,d} conflicts={r2['conflicts']:6,d} ({r2['secs']:.2f}s)", flush=True)

    s2_map = {(r["a"], r["s_par"]): r for r in stage2_results}
    final_status = {}
    for r in stage1_results:
        key = (r["a"], r["s_par"])
        final_status[key] = s2_map[key]["status"] if key in s2_map else r["status"]
    n_final_unsat = sum(1 for st in final_status.values() if st == "INFEASIBLE")
    n_final_sat = sum(1 for st in final_status.values() if st in ("OPTIMAL", "FEASIBLE"))
    n_final_unk = sum(1 for st in final_status.values() if st not in ("INFEASIBLE", "OPTIMAL", "FEASIBLE"))
    print(f"\nFINAL EXACT VERDICT: INFEASIBLE={n_final_unsat}/82, SAT={n_final_sat}/82, UNKNOWN={n_final_unk}/82 ({time.time()-t_all:.1f}s)", flush=True)
    assert n_final_unsat == 82, f"Not all 82 cases proved INFEASIBLE: {n_final_unsat}/82"

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_flip.py", EXP_DIR / "hold2_all41_opposite_swaps_exact.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end), common raw1 reset, all nine panels, 60 weak ties only, exposed; ALL 41*82*2^41 = 7,393,116,185,165,824 input-triggered relative opposite-swap ciphers (both pre- and post-rotation) at K<=41",
        algebraic_checks=alg,
        controls=controls,
        summary=dict(
            total_canonical_cases=82,
            total_ciphers_covered="41 * 82 * 2^41 = 7,393,116,185,165,824",
            stage1_infeasible=82 - len(non_unsat),
            stage1_remaining=[(r["a"], r["s_par"], r["status"]) for r in non_unsat],
            stage2_infeasible=sum(1 for r in stage2_results if r["status"] == "INFEASIBLE"),
            final_infeasible=n_final_unsat,
            final_sat=n_final_sat,
            final_unknown=n_final_unk,
            total_secs=round(time.time() - t_all, 2),
        ),
        stage1_results=stage1_results,
        stage2_results=stage2_results,
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
