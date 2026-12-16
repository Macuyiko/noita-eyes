import itertools
import json
from pathlib import Path

from bank_affine import availability
from run import HERE, SOURCE, digest
from selected import policies
from total_affine import observed


def main():
    prior = HERE / "visible_bank.json"
    data = json.loads(prior.read_bytes())
    assert data["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    output_alphabet = {(f"output_{j}", 1): (*x, 0)
                       for j, x in enumerate(itertools.product(range(5), repeat=3))}
    assert not set(p for p, _ in output_alphabet) & rows.keys()
    cases = policies()
    results = []
    for item in data["results"]:
        name = item["policy"]
        survivors = []
        for r in item["visible"]:
            if not r["compatible"]:
                continue
            states = observed(rows, r["chart"], r["a"], r["weights"])
            augmented = states | output_alphabet
            assert sum(i >= 2 for _, i in augmented) == sum(i >= 2 for _, i in states)
            answer = availability(augmented, cases[name], lambda s: s[:3])
            survivors.append(dict(chart=r["chart"], a=r["a"], weights=r["weights"], **answer))
        results.append(dict(policy=name, outcomes=survivors))
        print(name, sum(r["compatible"] for r in survivors), "/", len(survivors), flush=True)
    output = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, prior, Path(__file__), HERE / "bank_affine.py",
                           HERE / "BANK_ALL_PLAN.md")},
                  coordinates="zero-based header-inclusive body destination", results=results)
    (HERE / "bank_all.json").write_text(json.dumps(output, separators=(",", ":"))+"\n",
                                          encoding="utf-8")


if __name__ == "__main__":
    main()
