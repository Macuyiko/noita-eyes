import itertools
import json
import re
import runpy

from fit_bridge import HERE, PREV, ROOT, constrain, fit

helpers = runpy.run_path(str(PREV / "check.py"))
check_set, read, sha = (helpers[name] for name in ("check_set", "read", "sha"))


def tiny():
    tested = accepted = 0
    for a, b, length in ((1, 4, 2), (1, 3, 2), (0, 4, 2)):
        for word in itertools.product(range(3), repeat=6):
            model = fit.cp_model.CpModel()
            types = [[model.new_constant(int(x == u)) for u in range(4)] for x in word]
            incoming = [[] for _ in word]
            arcs = [{} for _ in word]
            for i, x in enumerate(word):
                if x:
                    j = next((k for k in range(i + 1, len(word)) if word[k] == x), len(word))
                    flag = model.new_constant(1)
                    arcs[i][j, x] = flag
                    if j < len(word):
                        incoming[j].append((i, x, flag))
            constrain(model, {"types": types, "incoming": incoming, "arcs": arcs}, a, b, length)
            sat = fit.cp_model.CpSolver()
            sat.parameters.num_search_workers = 1
            status = sat.solve(model)
            assert status in (fit.cp_model.OPTIMAL, fit.cp_model.INFEASIBLE)
            answer = status == fit.cp_model.OPTIMAL
            assert answer == (word[a:a + length] == word[b:b + length]), (word, a, b, length)
            tested += 1
            accepted += answer
    return {"tested": tested, "accepted": accepted}


def main():
    source = HERE / "result.json"
    outcome = read(source)
    for path, digest in outcome["hashes"].items():
        assert sha(ROOT / path) == digest
    control = read(PREV / "result.json")["cases"][0]["source"]
    assert outcome["source_sha256"] == control["sha256"]
    recipe = read(fit.REFERENCE)["recipe"]
    original = {"E2": {"deck": control["decks"]["E2"], "word": control["words"]["E2"]}}
    check_set(original, recipe, control["bodies"], [0])
    assert ("eyes" in outcome) == ("panel" in outcome["blind"])
    runs = {}
    for tag in ("pinned", "blind", "eyes"):
        if tag not in outcome:
            runs[tag] = {"status": "UNRUN"}
            continue
        trial = outcome[tag]
        log = HERE / (tag + ".log")
        assert sha(log) == trial["log_sha256"]
        native = log.read_text(encoding="utf-8")
        assert re.findall(r"^status: (\w+)", native, re.M) == [trial["status"]]
        launch = re.search(r"Starting search at ([\d.]+)s with (\d+) workers", native)
        runs[tag] = {"status": trial["status"], "search_start_s": float(launch[1]) if launch else None,
                     "workers": int(launch[2]) if launch else None}
        if "panel" in trial:
            body = (control["bodies"] if tag != "eyes"
                    else {"E2": read(fit.CORPUS)["full"]["E2"][3:]})
            runs[tag].update(check_set({"E2": trial["panel"]}, recipe, body, [0]))
    receipt = {"status": "PASS", "result_sha256": sha(source), "cases": runs, "tiny": tiny()}
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
