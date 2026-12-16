import json
import sys
from pathlib import Path

from extend import finish


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_symbolic_backbone"
sys.path.insert(0, str(PREV))

import run as symbolic


LEFT, RIGHT = 39 - 3, 110 - 3
LOCAL = (41 - 39, 76 - 39, 30)


def verify_extension(row, body, anchor):
    symbolic.WINDOW = (38, 73, 30)
    symbolic.verify(row, body)
    assert row["word"][LEFT:RIGHT] == anchor
    symbolic.WINDOW = LOCAL


if __name__ == "__main__":
    old = PREV / "result.json"
    previous = symbolic.read(old)
    corpus = symbolic.read(symbolic.CORPUS)["full"]
    assert sum(map(len, corpus.values())) == 1036
    body = corpus["E2"][3:118]
    source = previous["source"]
    chart = source["chart"]
    known = source["word"][LEFT:RIGHT]
    plant_whole = source["body"]
    planted = plant_whole[LEFT:RIGHT]
    symbolic.HERE, symbolic.WINDOW = HERE, LOCAL
    controlled = finish(plant_whole, LEFT, RIGHT, {"recipe": chart, "word": known})
    print("physical fringe control", controlled["status"], controlled["nodes"], flush=True)
    if controlled["status"] == "SAT":
        verify_extension(controlled, plant_whole, known)
    refs = (old, PREV / "encode.py", PREV / "run.py", symbolic.CORPUS,
            HERE / "PLAN.md", HERE / "extend.py", Path(__file__))
    result = {"hashes": {p.relative_to(ROOT).as_posix(): symbolic.sha(p) for p in refs},
              "physical_control": controlled}
    result["pinned"] = symbolic.trial("anchor_pinned", planted, 30, known, chart)
    assert result["pinned"]["status"] == "SATISFIABLE"
    result["blind"] = symbolic.trial("anchor_blind", planted, 85)
    result["eyes"] = symbolic.trial("anchor_eyes", body[LEFT:RIGHT], 85)
    for tag, whole in (("blind", plant_whole), ("eyes", body)):
        if "witness" not in result[tag]:
            continue
        anchor = result[tag]["witness"]
        attempted = finish(whole, LEFT, RIGHT, anchor)
        if attempted["status"] == "SAT":
            verify_extension(attempted, whole, anchor["word"])
        print(tag, "extension", attempted["status"], attempted["nodes"], attempted["best_cells"], flush=True)
        result[tag]["extension"] = attempted
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
