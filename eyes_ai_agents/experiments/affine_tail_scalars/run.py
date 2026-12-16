import hashlib
import json
import runpy
from itertools import product
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = ROOT / "experiments/affine_multicopy/check.py"
Q = 83
SPANS = (("W1", 34, 57), ("W1", 64, 87), ("E2", 39, 62), ("E2", 74, 97), ("E1", 34, 50))
TAIL_START = 3
TAIL_END = 16


def fit(copies, schedule, seconds):
    # The four full copies and half copy use N1071's fixed affine geometry.
    labels = sorted(set().union(*map(set, copies)))
    model = cp_model.CpModel()
    chart = {label: model.new_int_var(0, Q - 1, f"q{label}") for label in labels}
    model.add_all_different(chart.values())
    tail = list(zip(*copies))[:TAIL_END][TAIL_START:]
    model.add(chart[tail[0][0]] == 0)
    model.add(chart[tail[0][1]] == 1)

    def equation(terms, labels, rhs=0):
        limit = sum(map(abs, terms)) + 1
        quotient = model.new_int_var(-limit, limit, "")
        model.add(sum(weight * chart[label] for weight, label in zip(terms, labels)) == rhs + Q * quotient)

    ratio = 1
    for i, row in enumerate(tail):
        equation((-1, 1), row[:2], ratio)
        equation((-1, 1), (row[0], row[2]), 2 * ratio % Q)
        equation((-1, 1), (row[0], row[3]), 3 * ratio % Q)
        assert row[0] == row[4]
        if i < len(schedule):
            ratio = ratio * schedule[i] % Q
    for row in list(zip(*copies))[:TAIL_START]:
        equation((2, -2, 1, 0, -1), row)
        equation((1, -3, 0, 1, 1), row)
    for row in list(zip(*copies[:4]))[TAIL_END:]:
        equation((-3, 5, -1, -1), row)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 16
    status = solver.solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return solver.status_name(status), None
    found = {label: solver.value(value) for label, value in chart.items()}
    found.update(zip(sorted(set(range(Q)) - found.keys()), sorted(set(range(Q)) - set(found.values()))))
    return solver.status_name(status), found


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(corpus)["full"]
    assert sum(map(len, full.values())) == 1036
    copies = [full[name][start:end] for name, start, end in SPANS]
    tail = list(zip(*copies))[:TAIL_END][TAIL_START:]
    assert all(len(set(row[:4])) == 4 and row[0] == row[4] for row in tail)
    assert copies[0][2] != copies[4][2]
    repeats = [(i, j) for i, row in enumerate(tail) for j in range(i + 1, len(tail)) if row == tail[j]]
    assert repeats == [(3, 10), (5, 8), (7, 11)]
    maps = [{row[0]: row[j] for row in tail} for j in (1, 2)]
    first, second = maps
    assert (first[19], second[19], first[second[19]], second[first[19]]) == (13, 49, 9, 63)

    verify = runpy.run_path(str(PREVIOUS))["verify_replay"]
    # A known chart on the same topology of steps verifies physical replay
    # and chart solving with the multiplier restricted to a single value.
    plant = [[] for _ in SPANS]
    for tick in range(23):
        s, t, base = (1, 0, 9 * tick)
        if tick < TAIL_START or tick >= TAIL_END:
            s, t = (tick + 2, 3)
        for copy, delta in zip(plant, (0, s, 2 * s + t, 3 * s - t, t)):
            copy.append((base + delta) % Q)
    plant[-1] = plant[-1][:TAIL_END]
    control, chart = fit(plant, [1] * 12, 5)
    if chart is not None:
        verify(plant, (2, 3, 1, -1), chart)

    # Test the simplest two-scalar case first. Only profiles with the correct
    # multiplicative returns at the equal tuples can support the hypothesis.
    profiles = [
        schedule for schedule in product((1, Q - 1), repeat=12)
        if Q - 1 in schedule and all(schedule[i:j].count(Q - 1) % 2 == 0 for i, j in repeats)
    ]
    profiles.sort(key=lambda schedule: (schedule.count(Q - 1), schedule))
    attempts = []
    witness = None
    graph_receipt = (HERE / "proofs.json").read_bytes()
    graph_result = json.loads(graph_receipt)
    assert graph_result["corpus_sha256"] == hashlib.sha256(corpus).hexdigest()
    # Second stage covers only the prechecked non-sign schedules. Restrict
    # this witness search to the original fixed geometry and 64 profiles.
    candidates = [
        tuple(profile)
        for _, profiles_for_scale in graph_result["identity_pair_proofs"].values()
        for profile in profiles_for_scale
    ]
    for schedule in [*profiles[:64], *candidates[:64]]:
        status, chart = fit(copies, schedule, 1)
        attempts.append([schedule, status])
        if chart is not None:
            key = verify(copies, (2, 3, 1, -1), chart)
            assert [A[0] for A, _ in key["updates"][TAIL_START:TAIL_END - 1]] == [[r, 0] for r in schedule]
            witness = {"chart": chart, "schedule": schedule, "replay_key": key}
            break
    result = {"corpus_sha256": hashlib.sha256(corpus).hexdigest(), "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "replay_helper_sha256": hashlib.sha256(PREVIOUS.read_bytes()).hexdigest(),
              "graph_receipt_sha256": hashlib.sha256(graph_receipt).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open", "spans": SPANS, "prior_exposure": True,
              "constant_scale_plant": control, "repeat_offsets_in_tail": repeats, "eligible_sign_profiles": len(profiles),
              "attempts": attempts, "witness": witness}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(control, len(profiles), len(attempts), "witness", witness and witness["schedule"])


if __name__ == "__main__":
    main()
