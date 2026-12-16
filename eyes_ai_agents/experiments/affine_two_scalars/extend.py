import hashlib
import itertools
import json
import random
import runpy
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER = ROOT / "experiments/affine_multicopy/check.py"
Q = 83
SPANS = (("W1", 34, 57), ("W1", 64, 87), ("E2", 39, 62), ("E2", 74, 97), ("E1", 34, 50))


def chart_fit(copies, geometry, profile):
    a, b, c, d = geometry
    model = cp_model.CpModel()
    used = set().union(*(set(copy) for copy in copies))
    chart = {label: model.new_int_var(0, Q - 1, str(label)) for label in sorted(used)}
    model.add_all_different(chart.values())
    model.add(chart[copies[0][3]] == 0)

    def put(terms, labels, rhs=0):
        bounded = [(w + Q // 2) % Q - Q // 2 for w in terms]
        limit = sum(map(abs, bounded)) + 1
        quotient = model.new_int_var(-limit, limit, "")
        model.add(sum(w * chart[label] for w, label in zip(bounded, labels)) == rhs + Q * quotient)

    scale = 1
    for i, row in enumerate(zip(*copies[:4])):
        if i < 3:
            five = (*row, copies[4][i])
            put((a + c - 1, -a, 1, 0, -c), five)
            put((b + d - 1, -b, 0, 1, -d), five)
        elif i < 16:
            for other, rhs in zip(row[1:], (scale, a * scale % Q, b * scale % Q)):
                put((-1, 1), (row[0], other), rhs)
            if i < 15:
                scale = scale * profile[i - 3] % Q
        else:
            put((d * (a - 1) - c * (b - 1), c * b - d * a, d, -c), row)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 0.5
    solver.parameters.num_search_workers = 16
    phase = solver.solve(model)
    if phase not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return solver.status_name(phase), None
    selected = {label: solver.value(var) for label, var in chart.items()}
    selected.update(zip(sorted(set(range(Q)) - selected.keys()), sorted(set(range(Q)) - set(selected.values()))))
    return solver.status_name(phase), selected


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    copies = [full[panel][start:end] for panel, start, end in SPANS]
    prior = (HERE / "result.json").read_bytes()
    eligible = [(scales, pair[:2]) for scales, status, pair in json.loads(prior)["schedules"] if status == "fit"]
    # Predetermine a small joint mix of geometries, with the first six
    # chart shapes at the lowest tested nonidentity scale included.
    rng = random.Random(1073)
    variants = [(1, -1), (1, 1), (0, 1), (1, 0)]
    branch_sequence = list(itertools.product(eligible[:6], variants))
    branch_sequence += [(rng.choice(eligible), rng.choice(variants)) for _ in range(128)]
    helper = runpy.run_path(str(HELPER))
    geometry = (2, 3, 1, -1)
    plant = helper["make_plant"](geometry)
    # Construct a known compatible local case restricted to identity.
    for i in range(3, 16):
        base = (i * 11) % Q
        for copy, difference in zip(plant, (0, 1, 2, 3, 0)):
            copy[i] = (base + difference) % Q
    # Use literal chart at the boundary cells of this control as well.
    for i in [0, 1, 2, *range(16, 23)]:
        for copy, difference in zip(plant, (0, 4, 11, 9, 3)):
            if i < len(copy):
                copy[i] = (i * 11 + difference) % Q
    calibration, plant_chart = chart_fit(plant, geometry, [1] * 12)
    assert plant_chart
    helper["verify_replay"](plant, geometry, plant_chart)
    used = set()
    attempts = []
    witness = None
    for (scales, (a, b)), (c, d) in branch_sequence:
        shape = (a, b, c, d)
        branch = tuple(scales), shape
        if branch in used:
            continue
        used.add(branch)
        status, chart = chart_fit(copies, shape, scales)
        attempts.append([shape, scales, status])
        if chart is not None:
            key = helper["verify_replay"](copies, shape, chart)
            assert [A[0] for A, _ in key["updates"][3:15]] == [[s, 0] for s in scales]
            witness = {"shape": shape, "scales": scales, "chart": chart, "replay_key": key}
            break
    receipt = {
        "corpus_sha256": hashlib.sha256(data).hexdigest(),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "tail_sha256": hashlib.sha256(prior).hexdigest(),
        "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
        "windows": SPANS, "coordinates": "zero-based, header-inclusive, half-open",
        "prior_exposure": True, "control": calibration, "attempts": attempts, "witness": witness,
    }
    (HERE / "extension.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(calibration, len(attempts), witness and (witness["shape"], witness["scales"]))


if __name__ == "__main__":
    main()
