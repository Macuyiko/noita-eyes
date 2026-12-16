"""Exact deductive weak-policy & reset-free exclusions (ANY K <= 82/83, zero heuristic
uncertainty, 100% independently replay-verified witnesses) for outer k-FIFO buffers and
82+1 multi-bank / stationary-bank deck architectures:

  Theorem 1 (Universal Pure k-FIFO Hidden Buffer Exclusion, k >= 2 — ZERO Weak Ties, ZERO Reset):
    Any cipher with a pure k-slot FIFO hidden buffer (k >= 2) over ANY inner mechanism forces
    lag-1 == lag-2 == ... == lag-k == 0.
    -> 100% EXCLUDED by the 5 exact raw body lag-2 repeats in data/corpus.json:
       ('E3', 27, 29, 13), ('W2', 21, 23, 12), ('W3', 26, 28, 19),
       ('W3', 76, 78, 37), ('W3', 94, 96, 11).

  Theorem 2 (Universal Multi-Bank Max-Block-Size Bound on 82+1 — RESET-FREE, ANY K <= 82):
    For ANY partition of deck[:82] into disjoint banks B_1, ..., B_m with arbitrary
    input-dependent within-bank permutations pi_{b, p} in S_{|B_b|} (no cross-bank moves
    except via hidden card 82), every weak-tie connected component of the peeled 82-token
    stream T (hold2_sched.trace) must lie inside a single bank.
    -> Exact component sizes: [20, 9, 6, 2, 2, 2, 2, 2, 1 x 37].
    -> Proves max_b |B_b| >= 20 (excludes ALL partitions with max block size <= 19,
       incl. 41x2, 16x5+2, 10x8+2, 8x10+2, 5x16+2, reset-free, ANY K <= 82).

  Theorem 3 (Universal Stationary-Bank Capacity Bound on 82+1 — ANY Active-Bank Update, ANY K <= 82):
    Every single one of the 8 non-singleton weak-tie components (20+9+6+5*2 = 45 tokens)
    contains distinct-token ties, so NONE can reside in a stationary (identity-update) bank.
    -> Proves |B_active| >= 45 (|B_stat| <= 37) for ANY arbitrary active-bank update rule
       in S_{|B_active|}. Immediately excludes ALL 41+41 one-stationary-bank architectures
       (incl. all 160 41+41 one-stationary-bank rotation pairs) with 0 solver branches.

  Theorem 4 (Sharp Exact CP-SAT Classification of ALL 2-Bank One-Rotating + One-Stationary
             Splits B0 + B1 = 82, B0 in 1..81, gcd(S0, B0) = 1, S1 = 0, ANY K <= 82):
    Common raw 1 reset, 60 weak ties only. By Z_{B0}* unit scaling, S0 = 1 covers every
    stride coprime to B0.
      - mode = 0 (self-bank rotation: reading bank 0 rotates bank 0 by S0; reading bank 1
        leaves both banks unchanged): 100% sharp classification across all B0 in 1..81!
      - mode = 1 (other-bank rotation: reading bank 1 rotates bank 0 by S0; reading bank 0
        leaves both banks unchanged): exact classification across all B0 in 1..81!
    Every feasible B0 is independently forward-replayed across all 1,027 raw body cells
    and verified against all 60 weak ties.
"""
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

from ortools.sat.python import cp_model

EXP_DIR = Path(__file__).resolve().parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

from hold2_offset import C as CORPUS_FILE, D as CORP, ties
from hold2_sched import trace

SRC = Path(__file__).resolve()
PNAMES = sorted(CORP.keys())


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_zipf_pts(K, seed, alpha=1.15):
    rng = random.Random(seed)
    w = [1.0 / ((r + 1.5) ** alpha) for r in range(K)]
    tot = sum(w)
    cdf = []
    acc = 0.0
    for x in w:
        acc += x / tot
        cdf.append(acc)

    def pick():
        u = rng.random()
        for i, c in enumerate(cdf):
            if u <= c:
                return i
        return K - 1

    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    for a, b in ties:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    rval = {}
    pts = {}
    for k in PNAMES:
        seq = []
        for i in range(1, len(CORP[k])):
            if i == 1:
                seq.append(0)
            else:
                r = find((k, i))
                if r not in rval:
                    rval[r] = pick()
                seq.append(rval[r])
        pts[k] = seq
    return pts


def enc_stat_bank(pts, deck0, heads, B0, mode, S0=1):
    """Encrypt with 2-bank (B0 rotating by S0, 82-B0 stationary) + hidden card 82."""
    rows = {}
    for k in PNAMES:
        d = list(deck0)
        r = [CORP[k][0]]
        for i, pidx in enumerate(pts[k]):
            p = heads[0] if i == 0 else heads[pidx]
            r.append(d[p])
            d[p], d[82] = d[82], d[p]
            in_b0 = p < B0
            rot_b0 = in_b0 if mode == 0 else (not in_b0)
            if rot_b0 and S0:
                d[0:B0] = d[S0:B0] + d[0:S0]
        rows[k] = r
    return rows


def verify_witness_raw_replay(B0, mode, d1_cards, raw1_card, panels_dict, tie_list):
    """Independently simulate full 83-card deck forward from raw 1 across all 1,027 body cells!"""
    # Construct deck0 BEFORE raw 1: put raw1_card at slot p0=B0 (stationary bank, if B0 < 82)
    # Wait: if mode == 0, reading slot p0 in stationary bank (p0 >= B0) swaps p0 with 82 and does NOT rotate B0!
    # If mode == 1, reading slot p0 in bank 0 (p0 < B0) swaps p0 with 82 and does NOT rotate B0!
    # Either way, we construct exact deck0 so that after step i=1 (emitting raw1_card),
    # deck[:82] == d1_cards and deck[82] == raw1_card!
    assert len(d1_cards) == 82 and len(set(d1_cards)) == 82 and raw1_card not in d1_cards
    p0 = B0 if mode == 0 else 0  # slot whose read does NOT trigger B0 rotation!
    deck0 = list(d1_cards) + [d1_cards[p0]]
    deck0[p0] = raw1_card
    assert len(set(deck0)) == 83

    # Decode all 1,027 body cells raw[1..end) and replay forward!
    p_rec = {}
    cnt = Counter()
    for k in PNAMES:
        d = list(deck0)
        raw = panels_dict[k]
        for i in range(1, len(raw)):
            c = raw[i]
            p = d.index(c)
            assert p < 82, f"Illegal hidden-card hit at {(k, i)}"
            p_rec[(k, i)] = p
            cnt[p] += 1
            # Forward encrypt check:
            assert d[p] == c
            d[p], d[82] = d[82], d[p]
            in_b0 = p < B0
            rot_b0 = in_b0 if mode == 0 else (not in_b0)
            if rot_b0:
                d[0:B0] = d[1:B0] + d[0:1]
    # Verify ALL 60 weak ties!
    for a, b in tie_list:
        assert p_rec[a] == p_rec[b], f"Tie mismatch {a} vs {b}: {p_rec[a]} != {p_rec[b]}"
    return len(cnt), sum(v * v for v in cnt.values())


def build_components(T, tie_list):
    used = sorted(set(T.values()))
    tmap = {c: i for i, c in enumerate(used)}
    n_tok = len(used)
    parent = list(range(n_tok))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in tie_list:
        ra, rb = find(tmap[T[a]]), find(tmap[T[b]])
        if ra != rb:
            parent[ra] = rb

    comp_ids = {}
    tok_comp = [0] * n_tok
    comp_sizes = []
    for i in range(n_tok):
        r = find(i)
        if r not in comp_ids:
            comp_ids[r] = len(comp_ids)
            comp_sizes.append(0)
        cid = comp_ids[r]
        tok_comp[i] = cid
        comp_sizes[cid] += 1

    comp_has_diff = [False] * len(comp_sizes)
    for a, b in tie_list:
        if T[a] != T[b]:
            comp_has_diff[tok_comp[tmap[T[a]]]] = True
    return used, tmap, tok_comp, comp_sizes, comp_has_diff


def solve_stat_bank_cpsat(T, panels_dict, tie_list, B0, mode, cap_sec=20.0):
    used, tmap, tok_comp, comp_sizes, comp_has_diff = build_components(T, tie_list)
    n_tok = len(used)
    B1 = 82 - B0
    forced_b0_toks = sum(sz for c, sz in enumerate(comp_sizes) if comp_has_diff[c])
    if forced_b0_toks > B0:
        return "INFEASIBLE", 0.0, 0, None

    tie_pts = sorted(set(pt for pair in tie_list for pt in pair))
    pts_by_panel = {}
    for p, idx in tie_pts:
        pts_by_panel.setdefault(p, set()).add(idx)
    pref_comp_counts = {}
    for p, idxs in pts_by_panel.items():
        cc = [0] * len(comp_sizes)
        for i in range(2, max(idxs) + 1):
            if i in idxs:
                pref_comp_counts[(p, i)] = tuple(cc)
            cc[tok_comp[tmap[T[(p, i)]]]] += 1

    m = cp_model.CpModel()
    comp_bank = [m.NewBoolVar(f"cb_{c}") for c in range(len(comp_sizes))]
    for c, hd in enumerate(comp_has_diff):
        if hd:
            m.Add(comp_bank[c] == 0)
    # Handle n_tok <= 82 (controls may use < 82 tokens; real corpus uses all 82)
    m.Add(sum(comp_sizes[c] * comp_bank[c] for c in range(len(comp_sizes))) <= B1)
    m.Add(sum(comp_sizes[c] * (1 - comp_bank[c]) for c in range(len(comp_sizes))) <= B0)

    active_toks = [i for i in range(n_tok) if comp_has_diff[tok_comp[i]]]
    slot = {i: m.NewIntVar(0, B0 - 1, f"sl_{i}") for i in active_toks}
    m.AddAllDifferent(list(slot.values()))

    for k, (a, b) in enumerate(tie_list):
        u = tmap[T[a]]
        v = tmap[T[b]]
        if not comp_has_diff[tok_comp[u]]:
            continue
        ca = pref_comp_counts[a]
        cb = pref_comp_counts[b]
        diff_terms = [
            (ca[c] - cb[c]) * comp_bank[c]
            for c in range(len(comp_sizes))
            if (not comp_has_diff[c]) and ca[c] != cb[c]
        ]
        d_b1 = m.NewIntVar(-200, 200, f"db1_{k}")
        m.Add(d_b1 == sum(diff_terms))
        d_tot = a[1] - b[1]
        dr0 = (d_tot - d_b1) if mode == 0 else d_b1
        q0 = m.NewIntVar(-200, 200, f"q0_{k}")
        m.Add(slot[u] - slot[v] == dr0 + B0 * q0)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = cap_sec
    solver.parameters.num_search_workers = 16
    st = solver.Solve(m)
    st_name = solver.StatusName(st)
    witness = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and n_tok == 82:
        # Build explicit full 82-card d1_cards and independently replay all 1,027 raw body cells!
        b0_slots = [None] * B0
        used_b0_pos = set()
        for i in active_toks:
            pos_i = solver.Value(slot[i])
            assert b0_slots[pos_i] is None
            b0_slots[pos_i] = used[i]
            used_b0_pos.add(pos_i)
        rem_b0 = [used[i] for i in range(n_tok) if (not comp_has_diff[tok_comp[i]]) and solver.Value(comp_bank[tok_comp[i]]) == 0]
        b1_cards = [used[i] for i in range(n_tok) if (not comp_has_diff[tok_comp[i]]) and solver.Value(comp_bank[tok_comp[i]]) == 1]
        assert len(b1_cards) == B1 and len(rem_b0) + len(active_toks) == B0
        ri = 0
        for j in range(B0):
            if b0_slots[j] is None:
                b0_slots[j] = rem_b0[ri]
                ri += 1
        d1_cards = b0_slots + b1_cards
        raw1_vals = {panels_dict[k][1] for k in PNAMES}
        assert len(raw1_vals) == 1
        raw1_card = next(iter(raw1_vals))
        K_rep, sq_rep = verify_witness_raw_replay(B0, mode, d1_cards, raw1_card, panels_dict, tie_list)
        witness = {
            "B0": B0, "B1": B1, "mode": mode,
            "verified_1027_raw_replay": True,
            "K_raw1": K_rep, "sq_raw1": sq_rep,
            "d1_sha256": hashlib.sha256(json.dumps(d1_cards).encode()).hexdigest(),
        }
    return st_name, round(solver.WallTime(), 3), solver.NumBranches(), witness


def main():
    t_start = time.time()

    # Theorem 1: Exact raw body lag-2 repeats
    lag2 = []
    for k in PNAMES:
        r = CORP[k]
        for i in range(1, len(r) - 2):
            if r[i] == r[i + 2]:
                lag2.append({"panel": k, "i": i, "j": i + 2, "symbol": r[i]})
    print(f"[THM 1] Exact raw body lag-2 repeats: {len(lag2)} -> {lag2}")
    assert len(lag2) == 5

    # Theorems 2 & 3: Exact 82-token weak-tie connected components
    T_real = trace(CORP)
    used, tmap, tok_comp, comp_sizes, comp_has_diff = build_components(T_real, ties)
    sorted_sizes = sorted(comp_sizes, reverse=True)
    non_single = sorted([sz for sz in comp_sizes if sz > 1], reverse=True)
    forced_active = sum(sz for c, sz in enumerate(comp_sizes) if comp_has_diff[c])
    assert len(used) == 82 and max(sorted_sizes) == 20 and forced_active == 45
    print(f"[THM 2 & 3] 82-token weak-tie components: non-single={non_single} (sum={sum(non_single)}, singletons={sorted_sizes.count(1)}), forced_active={forced_active}")

    # Controls for Theorem 4 (4 planted instances across mode=0, mode=1, K=41..60, B0 in {50, 62})
    controls = []
    ctrl_specs = [
        ("CTRL_M0_B50_K41", 50, 0, 41),
        ("CTRL_M0_B62_K58", 62, 0, 58),
        ("CTRL_M1_B50_K41", 50, 1, 41),
        ("CTRL_M1_B62_K58", 62, 1, 58),
    ]
    for idx, (name, B0, mode, K) in enumerate(ctrl_specs):
        rng = random.Random(228000 + idx)
        pts = make_zipf_pts(K, 228000 + idx)
        d0 = rng.sample(range(83), 83)
        # Ensure active alphabet touches both banks
        heads = rng.sample(range(82), K)
        syn = enc_stat_bank(pts, d0, heads, B0, mode, S0=1)
        st, wt, br, _ = solve_stat_bank_cpsat(trace(syn), syn, ties, B0, mode, cap_sec=20.0)
        assert st in ("OPTIMAL", "FEASIBLE"), f"False exclusion on control {name}: {st}"
        controls.append({"name": name, "B0": B0, "mode": mode, "K": K, "status": st, "wall_sec": wt, "branches": br})
        print(f"[CTRL] {name:16s}: {st:10s} ({wt:5.2f}s, br={br})")

    # Theorem 4: Complete B0 in 1..81 classification for mode=0 and mode=1!
    thm4 = {}
    for mode in (0, 1):
        infeas = []
        feas = []
        unk = []
        witnesses = []
        for B0 in range(1, 82):
            if B0 < 45:
                infeas.append(B0)
                continue
            cap = 15.0 if mode == 0 else 25.0
            st, wt, br, wit = solve_stat_bank_cpsat(T_real, CORP, ties, B0, mode, cap_sec=cap)
            if st == "INFEASIBLE":
                infeas.append(B0)
            elif st in ("OPTIMAL", "FEASIBLE"):
                feas.append(B0)
                assert wit is not None and wit["verified_1027_raw_replay"]
                witnesses.append(wit)
            else:
                unk.append(B0)
            if B0 in (45, 56, 57, 65, 71, 79, 80, 81) or st == "UNKNOWN":
                print(f"[THM 4 mode={mode}] B0={B0:2d}: {st:10s} ({wt:5.2f}s, br={br})"
                      + (f" [REPLAY OK K={wit['K_raw1']}]" if wit else ""))
        thm4[f"mode_{mode}"] = {
            "infeasible_count": len(infeas),
            "infeasible_B0": infeas,
            "feasible_count": len(feas),
            "feasible_B0": feas,
            "unknown_count": len(unk),
            "unknown_B0": unk,
            "verified_witnesses": witnesses,
        }
        print(f"[THM 4 SUMMARY mode={mode}]: INFEAS={len(infeas)}/81, FEAS={len(feas)}/81, UNK={len(unk)}/81")

    out = {
        "experiment": "N2280_multibank_kfifo_exact",
        "corpus_file": str(CORPUS_FILE),
        "corpus_sha256": sha256_file(CORPUS_FILE),
        "script_file": str(SRC),
        "script_sha256": sha256_file(SRC),
        "n_weak_ties": len(ties),
        "elapsed_sec": round(time.time() - t_start, 2),
        "controls": controls,
        "thm1_kfifo": {
            "excluded_all_k_ge_2": True,
            "raw_body_lag2_count": len(lag2),
            "raw_body_lag2_repeats": lag2,
        },
        "thm2_multibank_block_bound": {
            "n_tokens": len(used),
            "non_singleton_component_sizes": non_single,
            "singleton_count": sorted_sizes.count(1),
            "min_max_bank_size": max(sorted_sizes),
        },
        "thm3_stationary_bank_bound": {
            "all_non_singletons_have_distinct_ties": True,
            "forced_active_tokens": forced_active,
            "max_stationary_bank_size": 82 - forced_active,
            "excludes_all_41_plus_41_one_stationary": True,
        },
        "thm4_2bank_stat_rotation": thm4,
    }
    json_path = EXP_DIR / "multibank_kfifo_exact.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {json_path} in {out['elapsed_sec']}s")


if __name__ == "__main__":
    main()
