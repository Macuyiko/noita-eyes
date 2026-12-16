from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def first_hits(rows):
    hits = set()
    for n, row in rows.items():
        seen = set()
        for t, card in enumerate(row[1:], 1):
            if card not in seen:
                hits.add((n, t))
            seen.add(card)
    return hits


def scan(rows, groups):
    hits = first_hits(rows)
    mandatory = {}
    for i, group in enumerate(groups):
        raw = [(n, t + 1) for n, t in group]
        counts = Counter(n for n, t in raw if t > 1 and (n, t) in hits)
        if any(count >= 2 for count in counts.values()):
            mandatory[i] = raw
    forced = {n: [] for n in rows}
    for i, group in mandatory.items():
        for n, t in group:
            if (n, t) in hits:
                forced[n].append([i, t, rows[n][t]])
    return dict(mandatory=mandatory, forced=forced)


def main():
    # Exercise optional swaps, including reads at the extra pair.
    toy = list(range(7))
    word = [0, 1, 2, 3, 1, 0, 4, 2, 3, 1, 2, 0]
    row = [99]
    for h in word:
        row.append(toy[h])
        toy[h], toy[6] = toy[6], toy[h]
        if h not in (1, 2) and h % 2 == 0:
            toy[1], toy[2] = toy[2], toy[1]
    groups = [[["toy", t] for t, h in enumerate(word) if h == head]
              for head in sorted(set(word))]
    assert set(scan({"toy": row}, groups)["mandatory"]) <= {1, 2}
    assert len(scan({"toy": row}, groups)["forced"]["toy"]) <= 3
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/single_group_repairs/result.json"]
    corpus, policy, splits = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    groups = {p["name"]: p["groups"] for p in policy["policies"]}
    split, = [a for a in splits["answers"] if a["common"]["status"] == "NO_COLLISION"]
    groups["retained"] = [g for i, g in enumerate(groups["full139"]) if i != split["group"]] + split["parts"]
    answers = {n: scan(rows, groups[n]) for n in ("P4", "P4_data", "retained")}
    for name, result in answers.items():
        print(name, len(result["mandatory"]), {n: len(c) for n, c in result["forced"].items()})
    files += ["experiments/shared_extra_pair/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=answers)) + "\n")


if __name__ == "__main__":
    main()
