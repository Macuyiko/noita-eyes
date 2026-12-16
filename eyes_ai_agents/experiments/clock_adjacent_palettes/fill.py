"""Complete the earliest 234-phase Eyes schedules into bijective 37-input rows."""
import hashlib
import json
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
WIDTH = 37


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fill(rows, period, offsets):
    assert period % 2 == 0
    observed = [set() for _ in range(period)]
    for row, offset in zip(rows, offsets, strict=True):
        for t, value in enumerate(row):
            observed[(t + offset) % period].add(value)
    model = cp_model.CpModel()
    bank = [model.new_bool_var(f"bank_{x}") for x in range(83)]
    candidates = []
    for p, forced in enumerate(observed):
        neighbors = observed[p-1] | observed[(p+1) % period]
        assert not forced & neighbors
        available = sorted(set(range(83)) - forced - neighbors)
        candidates.append(available)
        model.add(sum(bank[x] if p % 2 else ~bank[x] for x in available) >= WIDTH - len(forced))
    model.add(sum(bank) == 42)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = 15
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = []
    solver.log_callback = log.append
    status = solver.solve(model)
    out = {"status": solver.status_name(status), "stats": solver.response_stats()}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        banks = [int(solver.value(b)) for b in bank]
        palettes = []
        for p, (forced, available) in enumerate(zip(observed, candidates, strict=True)):
            optional = [x for x in available if banks[x] == p % 2]
            palettes.append(sorted(forced | set(optional[:WIDTH-len(forced)])))
        assert all(len(palette) == WIDTH for palette in palettes)
        key = {"palettes": palettes, "offsets": offsets}
        inputs = [[palettes[(offset + t) % period].index(c) for t, c in enumerate(row)]
                  for row, offset in zip(rows, offsets, strict=True)]
        out.update(key=key, inputs=inputs, key_sha256=sha(json.dumps(key, sort_keys=True).encode()))
    return out, "\n".join(log)


def main():
    result_bytes = (HERE / "result.json").read_bytes()
    result = json.loads(result_bytes)
    fills = {}
    for cut in range(2):
        case = result["cases"][f"eyes-{cut}"]
        full = case["full"]
        out, log = fill(case["rows"], full["first_fit"], full["outcomes"][-1]["offsets"])
        (HERE / f"fill-{cut}.log").write_text(log, encoding="utf-8")
        print(cut, out["status"])
        fills[str(cut)] = out
    (HERE / "fills.json").write_text(json.dumps(dict(result_sha256=sha(result_bytes),
                                    producer_sha256=sha(Path(__file__).read_bytes()),
                                    cases=fills), indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
