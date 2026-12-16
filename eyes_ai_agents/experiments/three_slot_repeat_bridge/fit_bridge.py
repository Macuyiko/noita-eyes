import hashlib
import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_tied_recovery"
sys.path.insert(0, str(PREV))

import fit


def constrain(model, network, a, b, length):
    """Join matching internal chains across the gap by their first-use offsets."""
    types, ins, arcs = (network[key] for key in ("types", "incoming", "arcs"))
    origin = {i: model.new_int_var(0, length, f"repeat_origin_{i}") for i in range(a, b)}
    for i in range(a, b):
        earlier = [flag for p, _, flag in ins[i] if a <= p]
        root = model.new_bool_var(f"repeat_local_root_{i}")
        model.add(root + sum(earlier) == 1)
        model.add(origin[i] == (i - a if i < a + length else length)).only_enforce_if(root)
        for j, flag in ((j, arc) for (j, _), arc in arcs[i].items() if i < j < b):
            model.add(origin[j] == origin[i]).only_enforce_if(flag)
    for k in range(length):
        i, j = a + k, b + k
        for t, u in zip(types[i], types[j], strict=True):
            model.add(t == u)
        inside = [flag for p, _, flag in ins[j] if b <= p]
        incoming = [(p, flag) for p, _, flag in ins[j] if a <= p < b]
        model.add(sum(inside) + sum(flag for _, flag in incoming) + types[j][0] == 1)
        for p, flag in incoming:
            model.add(origin[p] == k).only_enforce_if(flag)
    fit.aligned(model, {"E2": network}, [[(("E2", a+k), ("E2", b+k)) for k in range(length)]])


def solve(tag, body, recipe, interval, known=None):
    model = fit.cp_model.CpModel()
    capacity = [recipe[1:].count(s) for s in range(3)]
    network = fit.network(model, body, capacity, (known, recipe, 0) if known else None, "E2")
    constrain(model, network, *interval)
    sat = fit.cp_model.CpSolver()
    sat.parameters.num_search_workers = 1 if known else 16
    sat.parameters.max_time_in_seconds = 15 if known else 120
    sat.parameters.log_search_progress = True
    sat.parameters.log_to_stdout = False
    log = HERE / (tag + ".log")
    with log.open("x", encoding="utf-8") as out:
        sat.log_callback = out.write
        status = sat.solve(model)
    row = {"status": sat.status_name(status), "seconds": sat.wall_time,
           "variables": len(model.proto.variables), "constraints": len(model.proto.constraints),
           "log_sha256": fit.sha(log),
           "model_sha256": hashlib.sha256(str(model.proto).encode()).hexdigest()}
    if status in (fit.cp_model.OPTIMAL, fit.cp_model.FEASIBLE):
        anonymous = fit.anchored_chart(fit.pool.actualize(body, network["types"], network["arcs"], sat, None),
                                      capacity)
        pools = [iter([u for u in range(1, 41) if recipe[u] == k]) for k in range(3)]
        mapping = {0: 0}
        for u in sorted(set(anonymous["word"]) - {0}):
            mapping[u] = next(pools[anonymous["third"][u]])
        word = [mapping[u] for u in anonymous["word"]]
        deck = fit.canonical(anonymous, word, recipe)
        a, b, length = interval
        assert word[a:a + length] == word[b:b + length]
        assert fit.deck_word(deck, word, recipe) == body
        row["panel"] = {"word": word, "deck": deck}
    print(tag, row["status"], round(row["seconds"], 2), flush=True)
    return row


def main():
    old = PREV / "result.json"
    plant = fit.read(old)["cases"][0]["source"]
    recipe = fit.read(fit.REFERENCE)["recipe"]
    corpus = fit.read(fit.CORPUS)["full"]
    assert sum(map(len, corpus.values())) == 1036
    assert len(corpus["E2"]) == 118
    b = plant["bodies"]["E2"]
    expected = [(("E2", 41+i), ("E2", 76+i)) for i in range(30)]
    assert [tuple(tuple(cell) for cell in row["cells"]) for row in fit.read(fit.TIES)["retained"]
            if row["policy"] == 0] == expected
    interval = (38, 73, 30)
    refs = (old, fit.REFERENCE, fit.CORPUS, fit.TIES, PREV / "fit.py",
            fit.OLD / "pool.py", fit.OLD / "pool_bidi.py", HERE / "PLAN.md", Path(__file__))
    result = {"hashes": {p.relative_to(ROOT).as_posix(): fit.sha(p) for p in refs},
              "source_sha256": plant["sha256"]}
    result["pinned"] = solve("pinned", b, recipe, interval, plant["words"]["E2"])
    assert "panel" in result["pinned"]
    result["blind"] = solve("blind", b, recipe, interval)
    if "panel" in result["blind"]:
        result["eyes"] = solve("eyes", corpus["E2"][3:], recipe, interval)
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
