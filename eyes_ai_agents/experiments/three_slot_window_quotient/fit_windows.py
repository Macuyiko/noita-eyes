import hashlib
import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_tied_recovery"
sys.path.insert(0, str(PREV))

import fit


GROUPS = (("h2", ("E4", "E5"), [1]), ("h3", ("E4", "W4"), [2]),
          ("h23", ("E4", "E5", "W4"), [1, 2]))


def align_deck(record, reference, ties, recipe):
    rename, inverse = {0: 0}, {0: 0}
    word, deck = record["word"], record["deck"]
    for a, b in ties:
        old, new = word[b], reference[a]
        assert recipe[old] == recipe[new]
        assert rename.setdefault(old, new) == new
        assert inverse.setdefault(new, old) == old
    for z in range(3):
        pool = [i for i in range(1, len(recipe)) if recipe[i] == z]
        rename.update(zip((i for i in pool if i not in rename),
                          (i for i in pool if i not in inverse), strict=True))
    renamed = [deck[0]] + [None] * (len(deck) - 1)
    for old, new in rename.items():
        renamed[2 * new + 1:2 * new + 3] = deck[2 * old + 1:2 * old + 3]
    return {"word": [rename[i] for i in word], "deck": renamed}


def solve(name, bodies, recipe, which, known=None):
    model = fit.cp_model.CpModel()
    capacity = [recipe[1:].count(s) for s in range(3)]
    models = {p: fit.network(model, body, capacity, (known[p], recipe, 0) if known else None, p)
              for p, body in bodies.items()}
    for group in which:
        for (p, i), (q, j) in group:
            for a, b in zip(models[p]["types"][i], models[q]["types"][j], strict=True):
                model.add(a == b)
    fit.aligned(model, models, which)
    solver = fit.cp_model.CpSolver()
    solver.parameters.num_search_workers = 1 if known else 16
    solver.parameters.max_time_in_seconds = 15 if known else 75
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = HERE / (name + ".log")
    with log.open("x", encoding="utf-8") as output:
        solver.log_callback = output.write
        status = solver.solve(model)
    row = {"status": solver.status_name(status), "seconds": solver.wall_time,
           "variables": len(model.proto.variables), "constraints": len(model.proto.constraints),
           "log_sha256": fit.sha(log),
           "model_sha256": hashlib.sha256(str(model.proto).encode()).hexdigest()}
    if status in (fit.cp_model.OPTIMAL, fit.cp_model.FEASIBLE):
        charts = {}
        for p, ct in bodies.items():
            spec = models[p]
            anonymous = fit.anchored_chart(fit.pool.actualize(ct, spec["types"], spec["arcs"], solver, None),
                                          capacity)
            names = [iter([i for i in range(1, 41) if recipe[i] == s]) for s in range(3)]
            rename = {0: 0}
            for u in sorted(set(anonymous["word"]) - {0}):
                rename[u] = next(names[anonymous["third"][u]])
            word = [rename[u] for u in anonymous["word"]]
            charts[p] = {"deck": fit.canonical(anonymous, word, recipe), "word": word}
        for group in which:
            (p, _), (q, _) = group[0]
            assert p == "E4"
            assert all(a == p and b == q for (a, _), (b, _) in group)
            charts[q] = align_deck(charts[q], charts[p]["word"], [(i, j) for (_, i), (_, j) in group], recipe)
        for group in which:
            assert all(charts[p]["word"][i] == charts[q]["word"][j] for (p, i), (q, j) in group)
        assert all(fit.deck_word(r["deck"], r["word"], recipe) == bodies[p] for p, r in charts.items())
        row["panels"] = charts
    print(name, row["status"], round(row["seconds"], 2), flush=True)
    return row


def main():
    inputs = {"corpus": fit.CORPUS, "recipe": fit.REFERENCE, "ties": fit.TIES,
              "plant": PREV / "result.json", "fit": PREV / "fit.py", "plan": HERE / "PLAN.md",
              "solver": HERE / "fit_windows.py", "pool": fit.OLD / "pool.py",
              "mirror": fit.OLD / "pool_bidi.py"}
    recipe = fit.read(inputs["recipe"])["recipe"]
    truth = fit.read(inputs["plant"])["cases"][1]["source"]
    rows = fit.read(inputs["corpus"])["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = fit.read(inputs["ties"])["retained"]
    receipt = {"hashes": {p.relative_to(ROOT).as_posix(): fit.sha(p) for p in inputs.values()}, "cases": {}}
    for name, panels, indices in GROUPS:
        expected = {p: truth["bodies"][p] for p in panels}
        which = [[tuple((p, raw - 3) for p, raw in row["cells"]) for row in ties if row["policy"] == k]
                 for k in indices]
        item = receipt["cases"][name] = {"policies": indices}
        item["pinned"] = solve(name + "_pinned", expected, recipe, which, truth["words"])
        assert "panels" in item["pinned"]
        item["blind"] = solve(name + "_blind", expected, recipe, which)
        if "panels" in item["blind"]:
            item["eyes"] = solve(name + "_eyes", {p: rows[p][3:] for p in panels}, recipe, which)
        (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
