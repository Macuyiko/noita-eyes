import hashlib
import itertools
import json
from pathlib import Path
from unittest.mock import patch

import fit_two as model


HERE = Path(__file__).resolve().parent
RAW_START, RAW_STOP = 39, 110
FIRST, SECOND, LENGTH = 54 - RAW_START, 89 - RAW_START, 2


def verify(result, chart, bodies, policy):
    from check import replay, sha_object
    assert policy == [0]
    p = result["E2"]
    replay(p, chart, bodies["E2"])
    word = p["word"]
    assert word[FIRST:FIRST + LENGTH] == word[SECOND:SECOND + LENGTH]
    return {"cells": len(word), "ties": LENGTH, "state_and_word_sha256": sha_object(p)}


def solve(tag, body, chart, known=None):
    # Keep the main experiment's equations and extraction. Only the
    # coordinate profile, log namespace and solver budget differ here.
    with patch.multiple(model, A=FIRST, B=SECOND, LENGTH=LENGTH, check_set=verify):
        cp = model.cp_model.CpModel()
        left = model.network(cp, body, chart[:2], "left", chart, known)
        reverse = [model.IMAGE[k] for k in chart]
        right = model.network(cp, body[::-1], reverse[:2], "right", reverse, known[::-1] if known else None)
        model.mirror(cp, left, right, len(body))
        model.repeat(cp, left)
        sat = model.cp_model.CpSolver()
        sat.parameters.num_search_workers = 1 if known else 6
        sat.parameters.max_time_in_seconds = 10 if known else 30
        sat.parameters.log_search_progress = True
        sat.parameters.log_to_stdout = False
        log = HERE / ("local_" + tag + ".log")
        with log.open("x", encoding="utf-8") as out:
            sat.log_callback = out.write
            status = sat.solve(cp)
        row = {"status": sat.status_name(status), "seconds": sat.wall_time,
               "formula_sha256": hashlib.sha256(str(cp.proto).encode()).hexdigest(), "log_sha256": model.sha(log)}
        if status in (model.cp_model.OPTIMAL, model.cp_model.FEASIBLE):
            row["witness"] = model.recover(body, left, chart[:2], sat)
        print(tag, row["status"], round(row["seconds"], 2), flush=True)
        return row


def main():
    previous = model.PREV / "result.json"
    exclusion = HERE.parent / "three_slot_repeat_core/audit.json"
    local = model.read(exclusion)["verified_proofs"]["local"]
    assert local["region"] == [RAW_START, RAW_STOP] and local["ties"] == [13, 2]
    actual = model.read(model.CORPUS)["full"]
    assert sum(map(len, actual.values())) == 1036
    ct = actual["E2"][RAW_START:RAW_STOP]
    truth = model.read(previous)["cases"][0]["source"]
    deck = truth["decks"]["E2"]
    word = truth["words"]["E2"][RAW_START - 3:RAW_STOP - 3]
    assert word[FIRST:FIRST + LENGTH] == word[SECOND:SECOND + LENGTH]
    refs = (model.CORPUS, previous, exclusion, Path(__file__), Path(model.__file__), HERE / "LOCAL_PLAN.md")
    output = {"hashes": {p.relative_to(model.ROOT).as_posix(): model.sha(p) for p in refs},
              "region": [RAW_START, RAW_STOP], "ties": [[54, 89], [55, 90]], "cases": {}}
    for tag, attach in (("siblings", 0), ("head_chain", 1), ("tail_chain", 2)):
        chart = [0, attach] + list(itertools.islice(itertools.cycle(range(5)), 39))
        sample = model.cipher(deck, word, chart)
        row = output["cases"][tag] = {"source": {"body": sample, "deck": deck, "word": word, "recipe": chart}}
        row["pinned"] = solve(tag + "_pinned", sample, chart, word)
        assert "witness" in row["pinned"]
        row["blind"] = solve(tag + "_blind", sample, chart)
        if "witness" in row["blind"]:
            row["eyes"] = solve(tag + "_eyes", ct, chart)
        (HERE / "local.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
