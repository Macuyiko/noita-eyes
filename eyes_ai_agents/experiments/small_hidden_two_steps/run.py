import hashlib
import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/small_hidden_wheel/result.json"
Q = 83


def fit(copies, groups, seconds, pair=None, width=23):
    model = cp_model.CpModel()
    labels = sorted(set().union(*map(set, copies)))
    chart = {c: model.new_int_var(0, Q - 1, f"q{c}") for c in labels}
    model.add_all_different(chart.values())
    model.add(chart[copies[0][0]] == 0)

    def modular(expression, rhs):
        wrap = model.new_int_var(-3, 3, "")
        model.add(expression == rhs + Q * wrap)

    for i, j in itertools.combinations(range(len(copies)), 2):
        if groups[i] == groups[j]:
            for t in range(1, min(len(copies[i]), len(copies[j]))):
                modular(chart[copies[i][t]] - chart[copies[j][t]]
                        - chart[copies[i][0]] + chart[copies[j][0]], 0)
    representatives = [groups.index(h) for h in sorted(set(groups))]
    bits = {h: [model.new_bool_var(f"step{h}_{t}") for t in range(len(copies[i]) - 1)]
            for h, i in enumerate(representatives)}
    for t in range(3, 15):
        model.add(bits[groups[0]][t] == bits[groups[4]][t])

    inputs = None
    if pair is not None:
        inputs = [model.new_int_var(0, width - 1, f"p{t}") for t in range(23)]
        model.add_all_different(inputs)
    for h, i in enumerate(representatives):
        if h == 0 and pair is None:
            continue
        for t, bit in enumerate(bits[h]):
            difference = chart[copies[i][t + 1]] - chart[copies[i][t]]
            if pair is None:
                difference -= chart[copies[0][t + 1]] - chart[copies[0][t]]
                modular(difference, bit - bits[0][t])
            else:
                modular(difference + inputs[t] - inputs[t + 1], pair[0] + (pair[1] - pair[0]) * bit)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 16
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = []
    solver.log_callback = log.append
    status = solver.solve(model)
    record = {"status": solver.status_name(status), "seconds": solver.wall_time,
              "branches": solver.num_branches, "conflicts": solver.num_conflicts,
              "active_search": any("Starting search" in line for line in log),
              "log": "".join(log), "witness": None}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        found = {c: solver.value(v) for c, v in chart.items()}
        found.update(zip(sorted(set(range(Q)) - found.keys()), sorted(set(range(Q)) - set(found.values()))))
        data = {"chart": found, "bits": {h: [solver.value(bit) for bit in row] for h, row in bits.items()}}
        if inputs is not None:
            data["inputs"] = [solver.value(p) for p in inputs]
        record["witness"] = data
    return record


def make_plant(pair):
    rng = random.Random(1079)
    groups = (0, 0, 1, 0, 2)
    anchor = [5, 11, 52, 70, (5 + pair[1] - pair[0]) % Q]
    inputs = rng.sample(range(23), 23)
    chart = rng.sample(range(Q), Q)
    bits = [[rng.randrange(2) for _ in range(23)] for _ in range(3)]
    bits[0][0:3] = [1, 0, 0]
    bits[2][0:3] = [0, 0, 0]
    bits[2][3:16] = bits[0][3:16]
    copies = [[] for _ in groups]
    for i, group in enumerate(groups):
        x = anchor[i]
        for t, p in enumerate(inputs[:(16 if i == 4 else 23)]):
            copies[i].append(chart[(x + p) % Q])
            x = (x + pair[bits[group][t]]) % Q
    assert copies[0][0] != copies[4][0] and copies[0][3:16] == copies[4][3:16]
    return copies, groups


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    previous = PRIOR.read_bytes()
    data = json.loads(previous)
    assert data["corpus_sha256"] == hashlib.sha256(raw).hexdigest()
    copies = [full[panel][start:end] for panel, start, end in data["spans"]]
    groups = [tuple(row["groups"]) for row in data["outcomes"]
              if max(row["groups"]) == 2 and row["collision"] is None]
    pair = (41, 42)
    plant, plant_groups = make_plant(pair)
    control = fit(plant, plant_groups, 10, pair)
    print("plant", control["status"], control["active_search"], flush=True)
    necessary = []
    for partition in groups:
        test = fit(copies, partition, 5)
        necessary.append([partition, test])
        print("normalized", partition, test["status"], test["active_search"], flush=True)
    # Only cases compatible in the broader test are tried with the
    # adjacent strides and a distinct selector for every aligned tick.
    physical = []
    if control["witness"]:
        for partition, test in necessary:
            if test["witness"]:
                found = fit(copies, partition, 10, pair)
                physical.append([partition, found])
                print("physical", partition, found["status"], found["active_search"], flush=True)
                if found["witness"]:
                    break
    result = {"corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "partition_sha256": hashlib.sha256(previous).hexdigest(),
              "normalized": necessary, "physical": physical, "physical_pair": pair,
              "control": {"copies": plant, "groups": plant_groups, "fit": control},
              "spans": data["spans"], "prior_exposure": True,
              "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
