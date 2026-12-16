import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.one_buffer_switch.run import paths, replay


def main():
    paths_input = ["data/corpus.json", "experiments/xgak_policy_closure/result.json"]
    corpus, prior = [json.loads((ROOT / name).read_bytes()) for name in paths_input]
    rows = {n: row[1:] for n, row in corpus["full"].items()}
    assert sum(len(row) + 1 for row in rows.values()) == 1036
    fixture = [0, 1, 4, 0, 2, 1, 0]
    replay(fixture, 4, paths(fixture, 4), 5)
    options = {}
    for n, row in rows.items():
        options[n] = {}
        for initial in range(83):
            heads = paths(row, initial)
            if heads is not None:
                replay(row, initial, heads, 83)
                options[n][initial] = heads
    results = {}
    for policy in prior["policies"]:
        mandatory = {}
        groups = policy["groups"]
        for i, group in enumerate(groups):
            for n in rows:
                times = [t for panel, t in group if panel == n]
                if len(times) > 1 and all(len({heads[t] for t in times}) > 1
                                          for heads in options[n].values()):
                    mandatory[i] = n
                    break
        bounds = {}
        for n in rows:
            times = [t for i in mandatory for panel, t in groups[i] if panel == n]
            bounds[n] = min(len({heads[t] for t in times}) for heads in options[n].values())
        results[policy["name"]] = dict(mandatory=mandatory, bounds=bounds)
        print(policy["name"], len(mandatory), bounds, flush=True)
    inputs = paths_input + ["experiments/one_buffer_switch/run.py",
                            "experiments/buffer_switch_bound/PLAN.md",
                            "experiments/buffer_switch_bound/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in inputs}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=results)) + "\n")


if __name__ == "__main__":
    main()
