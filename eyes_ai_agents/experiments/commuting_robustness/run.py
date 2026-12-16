from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.commuting_panel_loops.run import collect, search


def scan(rows, original, omitted, removed):
    keep = [i for i in range(len(original)) if i not in removed]
    groups = [original[i] for i in keep]
    skipped = {i for i, old in enumerate(keep) if old in omitted}
    edges = collect(rows, groups, skipped)
    answer = search(edges, rows)
    if answer["status"] == "COLLISION":
        answer["maps"] = {i: edges[i] for i in set(answer["left"] + answer["right"])}
    return answer


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/commuting_panel_loops/result.json"]
    corpus, policy, previous = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len, rows.values())) == 1036
    report = {}
    for item in policy["policies"]:
        name, groups = item["name"], item["groups"]
        prior = previous["policies"][name]
        omitted = set(prior["omitted"])
        label = {(n, t + 1): i for i, group in enumerate(groups) for n, t in group}
        original = prior["answer"]
        support = set()
        for i in original["left"] + original["right"]:
            a, b, lo, hi, delta = prior["edges"][i]["window"]
            support.update(label[a, t] for t in range(lo, hi))
        disjoint = scan(rows, groups, omitted, support)
        single = {}
        if disjoint["status"] != "COLLISION":
            single = {i: scan(rows, groups, omitted, {i}) for i in sorted(support)}
        report[name] = dict(support=sorted(support), disjoint=disjoint, single=single)
        print(name, len(support), disjoint["status"], Counter(v["status"] for v in single.values()),
              flush=True)
    files += ["experiments/commuting_robustness/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/commuting_panel_loops/run.py", "experiments/switched_reads/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=report)) + "\n")


if __name__ == "__main__":
    main()
