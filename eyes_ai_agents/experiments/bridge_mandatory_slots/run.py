import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    files = ["data/corpus.json", "experiments/w4_bridge_support/result.json",
             "experiments/bridge_exact_disagreement/result.json"]
    corpus, bridge, previous = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036

    def mapping(window):
        a, b, lo, hi, offset = window
        return {rows[a][t]: rows[b][t + offset] for t in range(lo, hi)}

    before, after = [mapping(bridge[key]) for key in ("before", "after")]
    i, j = bridge["left"]
    e5_head = next(x for x, y in before.items() if y == rows["E5"][j])
    mandatory = {"first_W4": rows["W4"][i], "first_E5": e5_head,
                 "previous_W4_destination": rows["W4"][i - 1]}
    forced = set(previous["result"]["W4/E5"]["forced"])
    free = set(range(83)) - before.keys() - after.keys()
    shortage = len(free) - len(set(range(83)) - set(before.values()) - set(after.values()))
    named = set(mandatory.values())
    assert len(named) == 3 and not named & (forced | free)
    lower = len(forced | named) + shortage
    extras = (lower - bridge["steps"] - 2 + 1) // 2
    print(mandatory, "required footprint", lower, "minimum extras", extras)
    files += ["experiments/bridge_mandatory_slots/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, mandatory=mandatory,
        footprint=lower, extra_swaps=extras, unbound_shortage=shortage)) + "\n")


if __name__ == "__main__":
    main()
