import itertools
import json
from pathlib import Path

from bank_affine import availability, plant
from run import HERE, SOURCE, digest
from selected import policies
from total_affine import observed


def main():
    calibration = plant()
    reference = HERE / "bank_affine.json"
    original = json.loads(reference.read_bytes())
    assert original["hashes"]["corpus.json"] == digest(SOURCE)
    assert original["hashes"]["bank_affine.py"] == digest(HERE / "bank_affine_linear.py")
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = policies()
    results = []
    for item in original["result"]:
        name = item["policy"]
        settings = []
        for p in item["settings"]:
            states = observed(rows, p["chart"], p["a"], p["weights"])
            result = availability(states, ties[name], lambda s: s[:3])
            settings.append(dict(chart=p["chart"], a=p["a"], weights=p["weights"], **result))
        example = observed(rows, (0, 1, 3, 2, 4), 1, (0, 0, 1, 1))
        shapes = [dict(coordinates=c, **availability(example, ties[name], lambda s: tuple(s[i] for i in c)))
                  for n in (2, 3) for c in itertools.combinations(range(4), n)]
        print(name, "visible-only", sum(x["compatible"] for x in settings), "/", len(settings),
              "example compatible", [x["coordinates"] for x in shapes if x["compatible"]], flush=True)
        results.append(dict(policy=name, visible=settings, example=shapes))
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, reference, Path(__file__), HERE / "bank_affine.py",
                           HERE / "bank_affine_linear.py", HERE / "VISIBLE_BANK_PLAN.md")},
                  coordinates="zero-based header-inclusive body destination",
                  controls=calibration, results=results)
    (HERE / "visible_bank.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                             encoding="utf-8")


if __name__ == "__main__":
    main()
