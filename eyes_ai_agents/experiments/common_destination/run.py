import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations
from experiments.one_buffer_switch.run import paths, replay


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    observed, _ = observations(rows, 83, [], {})
    fixture = [0, 1, 4, 0, 2, 1, 0]
    replay(fixture, 4, paths(fixture, 4), 5)
    after_emission = [observed((n, t)) + 83 for n, row in rows.items() for t in range(len(row))]
    destination = [(after_emission[0], node) for node in after_emission[1:]]
    results = {}
    for policy in prior["policies"]:
        groups = policy["groups"]
        heads = [(observed(tuple(group[0])), observed(tuple(cell)))
                 for group in groups for cell in group[1:]]
        control = close(rows, groups, 83, heads, [])
        result = close(rows, groups, 83, heads + destination, [])
        results[policy["name"]] = dict(control=control, result=result)
        print(policy["name"], control["status"], result["status"], result.get("collision"))
    files += ["experiments/common_destination/" + f for f in ("PLAN.md", "run.py")]
    files += ["experiments/switched_symbol_classes/run.py", "experiments/one_buffer_switch/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=results)) + "\n")


if __name__ == "__main__":
    main()
