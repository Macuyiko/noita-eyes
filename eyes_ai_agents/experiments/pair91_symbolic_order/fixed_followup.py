import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = ROOT / "experiments/pair91_ranked_holes/fixed_deck.json"
HELPER = PREVIOUS.with_name("recheck.py")


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    old_data = PREVIOUS.read_bytes()
    old = json.loads(old_data)
    assert old["corpus_sha256"] == hashlib.sha256(data).hexdigest()
    body = [row[1:] for row in json.loads(data)["full"].values()]
    exclude = runpy.run_path(str(HELPER))["exclude"]
    ordering = {
        "lex": [(a, b) for a in range(14) for b in range(a + 1, 14)],
        "colex": [(a, b) for b in range(14) for a in range(b)],
    }
    results = {}
    for mode, entries in old["target"].items():
        results[mode] = []
        for idx, case in enumerate(entries):
            if case["status"] != "capped":
                continue
            status, nodes = exclude(body, case["deck"], ordering[mode], 600000)
            state = {True: "excluded", False: "fit_needs_reconstruction", None: "capped"}[status]
            results[mode].append([idx, case["deck"], state, nodes])
        print(mode, [(i, n) for i, _, state, n in results[mode] if state == "excluded"], flush=True)
    result = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
              "prior_sha256": hashlib.sha256(old_data).hexdigest(),
              "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open",
              "prior_exposure": True, "results": results}
    (HERE / "fixed_followup.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
