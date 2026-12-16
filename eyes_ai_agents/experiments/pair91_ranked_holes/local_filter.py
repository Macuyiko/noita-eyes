import hashlib
import itertools
import json
import runpy
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER = ROOT / "experiments/pivot_local_order/run.py"


def select_windows(panels):
    windows = []
    for panel, seq in panels.items():
        for start in range(1, len(seq)):
            for end in range(start + 2, min(start + 5, len(seq) - 1)):
                if seq[start] == seq[end]:
                    windows.append((panel, start, end + 2, seq[start:end + 2]))
    return windows


def main():
    source = (ROOT / "data/corpus.json").read_bytes()
    panels = json.loads(source)["full"]
    assert sum(map(len, panels.values())) == 1036
    keys = runpy.run_path(str(HELPER))
    feasible, normalize, replay = (keys[key] for key in ("feasible", "normalize", "replay"))
    all_rows = list(itertools.combinations(range(14), 2))
    modes = {"lex": all_rows, "colex": sorted(all_rows, key=lambda item: item[::-1])}
    target = select_windows(panels)
    results = {}
    for mode, pairs in modes.items():
        model = cp_model.CpModel()
        skips = [model.new_int_var(0, 8, f"skip{i}") for i in range(83)]
        for a, b in zip(skips, skips[1:]):
            model.add(a <= b)
        receipts = []
        for panel, start, end, values in target:
            labels = sorted(set(values))
            forbidden = []
            for offsets in itertools.combinations_with_replacement(range(9), len(labels)):
                edges = dict(zip(labels, (pairs[label + n] for label, n in zip(labels, offsets))))
                word = normalize(edges[v] for v in values)
                entry = feasible(word)
                if entry is None:
                    forbidden.append(offsets)
                else:
                    assert replay(entry, word)
            if forbidden:
                model.add_forbidden_assignments([skips[label] for label in labels], forbidden)
                receipts.append([panel, start, end, labels, forbidden])
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 16
        solver.parameters.max_time_in_seconds = 10
        status = solver.solve(model)
        chart = None
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            chart = [label + solver.value(value) for label, value in enumerate(skips)]
            for _, _, _, values in target:
                word = normalize(pairs[chart[v]] for v in values)
                assert replay(feasible(word), word)
        results[mode] = {"status": solver.status_name(status), "chart": chart, "window_cuts": receipts}
        print(mode, len(target), len(receipts), sum(len(item[-1]) for item in receipts),
              solver.status_name(status), flush=True)
    receipt = {"corpus_sha256": hashlib.sha256(source).hexdigest(),
               "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
               "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "coordinates": "zero-based, header-inclusive, half-open",
               "prior_exposure": True, "windows": target, "results": results}
    (HERE / "local.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
