import hashlib
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = ((("E2", 41), ("E2", 76), 30),
           (("E4", 59), ("E5", 60), 31),
           (("E4", 70), ("W4", 73), 32))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def replay(record, recipe, expected):
    deck = record["deck"][:]
    assert sorted(deck) == list(range(83))
    for code, emitted in zip(record["word"], expected, strict=True):
        assert 0 <= code < len(recipe)
        head, tail, third = 2 * code + 1, 2 * code + 2, recipe[code]
        assert deck[head] == emitted
        deck[third], deck[head], deck[tail] = deck[tail], deck[third], deck[head]


def check_set(panels, recipe, bodies, indices):
    assert panels.keys() == bodies.keys()
    for name, panel in panels.items():
        replay(panel, recipe, bodies[name])
    for k in indices:
        (a, i), (b, j), count = WINDOWS[k]
        assert panels[a]["word"][i - 3:i - 3 + count] == panels[b]["word"][j - 3:j - 3 + count]
    return {"cells": sum(map(len, bodies.values())),
            "ties": sum(WINDOWS[k][2] for k in indices),
            "decks_and_words_sha256": sha_object(panels)}


def sha_object(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    source = HERE / "result.json"
    data = read(source)
    for path, digest in data["hashes"].items():
        assert sha(ROOT / path) == digest
    old = read(ROOT / "experiments/three_slot_three_attachments/witness.json")
    rows = read(ROOT / "data/corpus.json")["full"]
    assert sum(map(len, rows.values())) == 1036
    bodies = {p: row[3:] for p, row in rows.items()}
    recipe = old["recipe"]
    assert recipe == [0] * 28 + [1] * 9 + [2] * 4
    retained = read(ROOT / "experiments/suffix_ring_all_inside/result.json")["retained"]
    assert len(retained) == 93
    for k, ((a, i), (b, j), count) in enumerate(WINDOWS):
        assert [entry["cells"] for entry in retained if entry["policy"] == k] == [
            [[a, i + n], [b, j + n]] for n in range(count)]
    combined = old["panels"].copy()
    tied = []
    report = {"status": "PASS", "cases": {}, "result_sha256": sha(source)}
    assert [case["name"] for case in data["cases"]] == ["h1", "h23"]
    for case, indices in zip(data["cases"], ([0], [1, 2]), strict=True):
        assert case["policy"] == indices
        planted = case["source"]
        original = {p: {"deck": planted["decks"][p], "word": w} for p, w in planted["words"].items()}
        assert all(rec["deck"] == old["panels"][p]["deck"] for p, rec in original.items())
        cases = report["cases"][case["name"]] = {
            "planted": check_set(original, recipe, planted["bodies"], indices)}
        assert case["pinned"]["status"] in {"OPTIMAL", "FEASIBLE"}
        assert ("eyes" in case) == ("panels" in case["blind"])
        for label in ("pinned", "blind", "eyes"):
            if label not in case:
                cases[label] = {"status": "UNRUN"}
                continue
            run = case[label]
            log = HERE / (case["name"] + "_" + label + ".log")
            assert run["log_sha256"] == sha(log)
            native = log.read_text(encoding="utf-8")
            assert re.findall(r"^status: (\w+)", native, re.M) == [run["status"]]
            cases[label] = {"status": run["status"], "search_started": "Starting search at" in native}
            if "panels" in run:
                expected = planted["bodies"] if label != "eyes" else {p: bodies[p] for p in original}
                cases[label].update(check_set(run["panels"], recipe, expected, indices))
                if label == "eyes":
                    combined.update(run["panels"])
                    tied.extend(indices)
    report["merged"] = check_set(combined, recipe, bodies, tied)
    report["merged"]["ties_by_window"] = [sum(
        combined[a]["word"][i - 3 + n] == combined[b]["word"][j - 3 + n] for n in range(count))
        for (a, i), (b, j), count in WINDOWS]
    if tied:
        (HERE / "witness.json").write_text(json.dumps({"recipe": recipe, "panels": combined,
                                                       "tied_windows": tied}, indent=2) + "\n")
        report["merged"]["witness_sha256"] = sha(HERE / "witness.json")
    (HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
