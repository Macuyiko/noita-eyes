"""Exact feasibility test for the single-rotor progressive XGAK hypothesis.

Model:
  A single fixed 83-cycle V is applied to the ciphertext labels after every
  plaintext symbol.  A plaintext symbol p has a fixed read label s_p at t=0,
  and emits V^t(s_p) at aligned time t.  Thus all observed occurrences
  (c,t) must satisfy V^{-t}(c) in S for one K-element read-label set S.

Equivalently, assign every ciphertext label c a distinct cycle position p_c.
The model exists iff some permutation p_c has
  | { (p_c - t) mod 83 : (c,t) observed } | <= K.

The script is deliberately separate from the core baseline.  It writes a JSON
result and prints CP-SAT search progress to stdout for redirection to a log.
"""
import argparse
import hashlib
import json
import random
import time
from pathlib import Path

from ortools.sat.python import cp_model

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data/corpus.json"
OUTDIR = Path(__file__).resolve().parent
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


def load_rows():
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    return data, data["full"]


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def times_by_symbol(sequences):
    """Sequences are in aligned time order (time 0 is list index 0)."""
    times = {c: set() for c in range(83)}
    for seq in sequences:
        for t, c in enumerate(seq):
            times[c].add(t % 83)
    return times


def body_sequences(rows):
    return [rows[n][1:] for n in NAMES]


def full_sequences(rows):
    return [rows[n] for n in NAMES]


def model_occurrences(times):
    return sum(len(v) for v in times.values())


def make_plaintext_tree(K, rng):
    """Nine body strings over K symbols with the corpus's nested opening tree.

    Pairwise body-LCP structure:
      all root 2; {E1,W1,E2} 24; six-panel group 5;
      {E3,E4,W4,E5} 9; {E4,W4,E5} 20.
    The branch symbols are forced distinct at the branch point.
    """
    # Raw0 plaintext letters, distinct for the raw0-included frame.
    raw0 = list(range(9))
    # Common root and branch symbols.
    root = [20, 21]
    a_branch = 22
    b_common = [23, 24, 25]
    c_word = [26, 27, 28, 29]       # positions 5..8 of B/C
    d_word = [30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 50]  # positions 9..19
    # ensure alphabet size is large enough
    if K < 40:
        # use modulo fallback; branch-point distinctness is rechecked below
        def m(x):
            return x % K
    else:
        def m(x):
            return x
    body_letters = {
        n: [m(x) for x in [20, 21, 22, 23, 24]]
        for n in NAMES
    }
    # E1/W1/E2: first 24 shared. A branch symbol at 2 differs from the B branch
    # symbol, but all three A panels share that A branch symbol.
    a_prefix = [m(x) for x in root] + [m(a_branch)]
    while len(a_prefix) < 24:
        a_prefix.append(rng.randrange(K))
    for n in ("E1", "W1", "E2"):
        body_letters[n] = a_prefix[:]
    # B root six share first five: root[2] + three B common letters.
    b_prefix = [m(x) for x in root + b_common]
    # C group extends to 9 with four distinct C letters.
    c_prefix = b_prefix + [m(x) for x in c_word]
    # D group extends to 20 with ten D letters.
    d_prefix = c_prefix + [m(x) for x in d_word]
    for n in ("W2", "W3", "E3", "E4", "W4", "E5"):
        body_letters[n] = b_prefix[:]
    for n in ("E3", "E4", "W4", "E5"):
        body_letters[n] = c_prefix[:]
    for n in ("E4", "W4", "E5"):
        body_letters[n] = d_prefix[:]
    lengths = {"E1": 98, "W1": 102, "E2": 117, "W2": 101, "E3": 136,
               "W3": 123, "E4": 118, "W4": 119, "E5": 113}
    # Append random suffixes.
    for n in NAMES:
        while len(body_letters[n]) < lengths[n]:
            body_letters[n].append(rng.randrange(K))
    # The four nested branch points are distinct within their cohorts.
    # Ensure A branch symbols at 24 differ pairwise.
    for i, n in enumerate(("E1", "W1", "E2")):
        body_letters[n][24] = (40 + i) % K
    # B branch at 5: W2, W3 and C three-way distinct.
    for n, v in (("W2", 41), ("W3", 42), ("E3", 43), ("E4", 43),
                 ("W4", 43), ("E5", 43)):
        body_letters[n][5] = v % K
    # E3 differs from D at 9; D all share 9 and continue to 20.
    body_letters["E3"][9] = 44 % K
    for n in ("E4", "W4", "E5"):
        body_letters[n][9] = 45 % K
    # D branch at 20 pairwise distinct.
    for n, v in (("E4", 46), ("W4", 47), ("E5", 48)):
        body_letters[n][20] = v % K
    # Recheck constants are distinct modulo K for small K; K>=49 expected.
    return raw0, {n: body_letters[n] for n in NAMES}


def lcp(a, b):
    m = min(len(a), len(b))
    i = 0
    while i < m and a[i] == b[i]:
        i += 1
    return i


def verify_synthetic_tree(full_letters):
    """Check the expected pairwise body LCPs (raw1 onward)."""
    bodies = {n: full_letters[n][1:] for n in NAMES}
    expected = {}
    # Explicit precedence: D (20) before C (9) before B (5) before A (24).
    for i, a in enumerate(NAMES):
        for b in NAMES[i + 1:]:
            if {a, b} <= {"E4", "W4", "E5"}:
                expected[(a, b)] = 20
            elif {a, b} <= {"E3", "E4", "W4", "E5"}:
                expected[(a, b)] = 9
            elif {a, b} <= {"W2", "E3", "W3", "E4", "W4", "E5"}:
                expected[(a, b)] = 5
            elif {a, b} <= {"E1", "W1", "E2"}:
                expected[(a, b)] = 24
            else:
                expected[(a, b)] = 2
    bad = []
    for (a, b), want in expected.items():
        got = lcp(bodies[a], bodies[b])
        if got != want:
            bad.append([a, b, want, got])
    return bad


def plant_cycle_and_set(K, rng):
    S = sorted(rng.sample(range(83), K))
    if K <= 41:
        # Place the K read labels at even cycle positions, so S and V(S) are
        # disjoint and the plant has universal no-doubles.
        slots = [None] * 83
        for i, s in enumerate(S):
            slots[2 * i] = s
        rest = [c for c in range(83) if c not in set(S)]
        rng.shuffle(rest)
        it = iter(rest)
        for i in range(83):
            if slots[i] is None:
                slots[i] = next(it)
        order = slots
    else:
        order = list(range(83))
        rng.shuffle(order)
    # cycle map V: order[i] -> order[i+1]
    V = {order[i]: order[(i + 1) % 83] for i in range(83)}
    return V, S, order


def apply_model(times_plaintext_by_seq, V, S):
    """times_plaintext_by_seq: list of sequences of plaintext indices 0..K-1.
    Returns ciphertext sequences with time 0 at list index 0."""
    st = {p: S[p] for p in range(len(S))}
    out = []
    for seq in times_plaintext_by_seq:
        cur = {s: s for s in range(83)}
        # For each time t, we need V^t(st[p]). Maintain power map iteratively.
        Vt = {s: s for s in range(83)}
        row = []
        for p in seq:
            row.append(Vt[st[p]])
            Vt = {x: V[Vt[x]] for x in range(83)}
        out.append(row)
    return out


def verify_witness(times, p_map, S_set):
    """Return (ok, first_failure). p_map maps label -> cycle position."""
    for c, ts in times.items():
        for t in ts:
            s = (p_map[c] - t) % 83
            if s not in S_set:
                return False, {"label": c, "time": t, "slot": s}
    return True, None


def solve_case(times, K, name, limit, workers, seed):
    model = cp_model.CpModel()
    p = [model.NewIntVar(0, 82, f"p_{c}") for c in range(83)]
    model.AddAllDifferent(p)
    # Cyclic rotation gauge: fix one label's cycle position.
    model.Add(p[0] == 0)
    y = [model.NewBoolVar(f"y_{s}") for s in range(83)]
    model.Add(sum(y) <= K)
    max_occ = max((len(v) for v in times.values()), default=0)
    if max_occ > K:
        return {
            "name": name, "K": K, "status": "INFEASIBLE_PRE",
            "reason": "one label has more distinct time residues than K",
            "max_distinct_time_residues": max_occ,
            "solver_seconds": 0.0, "workers": workers, "seed": seed,
            "branches": 0, "conflicts": 0,
        }
    model.Add(sum(y) >= max_occ)
    for c in range(83):
        for t in sorted(times[c]):
            s = model.NewIntVar(0, 82, f"s_{c}_{t}")
            q = model.NewIntVar(-1, 0, f"q_{c}_{t}")
            model.Add(p[c] - t == s + 83 * q)
            model.AddElement(s, y, 1)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(limit)
    solver.parameters.num_search_workers = int(workers)
    solver.parameters.random_seed = int(seed)
    solver.parameters.log_search_progress = True
    start = time.time()
    status = solver.Solve(model)
    elapsed = time.time() - start
    status_name = solver.StatusName(status)
    result = {
        "name": name, "K": K, "status": status_name,
        "solver_seconds": elapsed, "workers": workers, "seed": seed,
        "branches": solver.NumBranches(), "conflicts": solver.NumConflicts(),
        "model_occurrences": model_occurrences(times),
        "max_distinct_time_residues": max_occ,
    }
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        p_map = {c: int(solver.Value(p[c])) for c in range(83)}
        used = sorted({
            (p_map[c] - t) % 83 for c, ts in times.items() for t in ts
        })
        result["used_slot_count"] = len(used)
        result["p_map"] = p_map
        result["used_slots"] = used
        ok, bad = verify_witness(times, p_map, set(used))
        result["independent_replay"] = ok
        result["first_failure"] = bad
        # Verify p_map is a permutation.
        result["p_is_permutation"] = sorted(p_map.values()) == list(range(83))
        result["slot_count_ok"] = len(used) <= K
    return result


def cyclic_shift_no_doubles(seq, shift):
    if shift % len(seq) == 0:
        return seq
    s = shift % len(seq)
    out = seq[-s:] + seq[:-s]
    # check within-panel adjacent doubles including wrap
    if any(out[i] == out[(i + 1) % len(out)] for i in range(len(out))):
        return None
    return out


def shifted_control_sequences(rows, rng):
    bodies = body_sequences(rows)
    out = []
    offsets = {}
    for n, seq in zip(NAMES, bodies):
        candidates = list(range(len(seq)))
        rng.shuffle(candidates)
        chosen = None
        for sh in candidates:
            cand = cyclic_shift_no_doubles(seq, sh)
            if cand is not None:
                chosen = cand
                offsets[n] = sh
                break
        if chosen is None:
            # fallback: keep this panel and record zero
            chosen = seq
            offsets[n] = 0
        out.append(chosen)
    return out, offsets


def synthetic_plant(K, seed):
    rng = random.Random(seed)
    raw0, body = make_plaintext_tree(K, rng)
    # Raw0 letters distinct and body templates; full letter sequences.
    full_letters = {}
    for i, n in enumerate(NAMES):
        full_letters[n] = [raw0[i]] + body[n]
    bad = verify_synthetic_tree(full_letters)
    if bad:
        raise ValueError(f"synthetic tree mismatch: {bad[:8]}")
    # Pick a planted model whose ciphertext has no within-panel doubles.
    for attempt in range(10000):
        V, S, order = plant_cycle_and_set(K, rng)
        # Frame A uses body time 0; Frame B uses raw time 0.
        A = apply_model([body[n] for n in NAMES], V, S)
        B = apply_model([full_letters[n] for n in NAMES], V, S)
        ok_a = all(all(seq[i] != seq[i + 1] for i in range(len(seq) - 1)) for seq in A)
        ok_b = all(all(seq[i] != seq[i + 1] for i in range(len(seq) - 1)) for seq in B)
        if ok_a and ok_b:
            # Independently verify that the planted V/S generates both frames.
            inv = {v: k for k, v in V.items()}
            def check_plant(seqs):
                for seq in seqs:
                    for t, c in enumerate(seq):
                        x = c
                        for _ in range(t % 83):
                            x = inv[x]
                        if x not in S:
                            return False
                return True
            return {
                "seed": seed, "K": K, "attempts": attempt + 1,
                "V_cycle": order,
                "V": {str(k): v for k, v in V.items()},
                "S": S,
                "A": A, "B": B,
                "raw0_distinct": len(set(raw0)) == 9,
                "tree_bad": bad,
                "plant_replay_A": check_plant(A),
                "plant_replay_B": check_plant(B),
            }
    raise RuntimeError("could not find no-double synthetic plant")


def times_from_sequences(seqs):
    # Already aligned sequences; times start at 0.
    return times_by_symbol(seqs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["controls", "target", "all"], required=True)
    ap.add_argument("--limit", type=float, default=120.0)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--seed", type=int, default=2310)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    rows = load_rows()[1]
    out = {
        "input_corpus_sha256": sha256_file(CORPUS),
        "code_sha256": sha256_file(Path(__file__)),
        "protocol_sha256": sha256_file(OUTDIR / "PROTOCOL.md"),
        "limit_seconds": args.limit, "workers": args.workers, "seed": args.seed,
        "cases": [],
    }
    if args.mode in ("controls", "all"):
        # Tiny unsatisfiable K=1 case: two distinct symbols at the same time.
        tiny_times = {c: set() for c in range(83)}
        tiny_times[0].add(0)
        tiny_times[1].add(0)
        out["cases"].append(solve_case(
            tiny_times, 1, "tiny_K1_two_symbols_t0", args.limit, args.workers, args.seed
        ))
        # Positive synthetic plant with the corpus opening tree.
        plant = synthetic_plant(37, 2311001)
        # Keep the plant data small enough but store all for replay.
        out["plant_header"] = {
            "K": plant["K"], "seed": plant["seed"], "attempts": plant["attempts"],
            "raw0_distinct": plant["raw0_distinct"], "tree_bad": plant["tree_bad"],
            "S": plant["S"],
            "V_cycle": plant["V_cycle"],
            "plant_replay_A": plant["plant_replay_A"],
            "plant_replay_B": plant["plant_replay_B"],
        }
        A_times = times_from_sequences(plant["A"])
        B_times = times_from_sequences(plant["B"])
        out["cases"].append(solve_case(
            A_times, plant["K"], "plant_A_K37", args.limit, args.workers, args.seed
        ))
        out["cases"].append(solve_case(
            B_times, plant["K"], "plant_B_K37", args.limit, args.workers, args.seed
        ))
    if args.mode in ("target", "all"):
        body = body_sequences(rows)
        full = full_sequences(rows)
        out["cases"].append(solve_case(
            times_from_sequences(body), 37, "target_A_raw0_external_K37",
            args.limit, args.workers, args.seed
        ))
        a_result = out["cases"][-1]
        if a_result["status"] in ("OPTIMAL", "FEASIBLE"):
            out["cases"].append(solve_case(
                times_from_sequences(full), 37, "target_B_raw0_included_K37",
                args.limit, args.workers, args.seed
            ))
            # If A is feasible and has a witness, check smaller natural K.
            for K in (29, 27, 26):
                out["cases"].append(solve_case(
                    times_from_sequences(body), K, f"target_A_K{K}",
                    args.limit, args.workers, args.seed
                ))
        else:
            out["note"] = "Frame A infeasible or unknown; Frame B not run by protocol."
        # Structural controls: independent panel-specific cyclic shifts.
        for ci, cs in enumerate((2311101, 2311102), 1):
            ctrl, offsets = shifted_control_sequences(rows, random.Random(cs))
            out.setdefault("structural_controls", []).append({
                "case": f"panel_shift_{ci}", "seed": cs, "offsets": offsets,
            })
            out["cases"].append(solve_case(
                times_from_sequences(ctrl), 37,
                f"control_panel_shift_{ci}_K37",
                args.limit, args.workers, args.seed
            ))
    outpath = Path(args.out) if args.out else OUTDIR / (
        "controls.json" if args.mode == "controls" else
        "target.json" if args.mode == "target" else "all.json"
    )
    outpath.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"WROTE {outpath}")
    for case in out["cases"]:
        print(case["name"], case["status"], case["K"], case.get("solver_seconds"),
              case.get("branches"), case.get("conflicts"))


if __name__ == "__main__":
    main()
