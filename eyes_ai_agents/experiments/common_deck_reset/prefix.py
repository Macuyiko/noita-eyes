from collections import defaultdict
import hashlib
import json
from pathlib import Path

from run import HERE, ROOT, build, close


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/common_deck_reset/run.py", "experiments/common_deck_reset/PREFIX_PLAN.md",
             "experiments/common_deck_reset/prefix.py", "experiments/switched_symbol_classes/run.py"]
    corpus, policies = [json.loads((ROOT / p).read_bytes()) for p in files[:2]]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    groups = {p["name"]: p["groups"] for p in policies["policies"]}
    prefixes = defaultdict(list)
    base = 0
    for n, row in rows.items():
        for t in range(1, len(row) + 1):
            prefixes[tuple(row[:t])].append(base + 83 * t)
        base += 83 * (len(row) + 1)
    equal_prefix = [(offsets[0] + card, offset + card) for offsets in prefixes.values()
                    for offset in offsets[1:] for card in range(83)]
    outcomes = {}
    for policy, destination in [("P4", None), ("P4_data", None), ("P4", 0), ("P4", 16)]:
        updates, anchors = build(rows, groups[policy], destination=destination)
        result = close(rows, updates, 83, anchors + equal_prefix, [])
        outcomes[f"{policy}/{destination}"] = result
        print(policy, destination, result["status"], result.get("collision"), flush=True)
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    report = dict(hashes=hashes, prefix_state_links=len(equal_prefix) // 83, outcomes=outcomes)
    (HERE / "prefix_result.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
