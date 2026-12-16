"""Exact full 82-token alphabet optimization for swapped-order opposite swap:
emit -> swap(p, 82) -> rot(S) -> swap(p, (p + 41) % 82) under the 60 weak ties.

Model:
  Common reset at raw 1, all nine exposed panels in data/corpus.json, raw
  zero-based header-inclusive [1, end) (1,027 body cells), 60 repeat-supported
  weak ties only (no language, class, layout, or extra alignment assumptions).
  Differs from N2260/N2261/N2262 solely by swapping the order of the rotation
  and the opposite-slot swap:
    1. Emit c = deck[p]
    2. Swap deck[p], deck[82]
    3. Rotate deck[:82] left by S
    4. Swap deck[p], deck[(p + 41) % 82]

Exact algebra:
  - At S = 0, step 3 is the identity, reducing to N2261 S = 0 (impossible at any K).
  - At S = 41, (p + 41) mod 41 == p mod 41, so every card stays in its opposite pair
    modulo 41; the N2261 three-token weak-tie chain (tokens 44, 49, 46 at W1[41],
    E2[46], W1[71]) excludes S = 41 at any K.
  - For any nonzero S != 41, unit scaling u in Z_82* maps all 40 odd strides to
    S = 1 and all 40 even strides to S = 2 while fixing D = 41.
  - In scaled co-rotating coordinates (u = S^{-1} mod 41), each token x keeps a
    constant residue R[x] mod 41, and reading x flips the opposite pair sitting at
    residue (R[x] + 1) mod 41 (instead of R[x] as in N2262).
  - Hence token x's parity at (k, i) is determined by the prior visit parity of the
    two tokens y satisfying R[y] == (R[x] - 1) mod 41.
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

from hold2_offset import C, D as CORP, T, file as RELATIONS_FILE, residues, ties, trace

SRC = Path(__file__).resolve()


def encrypt_postrot_panel(deck0, pt, D_val, S_val):
    d = list(deck0)
    out = []
    for p in pt:
        out.append(d[p])
        d[p], d[82] = d[82], d[p]
        if S_val:
            d[:82] = d[S_val:82] + d[:S_val]
        q = (p + D_val) % 82
        d[p], d[q] = d[q], d[p]
    return out


def verify_full_1027_postrot(corp_dict, tie_list, deck0, pt_by_panel, D_val, S_val):
    used = set()
    for k, row in corp_dict.items():
        pt = pt_by_panel[k]
        assert len(pt) == len(row) - 1
        ct = encrypt_postrot_panel(deck0, pt, D_val, S_val)
        assert ct == row[1:], f"{k} ciphertext mismatch!"
        used.update(pt)
    for (k1, i1), (k2, i2) in tie_list:
        assert pt_by_panel[k1][i1 - 1] == pt_by_panel[k2][i2 - 1]
    return len(used)


def solve_postrot_20comp_lb(tok_map, tie_list, S_val, tmax=60.0):
    """Fast exact lower bound from the single 20-token weak-tie component X (analog of N2261)."""
    t0 = time.time()
    s_par = S_val & 1
    X, H = residues(tok_map, tie_list)
    other = sorted(set(tok_map.values()) - set(X))
    by_res = defaultdict(list)
    for x, r in X.items():
        by_res[r].append(x)

    m = cp.CpModel()
    # For each residue r that precedes some x in X (i.e. (r + 1) % 41 in by_res),
    # assign exactly 2 tokens (already-known members of X at r, plus remaining from `other`).
    needed_prev = sorted({(r - 1) % 41 for r in by_res})
    assign = {}
    used_other = defaultdict(list)
    for rp in needed_prev:
        known = by_res.get(rp, [])
        need_k = 2 - len(known)
        if need_k > 0:
            opts = []
            for y in other:
                v = m.new_bool_var("")
                assign[(rp, y)] = v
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
            rp = (X[x] - 1) % 41
            known_p = by_res.get(rp, [])
            flp_known = sum(seen[k][y] & 1 for y in known_p)
            flp_unk = [assign[(rp, y)] for y in other if (rp, y) in assign and (seen[k][y] & 1)]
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
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)
    return dict(
        S=S_val,
        status=solver.status_name(st),
        lb=float(solver.best_objective_bound),
        opt=(int(round(solver.objective_value)) if st in (cp.OPTIMAL, cp.FEASIBLE) else None),
        branches=int(solver.num_branches),
        secs=round(time.time() - t0, 3),
    )


def solve_postrot_full82(tok_map, corp_dict, tie_list, S_val, K_lb_hint=41, K_cap=82, tmax=120.0, plant_check=None):
    t0 = time.time()
    s_par = S_val & 1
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
            a = q.popleft()
            for b, d in adj[a]:
                w = (rel_res[a] + d) % 41
                if b in comp_id:
                    if rel_res[b] != w:
                        return {"status": "RESIDUE_CONFLICT"}
                else:
                    comp_id[b] = cid
                    rel_res[b] = w
                    q.append(b)
                    mem.append(b)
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
    if plant_check is None:
        m.add(ind[(comps[0][0], 0)] == 1)

    for cid, mem in enumerate(comps):
        r0 = mem[0]
        o0 = rel_res[r0]
        for x in mem[1:]:
            d = (rel_res[x] - o0) % 41
            for r in range(41):
                m.add(ind[(x, (r + d) % 41)] == ind[(r0, r)])

    prev_tok = {}
    for x in all_toks:
        for y in all_toks:
            if x == y:
                continue
            if comp_id[x] == comp_id[y]:
                if (rel_res[x] - rel_res[y]) % 41 == 1:
                    prev_tok[(x, y)] = m.new_constant(1)
            else:
                v = m.new_bool_var("")
                prev_tok[(x, y)] = v
                for r in range(41):
                    m.add(ind[(x, r)] + ind[(y, (r - 1) % 41)] - 1 <= v)
        m.add(sum(prev_tok[(x, y)] for y in all_toks if (x, y) in prev_tok) == 2)
    for y in all_toks:
        m.add(sum(prev_tok[(x, y)] for x in all_toks if (x, y) in prev_tok) == 2)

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
        q_terms = [prev_tok[(x, y)] for y in all_toks if (x, y) in prev_tok and (sb[y] & 1)]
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

    if plant_check is not None:
        init_pos1, exp_heads = plant_check
        inv_s = pow(S_val, -1, 41)
        for x in all_toks:
            r_true = (init_pos1[x] * inv_s + 2) % 41
            m.add(ind[(x, r_true)] == 1)
            m.add(side[x] == (init_pos1[x] & 1))
        m.add(sum(used_head.values()) <= len(exp_heads))

    total_heads = sum(used_head.values())
    m.add(total_heads >= K_lb_hint)
    m.add(total_heads <= K_cap)
    m.minimize(total_heads)

    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = tmax
    st = solver.solve(m)

    out = dict(
        S=S_val,
        s_par=s_par,
        status=solver.status_name(st),
        lb=float(solver.best_objective_bound),
        branches=int(solver.num_branches),
        secs=round(time.time() - t0, 3),
    )
    if st in (cp.OPTIMAL, cp.FEASIBLE):
        sym1 = next(iter(corp_dict.values()))[1]
        pos1 = {}
        for x in all_toks:
            rx = next(r for r in range(41) if solver.value(ind[(x, r)]))
            sx = int(solver.value(side[x]))
            r41 = ((rx - 2) * S_val) % 41
            pos1[x] = r41 if (r41 % 2 == sx) else (r41 + 41)
        assert len(set(pos1.values())) == 82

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
                d[:82] = d[S_val:82] + d[:S_val]
                q = (p + 41) % 82
                d[p], d[q] = d[q], d[p]
            pt_from2[k] = seq_p

        # Invert step raw 1: unswap(p1, p1+41) -> unrot(S) -> unswap(p1, 82)
        p1 = min(used_from2)
        d0 = d1[:]
        q1 = (p1 + 41) % 82
        d0[p1], d0[q1] = d0[q1], d0[p1]
        d0[:82] = d0[82 - S_val : 82] + d0[: 82 - S_val]
        d0[p1], d0[82] = d0[82], d0[p1]
        assert d0[p1] == sym1

        pt_full = {k: [p1] + seq for k, seq in pt_from2.items()}
        k_replay = verify_full_1027_postrot(corp_dict, tie_list, d0, pt_full, 41, S_val)
        assert k_replay == len(used_from2) == int(round(solver.objective_value))
        out.update(
            K_witness=k_replay,
            replay_1027_ok=True,
            deck0_sha256=hashlib.sha256(bytes(d0)).hexdigest(),
            deck0=d0,
            raw1_head=p1,
            used_heads=sorted(used_from2),
        )
    return out


def run_planted_control(S_val, K_plant=46):
    rng = random.Random(2271000 + S_val * 100 + K_plant)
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
            d[:82] = d[S_val:82] + d[:S_val]
            q = (p + 41) % 82
            d[p], d[q] = d[q], d[p]
            if i == 1:
                init_pos1 = {v: t for t, v in enumerate(d[:82])}
            else:
                pedges.append(((k, i), groups.setdefault(p, (k, i))))
        rows[k] = r
    tr = trace(rows)
    res_p = solve_postrot_full82(tr, rows, pedges, S_val, K_lb_hint=1, K_cap=K_plant, tmax=30.0, plant_check=(init_pos1, heads))
    res_b = solve_postrot_full82(tr, rows, pedges, S_val, K_lb_hint=1, K_cap=K_plant, tmax=30.0, plant_check=None)
    assert res_p["status"] == "OPTIMAL" and res_p["replay_1027_ok"]
    assert res_b["status"] == "OPTIMAL" and res_b["replay_1027_ok"] and res_b["K_witness"] <= K_plant
    return dict(
        S=S_val, K_plant=K_plant,
        key_sha256=hashlib.sha256(bytes(deck0 + heads + [S_val])).hexdigest(),
        pinned_secs=res_p["secs"], blind_K=res_b["K_witness"], blind_secs=res_b["secs"],
    )


def main():
    print("=== 1. Planted Controls (pinned + blind recovery, S in {1, 2, 27, 54}) ===", flush=True)
    controls = [run_planted_control(s, 46) for s in (1, 2, 27, 54)]
    for c in controls:
        print("  CTRL:", c, flush=True)

    print("\n=== 2. Exact 20-Token Component Lower Bounds (analog of N2261) ===", flush=True)
    lb_odd = solve_postrot_20comp_lb(T, ties, S_val=1, tmax=60.0)
    lb_even = solve_postrot_20comp_lb(T, ties, S_val=2, tmax=60.0)
    print("  20-comp S_odd  (S=1):", lb_odd, flush=True)
    print("  20-comp S_even (S=2):", lb_even, flush=True)

    print("\n=== 3. Exact Full 82-Token Physical Model (S=1 odd, S=2 even) ===", flush=True)
    full_odd = solve_postrot_full82(T, CORP, ties, S_val=1, K_lb_hint=int(lb_odd["lb"]), K_cap=82, tmax=120.0)
    print("  Full82 S_odd  (S=1):", {k: v for k, v in full_odd.items() if k not in ("deck0", "used_heads")}, flush=True)
    full_even = solve_postrot_full82(T, CORP, ties, S_val=2, K_lb_hint=int(lb_even["lb"]), K_cap=82, tmax=120.0)
    print("  Full82 S_even (S=2):", {k: v for k, v in full_even.items() if k not in ("deck0", "used_heads")}, flush=True)

    paths = [C, RELATIONS_FILE, SRC, EXP_DIR / "hold2_offset.py", EXP_DIR / "hold2_flip.py", EXP_DIR / "hold2_flip_full82.py"]
    payload = dict(
        scope="raw zero-based header-inclusive [1,end), common raw1 reset, all nine panels (1,027 body cells), 60 weak ties only, exposed",
        controls=controls,
        comp20_lb=dict(S1_odd=lb_odd, S2_even=lb_even),
        full82=dict(S1_odd=full_odd, S2_even=full_even),
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    )
    out_json = SRC.with_suffix(".json")
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {out_json}", flush=True)


if __name__ == "__main__":
    main()
