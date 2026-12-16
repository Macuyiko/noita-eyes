import hashlib
import json
from itertools import combinations

from run import ROOT, HERE, constraints


def scan(rows, groups):
    labels = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    requirements = []
    for n, row in rows.items():
        for raw in range(1, len(row) - 3):
            x, a, b, y = row[raw:raw + 4]
            head = labels.get((n, raw))
            if head is not None and head == labels.get((n, raw + 2)) and x not in (a, b, y):
                requirements.append([n, raw, labels.get((n, raw + 1), (n, raw + 2)), head])
    return requirements


def main():
    files = ["data/corpus.json", "experiments/lag_two_heads/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    groups = prior["reports"]["P4/0"]["groups"]
    assert scan({"toy": [99, 0, 1, 2, 3]}, [[["toy", 1], ["toy", 3]]]) == [
        ["toy", 1, ("toy", 3), 0]]
    needed = scan(rows, groups)
    _, unequal = constraints(rows, groups)
    by_symbol = {}
    for n, raw, symbol, head in needed:
        by_symbol.setdefault(symbol, set()).add(head)
    contradictions = [[symbol, trio] for symbol, heads in by_symbol.items()
                      for trio in combinations(sorted(heads), 3)
                      if all(frozenset(edge) in unequal for edge in combinations(trio, 2))]
    files += ["experiments/lag_three_swap/" + p for p in ("PLAN.md", "nonreturn.py", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "nonreturn_result.json").write_text(json.dumps(dict(hashes=hashes,
        needed=needed, contradictions=contradictions)) + "\n")
    print(len(needed), len(contradictions), needed)


if __name__ == "__main__":
    main()
