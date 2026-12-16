"""Independent one-hot SAT formulation of the single-rotor feasibility model."""
import argparse
import json
import random
import sys
import threading
import time
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

sys.path.insert(0, str(Path(__file__).resolve().parent))
from feasibility import (  # noqa: E402
    CORPUS, NAMES, OUTDIR, body_sequences, full_sequences, load_rows,
    sha256_file, synthetic_plant, times_by_symbol, times_from_sequences,
    verify_witness,
)


def xvar(c, v):
    return 1 + c * 83 + v


def yvar(s):
    return 1 + 83 * 83 + s


def make_cnf(times, K, add_atmost=True):
    clauses = []
    # Each label chooses one cycle position.
    for c in range(83):
        vs = [xvar(c, v) for v in range(83)]
        clauses.append(vs)
        for i in range(83):
            for j in range(i + 1, 83):
                clauses.append([-vs[i], -vs[j]])
    # Each cycle position is chosen by one label.
    for v in range(83):
        cs = [xvar(c, v) for c in range(83)]
        clauses.append(cs)
        for i in range(83):
            for j in range(i + 1, 83):
                clauses.append([-cs[i], -cs[j]])
    # Cyclic rotation gauge.
    clauses.append([xvar(0, 0)])
    for c in range(83):
        for t in sorted(times[c]):
            for v in range(83):
                clauses.append([-xvar(c, v), yvar((v - t) % 83)])
    if add_atmost:
        cnf = CardEnc.atmost(
            [yvar(s) for s in range(83)], bound=K, top_id=6972,
            encoding=EncType.seqcounter,
        )
        clauses.extend(cnf.clauses)
    return clauses


def solve(times, K, name, limit, seed, proof=False):
    t0 = time.time()
    clauses = make_cnf(times, K, add_atmost=True)
    build = time.time() - t0
    solver = Cadical195(bootstrap_with=clauses, use_timer=True, with_proof=proof)
    timed_out = {"value": False}

    def interrupt():
        timed_out["value"] = True
        try:
            solver.interrupt()
        except NotImplementedError:
            pass

    timer = threading.Timer(float(limit), interrupt)
    timer.start()
    start = time.time()
    status = solver.solve_limited(expect_interrupt=True)
    elapsed = time.time() - start
    timer.cancel()
    stats = {}
    for key in ("conflicts", "decisions", "propagations", "restarts"):
        try:
            stats[key] = getattr(solver, key)()
        except Exception:
            pass
    out = {
        "name": name, "K": K, "status": (
            "SAT" if status is True else "UNSAT" if status is False
            else "UNKNOWN_INTERRUPTED" if timed_out["value"] else "UNKNOWN"
        ),
        "limit_seconds": limit, "build_seconds": build,
        "solve_seconds": elapsed, "clauses": len(clauses),
        "workers": 1, "seed": seed, "solver": "Cadical195",
        "stats": stats,
    }
    if proof:
        cnf_path = OUTDIR / f"{name}.cnf"
        maxvar = max(abs(lit) for clause in clauses for lit in clause)
        with cnf_path.open("w", encoding="ascii", newline="\n") as fh:
            fh.write(f"p cnf {maxvar} {len(clauses)}\n")
            for clause in clauses:
                fh.write(" ".join(str(lit) for lit in clause) + " 0\n")
        out["cnf_path"] = str(cnf_path.relative_to(Path(__file__).resolve().parents[2]))
        out["cnf_sha256"] = sha256_file(cnf_path)
    if status is True:
        model = set(v for v in solver.get_model() if v > 0)
        p_map = {}
        for c in range(83):
            vals = [v for v in range(83) if xvar(c, v) in model]
            if len(vals) != 1:
                out["model_error"] = f"label {c} positions {vals}"
                break
            p_map[c] = vals[0]
        else:
            used = sorted({(p_map[c] - t) % 83 for c, ts in times.items() for t in ts})
            out["p_map"] = p_map
            out["used_slots"] = used
            out["used_slot_count"] = len(used)
            ok, bad = verify_witness(times, p_map, set(used))
            out["independent_replay"] = ok
            out["first_failure"] = bad
            out["p_is_permutation"] = sorted(p_map.values()) == list(range(83))
            out["slot_count_ok"] = len(used) <= K
            out["y_vars_true"] = [s for s in range(83) if yvar(s) in model]
    if proof and status is False:
        try:
            proof_text = "\n".join(solver.get_proof())
            out["proof_length"] = len(proof_text)
            out["proof_sha256"] = __import__("hashlib").sha256(
                proof_text.encode("utf-8")
            ).hexdigest()
            proof_path = OUTDIR / f"{name}.drat"
            proof_path.write_text(proof_text + "\n", encoding="utf-8")
            out["proof_path"] = str(proof_path.relative_to(Path(__file__).resolve().parents[2]))
        except Exception as exc:
            out["proof_error"] = repr(exc)
    solver.delete()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["controls", "target", "all"], required=True)
    ap.add_argument("--limit", type=float, default=120.0)
    ap.add_argument("--seed", type=int, default=2310)
    ap.add_argument("--proof", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    rows = load_rows()[1]
    out = {
        "input_corpus_sha256": sha256_file(CORPUS),
        "code_sha256": sha256_file(Path(__file__)),
        "feasibility_code_sha256": sha256_file(OUTDIR / "feasibility.py"),
        "protocol_sha256": sha256_file(OUTDIR / "PROTOCOL.md"),
        "limit_seconds": args.limit, "seed": args.seed,
        "cases": [],
    }
    if args.mode in ("controls", "all"):
        # Tiny impossible K=1: two distinct symbols at time 0.
        tiny = {c: set() for c in range(83)}
        tiny[0].add(0)
        tiny[1].add(0)
        out["cases"].append(solve(tiny, 1, "sat_tiny_K1", args.limit, args.seed, args.proof))
        plant = synthetic_plant(37, 2311001)
        out["plant_header"] = {
            "K": 37, "seed": 2311001, "attempts": plant["attempts"],
            "plant_replay_A": plant["plant_replay_A"],
            "plant_replay_B": plant["plant_replay_B"],
            "tree_bad": plant["tree_bad"],
        }
        out["cases"].append(solve(
            times_from_sequences(plant["A"]), 37, "sat_plant_A_K37",
            args.limit, args.seed, args.proof,
        ))
        out["cases"].append(solve(
            times_from_sequences(plant["B"]), 37, "sat_plant_B_K37",
            args.limit, args.seed, args.proof,
        ))
    if args.mode in ("target", "all"):
        body = body_sequences(rows)
        full = full_sequences(rows)
        A = solve(
            times_from_sequences(body), 37, "sat_target_A_K37",
            args.limit, args.seed, args.proof,
        )
        out["cases"].append(A)
        if A["status"] == "SAT":
            out["cases"].append(solve(
                times_from_sequences(full), 37, "sat_target_B_K37",
                args.limit, args.seed, args.proof,
            ))
            for K in (29, 27, 26):
                out["cases"].append(solve(
                    times_from_sequences(body), K, f"sat_target_A_K{K}",
                    args.limit, args.seed, args.proof,
                ))
        elif A["status"] == "UNSAT":
            out["note"] = "Frame A UNSAT; Frame B and smaller K not run."
        # Structural controls, generated by the same deterministic procedure.
        from feasibility import shifted_control_sequences
        for ci, cs in enumerate((2311101, 2311102), 1):
            ctrl, offsets = shifted_control_sequences(rows, random.Random(cs))
            out.setdefault("structural_controls", []).append({
                "case": f"panel_shift_{ci}", "seed": cs, "offsets": offsets,
            })
            out["cases"].append(solve(
                times_from_sequences(ctrl), 37,
                f"sat_control_panel_shift_{ci}_K37",
                args.limit, args.seed, args.proof,
            ))
    outpath = Path(args.out) if args.out else OUTDIR / (
        "sat_controls.json" if args.mode == "controls" else
        "sat_target.json" if args.mode == "target" else "sat_all.json"
    )
    outpath.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"WROTE {outpath}")
    for case in out["cases"]:
        print(case["name"], case["status"], case["K"], case.get("solve_seconds"),
              case.get("clauses"))


if __name__ == "__main__":
    main()
