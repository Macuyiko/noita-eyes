import hashlib
import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORBIT_DATA = ROOT / "experiments/keyed_digit_quotient/reduction.json"
SIZE_DATA = ROOT / "experiments/keyed_digit_buckets/size_orbits.json"
BRIDGE = ROOT / "experiments/last_eye_bucket_crossings/result.json"


def canonical_groups(values):
    seen = {}
    return [seen.setdefault(v, len(seen)) for v in values]


def solve(maps, pairs, budget, supplied=None):
    model = cp_model.CpModel()
    groups = [model.new_int_var(0, min(i, 20), f"group{i}") for i in range(84)]
    largest = groups[0]
    for i in range(1, 84):
        model.add(groups[i] <= 1 + largest)
        if i < 83:
            nxt = model.new_int_var(0, min(i, 20), f"seen{i}")
            model.add_max_equality(nxt, (largest, groups[i]))
            largest = nxt
    membership = [[] for _ in range(21)]
    for i, color in enumerate(groups):
        options = []
        for j in range(min(20, i) + 1):
            belongs = model.new_bool_var(f"contains{i}_{j}")
            model.add(color == j).only_enforce_if(belongs)
            membership[j].append(belongs)
            options.append(belongs)
        model.add_exactly_one(options)
    for block in membership:
        model.add(sum(block) == 4)
    for x, y in pairs:
        model.add(groups[x] != groups[y])
    for i, action in enumerate(maps):
        images = [model.new_int_var(0, 20, f"map{i}_{j}") for j in range(21)]
        model.add_all_different(images)
        for a, b in action.items():
            model.add_element(groups[a], images, groups[b])
    if supplied is not None:
        for q, val in zip(groups, canonical_groups(supplied), strict=True):
            model.add(q == val)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = budget
    solver.parameters.num_search_workers = 16
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    solver.log_callback = logs.append
    status = solver.solve(model)
    witness = None
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        witness = [solver.value(g) for g in groups]
    return {"status": solver.status_name(status), "seconds": solver.wall_time,
            "branches": solver.num_branches, "conflicts": solver.num_conflicts,
            "search": any("Starting search" in row for row in logs),
            "log": "\n".join(logs), "witness": witness}


def plant(maps):
    rng = random.Random(108600)
    labels = rng.sample(range(84), 84)
    bins = [labels[i:i + 4] for i in range(0, 84, 4)]
    hidden = next(b for b in bins if 83 in b)
    others = [b for b in bins if b is not hidden]
    groups = [next(i for i, row in enumerate(bins) if c in row) for c in range(84)]
    outputs = []
    for old in maps:
        action = dict(zip(hidden, hidden))
        for before, after in zip(others, rng.sample(others, len(others))):
            action.update(zip(before, rng.sample(after, 4)))
        outputs.append({x: action[x] for x in old})
    return outputs, groups


def build_spans(raw, specs, cross, trim):
    p, i, q, j, n, _ = cross
    specs = [*specs, (p, i, q, j, n)]
    result = []
    for a, x, b, y, d in specs:
        pairs = list(zip(raw[a][x + trim:x + d], raw[b][y + trim:y + d], strict=True))
        table = dict(pairs)
        assert len(table) == len(set(table.values())) and all(table[l] == r for l, r in pairs)
        result.append(table)
    return result


def forbidden_pairs(maps):
    # Pair-graph components carry a single equality truth value.
    # Equalities in any component containing a connected set of more
    # than four labels must all be false.
    pairs = list(itertools.combinations(range(83), 2))
    eqs = {p: set() for p in pairs}
    for f in maps:
        for p in itertools.combinations(sorted(f), 2):
            image = tuple(sorted(map(f.__getitem__, p)))
            eqs[p].add(image)
            eqs[image].add(p)
    handled = set()
    blocked = []
    for pair in pairs:
        if pair in handled:
            continue
        pending = [pair]
        orbit = {pair}
        while pending:
            nxt = eqs[pending.pop()] - orbit
            orbit |= nxt
            pending.extend(nxt)
        handled |= orbit
        groups = [{k} for k in range(83)]
        for x, y in orbit:
            union = groups[x] | groups[y]
            if len(union) > 4:
                blocked.extend(sorted(orbit))
                break
            for c in union:
                groups[c] = union
    return blocked


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    size_data, bridge_data = SIZE_DATA.read_bytes(), BRIDGE.read_bytes()
    base, br = json.loads(size_data), json.loads(bridge_data)
    assert base["corpus_sha256"] == br["corpus_sha256"] == sha(raw)
    bridge = br["target"]["deranged"]["any"][1][0]
    full_maps = build_spans(rows, base["spans"], bridge, 0)
    controls, actual = plant(full_maps)
    known = solve(controls, forbidden_pairs(controls), 5, supplied=actual)
    assert known["witness"] == canonical_groups(actual)
    blind = solve(controls, forbidden_pairs(controls), 15)
    print("plant blind", blind["status"], blind["search"], blind["branches"], flush=True)
    results = {}
    for name, trim in (("full", 0), ("trim", 1)):
        maps = build_spans(rows, base["spans"], bridge, trim)
        no = forbidden_pairs(maps)
        result = solve(maps, no, 20)
        print(name, len(no), result["status"], result["search"], result["branches"], flush=True)
        results[name] = {"forbidden_pairs": len(no), "fit": result}
    receipt = {"corpus_sha256": sha(raw), "size_sha256": sha(size_data), "bridge_sha256": sha(bridge_data),
               "code_sha256": sha(Path(__file__).read_bytes()),
               "synthetic": {"maps": controls, "hidden_group_key": actual, "known": known, "blind": blind},
               "target": results, "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True}
    (HERE / "fit84.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
